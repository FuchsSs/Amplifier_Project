#!/usr/bin/env python3
"""Verify all custom KiCad 10 footprints in libs/amp_custom.pretty/ and export SVGs."""

from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path
from typing import Any


PCB_KICAD_DIR = Path(__file__).resolve().parent.parent
PRETTY_DIR = PCB_KICAD_DIR / "libs" / "amp_custom.pretty"
SVG_OUT_DIR = PCB_KICAD_DIR / "analysis" / "fp_svg"

MIN_PAD_CLEARANCE_MM = 0.30
MIN_HOLE_WALL_MM = 0.25
MIN_ANNULAR_RING_MM = 0.15
MIN_SILK_CLEARANCE_MM = 0.15
MIN_SILK_TEXT_MM = 1.00

EXPECTED_SPECS: dict[str, dict[str, Any]] = {
    "BarrelJack_DC005_5.5x2.1mm": {
        "pth_pins": {"1", "2", "3"},
        "pth_count": 3,
        "npth_count": 0,
        "min_drill": 3.30,
        "required_coords": {
            ("1", 0.0, 0.0),
            ("2", -2.5, 4.8),
            ("3", -6.0, 0.0),
        },
    },
    "AudioJack_3.5mm_3F07_THT": {
        "pth_pins": {"1", "2", "3", "4", "5"},
        "pth_count": 5,
        "npth_count": 5,
        "min_drill": 1.75,
        "required_coords": {
            ("1", 0.0, 0.0),
            ("2", 5.0, -5.0),
            ("3", 5.0, -2.5),
            ("4", 5.0, 2.5),
            ("5", 5.0, 5.0),
        },
    },
    "Potentiometer_3296W_3296Y_Universal": {
        "pth_pins": {"1", "2", "3"},
        "pth_count": 4,
        "npth_count": 0,
        "min_drill": 0.90,
        "required_coords": {
            ("1", 0.0, 0.0),
            ("2", -2.54, 0.0),
            ("2", -2.54, 2.54),
            ("3", -5.08, 0.0),
        },
    },
    "CP_Radial_D10_DualPitch_P3.5_P5.0": {
        "pth_pins": {"1", "2"},
        "pth_count": 3,
        "npth_count": 0,
        "min_drill": 1.00,
        "required_coords": {
            ("1", 0.0, 0.0),
            ("2", 3.5, 0.0),
            ("2", 6.0, 0.0),
        },
    },
    "R_Cement_5W_Horizontal_P30.48mm": {
        "pth_pins": {"1", "2"},
        "pth_count": 2,
        "npth_count": 0,
        "min_drill": 1.20,
        "required_coords": {
            ("1", 0.0, 0.0),
            ("2", 30.48, 0.0),
        },
    },
    "Potentiometer_WH148_Horizontal": {
        "pth_pins": {"1", "2", "3"},
        "pth_count": 3,
        "npth_count": 0,
        "min_drill": 1.20,
        "required_coords": {
            ("1", 0.0, 0.0),
            ("2", 0.0, 5.0),
            ("3", 0.0, 10.0),
        },
    },
}


def parse_sexpr(text: str) -> list[Any]:
    """Parse a KiCad S-expression file into nested Python lists/atoms."""
    tokens: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c.isspace():
            i += 1
        elif c in ("(", ")"):
            tokens.append(c)
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while j < n:
                ch = text[j]
                if ch == "\\" and j + 1 < n:
                    buf.append(text[j + 1])
                    j += 2
                elif ch == '"':
                    break
                else:
                    buf.append(ch)
                    j += 1
            tokens.append('"' + "".join(buf) + '"')
            i = j + 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in ("(", ")"):
                j += 1
            tokens.append(text[i:j])
            i = j

    stack: list[list[Any]] = [[]]
    for tok in tokens:
        if tok == "(":
            lst: list[Any] = []
            stack[-1].append(lst)
            stack.append(lst)
        elif tok == ")":
            if len(stack) == 1:
                raise ValueError("Unbalanced closing ')' in S-expression")
            stack.pop()
        else:
            stack[-1].append(tok)
    if len(stack) != 1:
        raise ValueError("Unclosed '(' in S-expression")
    if len(stack[0]) != 1:
        raise ValueError(f"Expected 1 root S-expression, found {len(stack[0])}")
    return stack[0][0]


def unquote(atom: Any) -> str:
    s = str(atom)
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        return s[1:-1]
    return s


def find_children(node: list[Any], tag: str) -> list[list[Any]]:
    return [c for c in node if isinstance(c, list) and c and c[0] == tag]


def find_one(node: list[Any], tag: str) -> list[Any] | None:
    hits = find_children(node, tag)
    return hits[0] if hits else None


def pad_sdf(pad: dict[str, Any], px: float, py: float) -> float:
    """Signed distance from point (px, py) to pad copper boundary (<=0 inside)."""
    dx = px - pad["x"]
    dy = py - pad["y"]
    ang = -math.radians(pad["rot"])
    lx = dx * math.cos(ang) - dy * math.sin(ang)
    ly = dx * math.sin(ang) + dy * math.cos(ang)

    w = pad["w"]
    h = pad["h"]
    shape = pad["shape"]

    if shape == "circle":
        return math.hypot(lx, ly) - w / 2.0

    if shape == "oval":
        if abs(w - h) < 1e-9:
            return math.hypot(lx, ly) - w / 2.0
        if w > h:
            r = h / 2.0
            half_seg = (w - h) / 2.0
            cx = max(-half_seg, min(half_seg, lx))
            return math.hypot(lx - cx, ly) - r
        r = w / 2.0
        half_seg = (h - w) / 2.0
        cy = max(-half_seg, min(half_seg, ly))
        return math.hypot(lx, ly - cy) - r

    if shape == "rect":
        qx = abs(lx) - w / 2.0
        qy = abs(ly) - h / 2.0
        return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)

    if shape == "roundrect":
        r = min(w, h) * pad.get("rratio", 0.25)
        qx = abs(lx) - (w / 2.0 - r)
        qy = abs(ly) - (h / 2.0 - r)
        return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r

    raise ValueError(f"Unsupported pad shape: {shape}")


def pad_sample_boundary(pad: dict[str, Any], steps: int = 128) -> list[tuple[float, float]]:
    """Sample points on the copper perimeter of a pad in footprint coordinates."""
    w, h = pad["w"], pad["h"]
    shape = pad["shape"]
    ang = math.radians(pad["rot"])
    ca, sa = math.cos(ang), math.sin(ang)
    pts: list[tuple[float, float]] = []

    def emit(lx: float, ly: float) -> None:
        pts.append((pad["x"] + lx * ca - ly * sa, pad["y"] + lx * sa + ly * ca))

    if shape == "circle":
        r = w / 2.0
        for k in range(steps):
            t = 2.0 * math.pi * k / steps
            emit(r * math.cos(t), r * math.sin(t))
        return pts

    if shape == "oval":
        r = min(w, h) / 2.0
        if w >= h:
            hs = (w - h) / 2.0
            for k in range(steps // 2):
                t = -math.pi / 2 + math.pi * k / max(1, steps // 2 - 1)
                emit(hs + r * math.cos(t), r * math.sin(t))
            for k in range(steps // 2):
                t = math.pi / 2 + math.pi * k / max(1, steps // 2 - 1)
                emit(-hs + r * math.cos(t), r * math.sin(t))
        else:
            hs = (h - w) / 2.0
            for k in range(steps // 2):
                t = 0.0 + math.pi * k / max(1, steps // 2 - 1)
                emit(r * math.cos(t), hs + r * math.sin(t))
            for k in range(steps // 2):
                t = math.pi + math.pi * k / max(1, steps // 2 - 1)
                emit(r * math.cos(t), -hs + r * math.sin(t))
        return pts

    if shape == "roundrect":
        r = min(w, h) * pad.get("rratio", 0.25)
        hx = w / 2.0 - r
        hy = h / 2.0 - r
        corners = [(hx, hy, 0.0), (-hx, hy, math.pi / 2), (-hx, -hy, math.pi), (hx, -hy, 3 * math.pi / 2)]
        per_corner = max(8, steps // 4)
        for cx, cy, start in corners:
            for k in range(per_corner + 1):
                t = start + (math.pi / 2) * k / per_corner
                emit(cx + r * math.cos(t), cy + r * math.sin(t))
        return pts

    # rect
    for x in (-w / 2, 0.0, w / 2):
        emit(x, -h / 2)
        emit(x, h / 2)
    for y in (-h / 2, 0.0, h / 2):
        emit(-w / 2, y)
        emit(w / 2, y)
    return pts


def pad_to_pad_clearance(p1: dict[str, Any], p2: dict[str, Any]) -> float:
    """Compute exact 2D edge-to-edge clearance between two pads."""
    b1 = pad_sample_boundary(p1)
    b2 = pad_sample_boundary(p2)
    d1 = min(pad_sdf(p2, x, y) for x, y in b1)
    d2 = min(pad_sdf(p1, x, y) for x, y in b2)
    # Also check vertex-to-vertex for corner-to-corner precision
    d_pts = min(math.hypot(x1 - x2, y1 - y2) for x1, y1 in b1 for x2, y2 in b2)
    return min(d1, d2, d_pts)


def dist_point_to_segment(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    vx, vy = x2 - x1, y2 - y1
    seg_len2 = vx * vx + vy * vy
    if seg_len2 < 1e-12:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * vx + (py - y1) * vy) / seg_len2))
    return math.hypot(px - (x1 + t * vx), py - (y1 + t * vy))


def sample_segment(x1: float, y1: float, x2: float, y2: float, step: float = 0.1) -> list[tuple[float, float]]:
    length = math.hypot(x2 - x1, y2 - y1)
    n = max(2, int(math.ceil(length / step)) + 1)
    return [(x1 + (x2 - x1) * k / (n - 1), y1 + (y2 - y1) * k / (n - 1)) for k in range(n)]


def extract_pads(tree: list[Any]) -> list[dict[str, Any]]:
    pads: list[dict[str, Any]] = []
    for p in find_children(tree, "pad"):
        num = unquote(p[1])
        ptype = str(p[2])
        shape = str(p[3])
        at_node = find_one(p, "at")
        size_node = find_one(p, "size")
        drill_node = find_one(p, "drill")
        rr_node = find_one(p, "roundrect_rratio")
        if not at_node or not size_node or not drill_node:
            raise ValueError(f"Pad {num!r} missing at/size/drill")
        x = float(at_node[1])
        y = float(at_node[2])
        rot = float(at_node[3]) if len(at_node) > 3 else 0.0
        w = float(size_node[1])
        h = float(size_node[2])
        if drill_node[1] == "oval":
            drill = max(float(drill_node[2]), float(drill_node[3]))
        else:
            drill = float(drill_node[1])
        rratio = float(rr_node[1]) if rr_node else 0.0
        pads.append(
            {
                "num": num,
                "type": ptype,
                "shape": shape,
                "x": x,
                "y": y,
                "rot": rot,
                "w": w,
                "h": h,
                "drill": drill,
                "rratio": rratio,
            }
        )
    return pads


def verify_footprint(mod_path: Path) -> list[str]:
    """Verify a single .kicad_mod file and return list of errors (empty = pass)."""
    errors: list[str] = []
    name = mod_path.stem
    tree = parse_sexpr(mod_path.read_text(encoding="utf-8"))
    if tree[0] != "footprint":
        return [f"{name}: root node is {tree[0]!r}, expected 'footprint'"]

    fp_name = unquote(tree[1])
    if fp_name != name:
        errors.append(f"{name}: internal footprint name {fp_name!r} != filename {name!r}")

    pads = extract_pads(tree)
    pth_pads = [p for p in pads if p["type"] == "thru_hole"]
    npth_pads = [p for p in pads if p["type"] == "np_thru_hole"]

    if not pth_pads:
        errors.append(f"{name}: no thru_hole pads found")
        return errors

    # Check expected spec if present
    spec = EXPECTED_SPECS.get(name)
    if spec:
        got_pins = {p["num"] for p in pth_pads}
        if got_pins != spec["pth_pins"]:
            errors.append(f"{name}: PTH pin set {sorted(got_pins)} != expected {sorted(spec['pth_pins'])}")
        if len(pth_pads) != spec["pth_count"]:
            errors.append(f"{name}: PTH pad count {len(pth_pads)} != expected {spec['pth_count']}")
        if len(npth_pads) != spec["npth_count"]:
            errors.append(f"{name}: NPTH count {len(npth_pads)} != expected {spec['npth_count']}")
        for req_num, rx, ry in spec["required_coords"]:
            matched = any(
                p["num"] == req_num and math.hypot(p["x"] - rx, p["y"] - ry) < 1e-3
                for p in pth_pads
            )
            if not matched:
                errors.append(f"{name}: missing pad {req_num!r} at ({rx}, {ry})")
        min_drill_actual = min(p["drill"] for p in pth_pads)
        if min_drill_actual + 1e-6 < spec["min_drill"]:
            errors.append(f"{name}: min drill {min_drill_actual:.3f}mm < {spec['min_drill']:.3f}mm")

    # Annular ring & drill checks on PTH pads
    for p in pth_pads:
        if not p["num"]:
            errors.append(f"{name}: PTH pad at ({p['x']}, {p['y']}) has empty pin number")
        annular = (min(p["w"], p["h"]) - p["drill"]) / 2.0
        if annular + 1e-6 < MIN_ANNULAR_RING_MM:
            errors.append(
                f"{name}: pad {p['num']!r} ({p['x']},{p['y']}) annular ring {annular:.3f}mm < {MIN_ANNULAR_RING_MM}mm"
            )

    # Pad-to-pad copper clearance & hole-to-hole wall clearance
    min_copper_clr = float("inf")
    min_hole_wall = float("inf")
    for i in range(len(pth_pads)):
        for j in range(i + 1, len(pth_pads)):
            p1, p2 = pth_pads[i], pth_pads[j]
            clr = pad_to_pad_clearance(p1, p2)
            min_copper_clr = min(min_copper_clr, clr)
            if clr + 1e-6 < MIN_PAD_CLEARANCE_MM:
                errors.append(
                    f"{name}: pad {p1['num']}({p1['x']},{p1['y']}) <-> {p2['num']}({p2['x']},{p2['y']}) "
                    f"copper clearance {clr:.3f}mm < {MIN_PAD_CLEARANCE_MM}mm"
                )
            wall = math.hypot(p1["x"] - p2["x"], p1["y"] - p2["y"]) - (p1["drill"] + p2["drill"]) / 2.0
            min_hole_wall = min(min_hole_wall, wall)
            if wall + 1e-6 < MIN_HOLE_WALL_MM:
                errors.append(
                    f"{name}: drill wall {p1['num']} <-> {p2['num']} = {wall:.3f}mm < {MIN_HOLE_WALL_MM}mm"
                )

    for p1 in pth_pads:
        for p2 in npth_pads:
            clr = pad_to_pad_clearance(p1, p2)
            if clr + 1e-6 < MIN_HOLE_WALL_MM:
                errors.append(
                    f"{name}: pad {p1['num']} <-> NPTH({p2['x']},{p2['y']}) clearance {clr:.3f}mm < {MIN_HOLE_WALL_MM}mm"
                )
            wall = math.hypot(p1["x"] - p2["x"], p1["y"] - p2["y"]) - (p1["drill"] + p2["drill"]) / 2.0
            min_hole_wall = min(min_hole_wall, wall)
            if wall + 1e-6 < MIN_HOLE_WALL_MM:
                errors.append(f"{name}: hole wall PTH <-> NPTH = {wall:.3f}mm < {MIN_HOLE_WALL_MM}mm")

    # Courtyard check (non-empty, non-zero bounding box, encloses all pads)
    crtyd_pts: list[tuple[float, float]] = []
    for tag in ("fp_line", "fp_rect", "fp_poly", "fp_circle"):
        for node in find_children(tree, tag):
            layer_n = find_one(node, "layer")
            if not layer_n or unquote(layer_n[1]) != "F.CrtYd":
                continue
            if tag in ("fp_line", "fp_rect"):
                s = find_one(node, "start")
                e = find_one(node, "end")
                if s and e:
                    crtyd_pts.extend([(float(s[1]), float(s[2])), (float(e[1]), float(e[2]))])
            elif tag == "fp_poly":
                pts_n = find_one(node, "pts")
                if pts_n:
                    for xy in find_children(pts_n, "xy"):
                        crtyd_pts.append((float(xy[1]), float(xy[2])))
            elif tag == "fp_circle":
                c = find_one(node, "center")
                e = find_one(node, "end")
                if c and e:
                    cx, cy = float(c[1]), float(c[2])
                    r = math.hypot(float(e[1]) - cx, float(e[2]) - cy)
                    crtyd_pts.extend([(cx - r, cy - r), (cx + r, cy + r)])

    if len(crtyd_pts) < 2:
        errors.append(f"{name}: empty F.CrtYd courtyard")
    else:
        xs = [pt[0] for pt in crtyd_pts]
        ys = [pt[1] for pt in crtyd_pts]
        cw = max(xs) - min(xs)
        ch = max(ys) - min(ys)
        if cw < 1.0 or ch < 1.0:
            errors.append(f"{name}: degenerate F.CrtYd size {cw:.2f}x{ch:.2f}mm")
        for p in pads:
            if (
                p["x"] - p["w"] / 2.0 < min(xs) - 1e-6
                or p["x"] + p["w"] / 2.0 > max(xs) + 1e-6
                or p["y"] - p["h"] / 2.0 < min(ys) - 1e-6
                or p["y"] + p["h"] / 2.0 > max(ys) + 1e-6
            ):
                errors.append(f"{name}: pad {p['num']!r} extends outside F.CrtYd")

    # Silkscreen clearance against copper pads & min text height
    silk_segments: list[tuple[float, float, float, float, float]] = []
    for node in find_children(tree, "fp_line"):
        layer_n = find_one(node, "layer")
        if layer_n and unquote(layer_n[1]) == "F.SilkS":
            s = find_one(node, "start")
            e = find_one(node, "end")
            st = find_one(node, "stroke")
            sw = float(find_one(st, "width")[1]) if st and find_one(st, "width") else 0.12
            if s and e:
                silk_segments.append((float(s[1]), float(s[2]), float(e[1]), float(e[2]), sw))
    for node in find_children(tree, "fp_rect"):
        layer_n = find_one(node, "layer")
        if layer_n and unquote(layer_n[1]) == "F.SilkS":
            s = find_one(node, "start")
            e = find_one(node, "end")
            st = find_one(node, "stroke")
            sw = float(find_one(st, "width")[1]) if st and find_one(st, "width") else 0.12
            if s and e:
                x1, y1 = float(s[1]), float(s[2])
                x2, y2 = float(e[1]), float(e[2])
                silk_segments.extend([
                    (x1, y1, x2, y1, sw),
                    (x2, y1, x2, y2, sw),
                    (x2, y2, x1, y2, sw),
                    (x1, y2, x1, y1, sw),
                ])

    min_silk_clr = float("inf")
    for x1, y1, x2, y2, sw in silk_segments:
        pts = sample_segment(x1, y1, x2, y2, step=0.1)
        for p in pth_pads:
            d = min(pad_sdf(p, sx, sy) for sx, sy in pts) - sw / 2.0
            min_silk_clr = min(min_silk_clr, d)
            if d + 1e-6 < MIN_SILK_CLEARANCE_MM:
                errors.append(
                    f"{name}: F.SilkS line ({x1},{y1})->({x2},{y2}) too close to pad {p['num']}: {d:.3f}mm < {MIN_SILK_CLEARANCE_MM}mm"
                )

    for node in find_children(tree, "fp_circle"):
        layer_n = find_one(node, "layer")
        if layer_n and unquote(layer_n[1]) == "F.SilkS":
            c = find_one(node, "center")
            e = find_one(node, "end")
            st = find_one(node, "stroke")
            sw = float(find_one(st, "width")[1]) if st and find_one(st, "width") else 0.12
            if c and e:
                cx, cy = float(c[1]), float(c[2])
                r = math.hypot(float(e[1]) - cx, float(e[2]) - cy)
                pts = [(cx + r * math.cos(2 * math.pi * k / 120), cy + r * math.sin(2 * math.pi * k / 120)) for k in range(120)]
                for p in pth_pads:
                    d = min(pad_sdf(p, sx, sy) for sx, sy in pts) - sw / 2.0
                    min_silk_clr = min(min_silk_clr, d)
                    if d + 1e-6 < MIN_SILK_CLEARANCE_MM:
                        errors.append(
                            f"{name}: F.SilkS circle ({cx},{cy},r={r:.2f}) too close to pad {p['num']}: {d:.3f}mm"
                        )

    # Check silkscreen text height >= 1.0mm
    for tag in ("property", "fp_text"):
        for node in find_children(tree, tag):
            layer_n = find_one(node, "layer")
            if not layer_n or unquote(layer_n[1]) != "F.SilkS":
                continue
            eff = find_one(node, "effects")
            font = find_one(eff, "font") if eff else None
            sz = find_one(font, "size") if font else None
            if sz:
                th = min(float(sz[1]), float(sz[2]))
                if th + 1e-6 < MIN_SILK_TEXT_MM:
                    errors.append(f"{name}: F.SilkS text {unquote(node[1])!r} height {th:.2f}mm < {MIN_SILK_TEXT_MM}mm")

    if not errors:
        cw = max(pt[0] for pt in crtyd_pts) - min(pt[0] for pt in crtyd_pts)
        ch = max(pt[1] for pt in crtyd_pts) - min(pt[1] for pt in crtyd_pts)
        clr_str = f"{min_copper_clr:.3f}mm" if math.isfinite(min_copper_clr) else "n/a"
        silk_str = f"{min_silk_clr:.3f}mm" if math.isfinite(min_silk_clr) else "n/a"
        print(
            f"[PASS] {name}: PTH={len(pth_pads)} {sorted({p['num'] for p in pth_pads})}, "
            f"NPTH={len(npth_pads)}, min_drill={min(p['drill'] for p in pth_pads):.2f}mm, "
            f"min_pad_clr={clr_str}, min_hole_wall={min_hole_wall:.3f}mm, "
            f"min_silk_clr={silk_str}, crtyd={cw:.2f}x{ch:.2f}mm"
        )
    return errors


def check_pcbnew_load(mod_files: list[Path]) -> list[str]:
    errors: list[str] = []
    try:
        import pcbnew  # type: ignore
    except ImportError:
        return errors

    for mod in mod_files:
        fp = pcbnew.FootprintLoad(str(PRETTY_DIR), mod.stem)
        if fp is None:
            errors.append(f"{mod.stem}: pcbnew.FootprintLoad returned None")
        elif fp.GetPadCount() == 0:
            errors.append(f"{mod.stem}: pcbnew loaded 0 pads")
    return errors


def export_svgs(mod_files: list[Path]) -> list[str]:
    SVG_OUT_DIR.mkdir(parents=True, exist_ok=True)
    cmd = ["kicad-cli", "fp", "export", "svg", "--output", str(SVG_OUT_DIR), str(PRETTY_DIR)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    errors: list[str] = []
    if res.returncode != 0:
        errors.append(f"kicad-cli fp export svg failed (exit {res.returncode}): {res.stderr.strip()}")
        return errors

    for mod in mod_files:
        svg = SVG_OUT_DIR / f"{mod.stem}.svg"
        if not svg.exists() or svg.stat().st_size == 0:
            errors.append(f"Missing or empty SVG output: {svg}")
    return errors


def main() -> int:
    if not PRETTY_DIR.is_dir():
        print(f"ERROR: Missing footprint library directory: {PRETTY_DIR}", file=sys.stderr)
        return 1

    mod_files = sorted(PRETTY_DIR.glob("*.kicad_mod"))
    if not mod_files:
        print(f"ERROR: No .kicad_mod files found in {PRETTY_DIR}", file=sys.stderr)
        return 1

    missing_expected = set(EXPECTED_SPECS) - {m.stem for m in mod_files}
    all_errors: list[str] = []
    if missing_expected:
        all_errors.append(f"Missing expected footprints: {sorted(missing_expected)}")

    for mod in mod_files:
        all_errors.extend(verify_footprint(mod))

    all_errors.extend(check_pcbnew_load(mod_files))
    all_errors.extend(export_svgs(mod_files))

    if all_errors:
        print("\nVERIFICATION FAILED:", file=sys.stderr)
        for err in all_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"\nALL {len(mod_files)} CUSTOM FOOTPRINTS PASSED AND EXPORTED TO {SVG_OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
