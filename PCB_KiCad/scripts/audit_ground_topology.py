#!/usr/bin/env python3
"""Audit PCB ground plane topology, B.Cu signal length, stitching vias, and net separation."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import pcbnew

IU_PER_MM = 1_000_000.0
IU2_PER_MM2 = IU_PER_MM * IU_PER_MM

SENSITIVE_PATTERNS = ("/IN_", "/BASE1", "/E1", "/FB_N", "/COL1")
NOISY_PATTERNS = ("/SPK", "/MID", "/BBOOT", "VCC", "/ZOB")


def is_sensitive(net_name: str) -> bool:
    u = net_name.upper()
    return any(p in u for p in SENSITIVE_PATTERNS)


def is_noisy(net_name: str) -> bool:
    u = net_name.upper()
    if u in ("", "GND") or "VCC_PRE" in u:
        return False
    return any(p in u for p in NOISY_PATTERNS)


def seg_to_seg_dist_mm(
    ax: float, ay: float, bx: float, by: float,
    cx: float, cy: float, dx: float, dy: float,
) -> float:
    """Exact 2D Euclidean distance between segment AB and segment CD."""
    def dot(ux: float, uy: float, vx: float, vy: float) -> float:
        return ux * vx + uy * vy

    def point_seg_dist(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
        vx, vy = x2 - x1, y2 - y1
        wx, wy = px - x1, py - y1
        c1 = dot(wx, wy, vx, vy)
        if c1 <= 0.0:
            return math.hypot(px - x1, py - y1)
        c2 = dot(vx, vy, vx, vy)
        if c2 <= c1:
            return math.hypot(px - x2, py - y2)
        t = c1 / c2
        return math.hypot(px - (x1 + t * vx), py - (y1 + t * vy))

    def ccw(p1x: float, p1y: float, p2x: float, p2y: float, p3x: float, p3y: float) -> float:
        return (p2x - p1x) * (p3y - p1y) - (p2y - p1y) * (p3x - p1x)

    def on_seg(p1x: float, p1y: float, p2x: float, p2y: float, qx: float, qy: float) -> bool:
        return (
            min(p1x, p2x) - 1e-9 <= qx <= max(p1x, p2x) + 1e-9
            and min(p1y, p2y) - 1e-9 <= qy <= max(p1y, p2y) + 1e-9
        )

    d1 = ccw(cx, cy, dx, dy, ax, ay)
    d2 = ccw(cx, cy, dx, dy, bx, by)
    d3 = ccw(ax, ay, bx, by, cx, cy)
    d4 = ccw(ax, ay, bx, by, dx, dy)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and (
        (d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)
    ):
        return 0.0
    if abs(d1) < 1e-9 and on_seg(cx, cy, dx, dy, ax, ay):
        return 0.0
    if abs(d2) < 1e-9 and on_seg(cx, cy, dx, dy, bx, by):
        return 0.0
    if abs(d3) < 1e-9 and on_seg(ax, ay, bx, by, cx, cy):
        return 0.0
    if abs(d4) < 1e-9 and on_seg(ax, ay, bx, by, dx, dy):
        return 0.0

    return min(
        point_seg_dist(ax, ay, cx, cy, dx, dy),
        point_seg_dist(bx, by, cx, cy, dx, dy),
        point_seg_dist(cx, cy, ax, ay, bx, by),
        point_seg_dist(dx, dy, ax, ay, bx, by),
    )


def analyze_board(pcb_path: Path, refill: bool = False) -> dict[str, Any]:
    board = pcbnew.LoadBoard(str(pcb_path))
    if refill:
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())

    net_info = board.GetNetInfo()
    gnd_item = net_info.GetNetItem("GND")
    gnd_code = gnd_item.GetNetCode() if gnd_item else -1

    bbox = board.GetBoardEdgesBoundingBox()
    board_area_mm2 = (bbox.GetWidth() / IU_PER_MM) * (bbox.GetHeight() / IU_PER_MM)

    b_cu_filled_mm2 = 0.0
    b_cu_outline_mm2 = 0.0
    gnd_islands = 0
    f_cu_filled_mm2 = 0.0
    f_cu_islands = 0

    for zone in board.Zones():
        if zone.GetNetCode() != gnd_code or zone.GetIsRuleArea():
            continue
        lset = zone.GetLayerSet()
        outline_mm2 = zone.Outline().Area() / IU2_PER_MM2 if hasattr(zone, "Outline") else board_area_mm2
        if lset.Contains(pcbnew.B_Cu):
            polys = zone.GetFilledPolysList(pcbnew.B_Cu)
            b_cu_filled_mm2 += polys.Area() / IU2_PER_MM2
            b_cu_outline_mm2 += outline_mm2
            gnd_islands += polys.OutlineCount()
        if lset.Contains(pcbnew.F_Cu):
            polys_f = zone.GetFilledPolysList(pcbnew.F_Cu)
            f_cu_filled_mm2 += polys_f.Area() / IU2_PER_MM2
            f_cu_islands += polys_f.OutlineCount()

    denom = b_cu_outline_mm2 if b_cu_outline_mm2 > 0 else board_area_mm2
    gnd_fill_ratio = round(b_cu_filled_mm2 / denom, 4) if denom > 0 else 0.0

    stitch_vias = 0
    total_vias = 0
    b_cu_signal_mm: dict[str, float] = {}
    segments_by_net: dict[str, list[tuple[int, float, float, float, float, float]]] = {}

    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA):
            total_vias += 1
            if item.GetNetCode() == gnd_code:
                stitch_vias += 1
            continue

        layer = item.GetLayer()
        net_name = item.GetNetname() or "<unconnected>"
        width_mm = item.GetWidth() / IU_PER_MM

        if isinstance(item, pcbnew.PCB_ARC):
            length_mm = item.GetLength() / IU_PER_MM
            p1, pm, p2 = item.GetStart(), item.GetMid(), item.GetEnd()
            segs = [
                (layer, p1.x / IU_PER_MM, p1.y / IU_PER_MM, pm.x / IU_PER_MM, pm.y / IU_PER_MM, width_mm),
                (layer, pm.x / IU_PER_MM, pm.y / IU_PER_MM, p2.x / IU_PER_MM, p2.y / IU_PER_MM, width_mm),
            ]
        else:
            p1, p2 = item.GetStart(), item.GetEnd()
            x1, y1 = p1.x / IU_PER_MM, p1.y / IU_PER_MM
            x2, y2 = p2.x / IU_PER_MM, p2.y / IU_PER_MM
            length_mm = math.hypot(x2 - x1, y2 - y1)
            segs = [(layer, x1, y1, x2, y2, width_mm)]

        if layer == pcbnew.B_Cu and item.GetNetCode() != gnd_code:
            b_cu_signal_mm[net_name] = round(b_cu_signal_mm.get(net_name, 0.0) + length_mm, 3)

        segments_by_net.setdefault(net_name, []).extend(segs)

    total_b_cu_signal_mm = round(sum(b_cu_signal_mm.values()), 2)

    sensitive_nets = sorted(n for n in segments_by_net if is_sensitive(n))
    noisy_nets = sorted(n for n in segments_by_net if is_noisy(n))
    min_sep_mm: dict[str, float] = {}
    overall_min = float("inf")
    overall_pair = None

    for sn in sensitive_nets:
        for nn in noisy_nets:
            best = float("inf")
            for l1, ax, ay, bx, by, w1 in segments_by_net[sn]:
                for l2, cx, cy, dx, dy, w2 in segments_by_net[nn]:
                    if l1 != l2:
                        continue
                    d = seg_to_seg_dist_mm(ax, ay, bx, by, cx, cy, dx, dy) - 0.5 * (w1 + w2)
                    if d < best:
                        best = d
            if best < float("inf"):
                key = f"{sn}|{nn}"
                min_sep_mm[key] = round(max(best, 0.0), 3)
                if best < overall_min:
                    overall_min = best
                    overall_pair = key

    sorted_pairs = dict(sorted(min_sep_mm.items(), key=lambda kv: kv[1]))
    if overall_pair is not None:
        sorted_pairs["__overall_min_mm__"] = round(max(overall_min, 0.0), 3)

    return {
        "pcb": str(pcb_path),
        "board_area_mm2": round(board_area_mm2, 2),
        "gnd_fill_ratio": gnd_fill_ratio,
        "gnd_filled_mm2": round(b_cu_filled_mm2, 2),
        "gnd_islands": gnd_islands,
        "f_cu_gnd_filled_mm2": round(f_cu_filled_mm2, 2),
        "f_cu_gnd_islands": f_cu_islands,
        "total_vias": total_vias,
        "stitch_vias": stitch_vias,
        "total_b_cu_signal_mm": total_b_cu_signal_mm,
        "b_cu_signal_mm": dict(sorted(b_cu_signal_mm.items(), key=lambda kv: -kv[1])),
        "min_sep_mm": sorted_pairs,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit ground topology and B.Cu signal routing.")
    parser.add_argument("pcb", type=Path, help="Path to .kicad_pcb file")
    parser.add_argument("--json", type=Path, required=True, help="Output JSON path")
    parser.add_argument("--refill", action="store_true", help="Refill zones in memory before measuring")
    args = parser.parse_args()

    res = analyze_board(args.pcb, refill=args.refill)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"GND fill(B.Cu): {res['gnd_fill_ratio']:.4f} | islands: {res['gnd_islands']} | "
        f"stitch vias: {res['stitch_vias']}/{res['total_vias']} | B.Cu signal: {res['total_b_cu_signal_mm']:.2f} mm"
    )
    print(f"F.Cu GND pour: {res['f_cu_gnd_filled_mm2']:.2f} mm^2 ({res['f_cu_gnd_islands']} islands)")
    print("Top B.Cu signal nets:")
    for net, length in list(res["b_cu_signal_mm"].items())[:10]:
        print(f"  {net}: {length:.2f} mm")
    print("Closest sensitive|noisy track pairs (same layer):")
    shown = 0
    for k, v in res["min_sep_mm"].items():
        if k.startswith("__"):
            continue
        print(f"  {k}: {v:.3f} mm")
        shown += 1
        if shown >= 8:
            break


if __name__ == "__main__":
    main()
