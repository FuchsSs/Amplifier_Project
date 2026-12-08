#!/usr/bin/env python3
"""Audit PCB footprints against BOM_MUA_LINH_KIEN_VN.csv (drill, pitch, body-to-edge clearance)."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from itertools import combinations
from pathlib import Path
from typing import Any

import pcbnew

IU_PER_MM = 1_000_000.0
INTENTIONAL_OVERHANG_REFS = {"J1", "J2", "VR_vol"}
MECHANICAL_ONLY_REFS = {"H1", "H2", "H3", "H4", "TP1", "TP2", "TP3", "TP4", "TP5", "TP6", "TP7"}


def parse_bom(bom_path: Path) -> dict[str, dict[str, str]]:
    bom: dict[str, dict[str, str]] = {}
    with bom_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            designator = (row.get("Designator") or "").strip()
            if not designator or designator == "--":
                continue
            for ref in designator.split(","):
                r = ref.strip()
                if r:
                    bom[r] = row
    return bom


def extract_bom_body(row: dict[str, str]) -> str | None:
    text = f"{row.get('Footprint', '')} {row.get('Mô tả mua tại VN', '')} {row.get('Kích thước thân', '')}"
    patterns = [
        r"(D\d+(?:\.\d+)?mm(?:_W\d+(?:\.\d+)?mm)?)",
        r"(L\d+(?:\.\d+)?mm_D\d+(?:\.\d+)?mm)",
        r"(Ø\d+(?:[–-]\d+)?(?:\.\d+)?mm)",
        r"(\d+x\d+(?:mm)?)",
        r"(TO-220|TO-92|DO-41|DO-35|3296W/Y|WH148|DC5525|PJ-307|KF301|5W)",
    ]
    found: list[str] = []
    for pat in patterns:
        for m in re.findall(pat, text, flags=re.IGNORECASE):
            if m not in found:
                found.append(m)
    return ", ".join(found) if found else None


def get_body_bbox_mm(fp: pcbnew.FOOTPRINT) -> tuple[float, float, float, float]:
    """Use courtyard bbox if present, else footprint bbox without text."""
    x_min, y_min = float("inf"), float("inf")
    x_max, y_max = float("-inf"), float("-inf")
    has_crtyd = False
    for g in fp.GraphicalItems():
        if g.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            bb = g.GetBoundingBox()
            x_min = min(x_min, bb.GetLeft() / IU_PER_MM)
            y_min = min(y_min, bb.GetTop() / IU_PER_MM)
            x_max = max(x_max, bb.GetRight() / IU_PER_MM)
            y_max = max(y_max, bb.GetBottom() / IU_PER_MM)
            has_crtyd = True
    if not has_crtyd:
        bb = fp.GetBoundingBox(False, False)
        x_min = bb.GetLeft() / IU_PER_MM
        y_min = bb.GetTop() / IU_PER_MM
        x_max = bb.GetRight() / IU_PER_MM
        y_max = bb.GetBottom() / IU_PER_MM
    return x_min, y_min, x_max, y_max


def audit_pcb_vs_bom(pcb_path: Path, bom_csv: Path) -> dict[str, Any]:
    board = pcbnew.LoadBoard(str(pcb_path))
    bom = parse_bom(bom_csv)
    eb = board.GetBoardEdgesBoundingBox()
    bx1, by1 = eb.GetLeft() / IU_PER_MM, eb.GetTop() / IU_PER_MM
    bx2, by2 = eb.GetRight() / IU_PER_MM, eb.GetBottom() / IU_PER_MM

    items: list[dict[str, Any]] = []
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        ref = fp.GetReference()
        val = fp.GetValue()
        pads = list(fp.Pads())

        drills = [
            min(p.GetDrillSize().x, p.GetDrillSize().y) / IU_PER_MM
            for p in pads
            if p.GetDrillSize().x > 0 and p.GetDrillSize().y > 0
        ]
        drill_mm = round(min(drills), 3) if drills else None

        centers = [(p.GetPosition().x / IU_PER_MM, p.GetPosition().y / IU_PER_MM) for p in pads]
        pitches = [
            math.hypot(a[0] - b[0], a[1] - b[1])
            for a, b in combinations(centers, 2)
            if math.hypot(a[0] - b[0], a[1] - b[1]) > 1e-3
        ]
        pitch_mm = round(min(pitches), 3) if pitches else None

        fx1, fy1, fx2, fy2 = get_body_bbox_mm(fp)
        edge_clearances = [fx1 - bx1, bx2 - fx2, fy1 - by1, by2 - fy2]
        body_to_edge_mm = round(min(edge_clearances), 3)

        bom_row = bom.get(ref)
        bom_body_mm = extract_bom_body(bom_row) if bom_row else None
        mpn = (bom_row.get("MPN tham khảo") or "").strip() if bom_row else ""

        reasons: list[str] = []
        status = "PASS"

        if bom_row is None:
            status = "FAIL"
            reasons.append("Missing from BOM CSV")
        if drill_mm is not None and drill_mm < 0.65:
            status = "FAIL"
            reasons.append(f"Drill {drill_mm} mm < 0.65 mm min")
        if ref not in INTENTIONAL_OVERHANG_REFS:
            if body_to_edge_mm < 0.0:
                status = "FAIL"
                reasons.append(f"Body overhangs edge by {-body_to_edge_mm:.2f} mm")
            elif body_to_edge_mm < 0.50 and status != "FAIL":
                status = "WARN"
                reasons.append(f"Body edge clearance {body_to_edge_mm:.2f} mm < 0.50 mm")
        else:
            if body_to_edge_mm < 0.0 and status == "PASS":
                reasons.append(f"Intentional edge overhang ({-body_to_edge_mm:.2f} mm)")

        if bom_row and not mpn and ref not in MECHANICAL_ONLY_REFS and status == "PASS":
            status = "WARN"
            reasons.append("Missing reference MPN")

        items.append({
            "ref": ref,
            "value": val,
            "drill_mm": drill_mm,
            "pitch_mm": pitch_mm,
            "body_to_edge_mm": body_to_edge_mm,
            "bom_body_mm": bom_body_mm,
            "status": status,
            "reasons": reasons,
        })

    summary = {
        "total": len(items),
        "PASS": sum(1 for x in items if x["status"] == "PASS"),
        "WARN": sum(1 for x in items if x["status"] == "WARN"),
        "FAIL": sum(1 for x in items if x["status"] == "FAIL"),
    }
    return {"summary": summary, "items": items}


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit PCB footprints against BOM CSV.")
    parser.add_argument("pcb", type=Path, help="Path to .kicad_pcb")
    parser.add_argument("bom", type=Path, help="Path to BOM CSV")
    parser.add_argument("--json", type=Path, required=True, help="Output JSON path")
    args = parser.parse_args()

    res = audit_pcb_vs_bom(args.pcb, args.bom)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    s = res["summary"]
    print(f"BOM vs FP Audit — total={s['total']} | PASS={s['PASS']} | WARN={s['WARN']} | FAIL={s['FAIL']}")
    for item in res["items"]:
        if item["status"] != "PASS" or item["reasons"]:
            print(
                f"  [{item['status']}] {item['ref']} ({item['value']}): "
                f"drill={item['drill_mm']} pitch={item['pitch_mm']} edge={item['body_to_edge_mm']}mm — {'; '.join(item['reasons'])}"
            )


if __name__ == "__main__":
    main()
