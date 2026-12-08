#!/usr/bin/env python3
"""Verify PCB pin-net parity against schematic and run ngspice checks at 19V and 15V (via 1N5819)."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import pcbnew

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
SCH_PATH = ROOT_DIR / "PCB_KiCad" / "amp_classab_otl.kicad_sch"
PCB_PATH = ROOT_DIR / "PCB_KiCad" / "amp_classab_otl.kicad_pcb"
NGSPICE_RUNNER = ROOT_DIR / "Multisim_Sim" / "run_ngspice_v3.py"


def extract_pcb_pin_nets(pcb_path: Path) -> dict[tuple[str, str], str]:
    board = pcbnew.LoadBoard(str(pcb_path))
    pin_nets: dict[tuple[str, str], str] = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if (ref.startswith("H") and ref[1:].isdigit()) or (ref.startswith("TP") and ref[2:].isdigit()):
            continue
        for pad in fp.Pads():
            pin = str(pad.GetNumber())
            net = pad.GetNetname() or ""
            if net:
                pin_nets[(ref, pin)] = net
    return pin_nets


def run_v3_sim(vcc_v: float) -> dict[str, Any]:
    proc = subprocess.run(
        [sys.executable, str(NGSPICE_RUNNER), "--vcc", str(vcc_v)],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
    )
    txt = proc.stdout + "\n" + proc.stderr
    m_tran = re.search(r"Pout=([0-9.]+)W,\s*THD=([0-9.]+)%", txt)
    pout = float(m_tran.group(1)) if m_tran else 0.0
    thd = float(m_tran.group(2)) if m_tran else 99.9
    ok = (proc.returncode == 0) and (pout >= 1.0) and (thd < 3.0)
    return {
        "vcc_v": vcc_v,
        "returncode": proc.returncode,
        "pout_w": pout,
        "thd_pct": thd,
        "pass": ok,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify PCB netlist parity and run ngspice checks.")
    parser.add_argument("--pcb", type=Path, default=PCB_PATH)
    parser.add_argument("--sch", type=Path, default=SCH_PATH)
    parser.add_argument("--sch-json", type=Path, default=ROOT_DIR / "PCB_KiCad" / "analysis" / "schematic.json")
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()

    pcb_pins = extract_pcb_pin_nets(args.pcb)
    sch_data = json.loads(args.sch_json.read_text(encoding="utf-8"))
    sch_pins: dict[tuple[str, str], str] = {}
    for net_name, net_obj in sch_data.get("nets", {}).items():
        for p in net_obj.get("pins", []):
            comp = p.get("component") or ""
            pin = str(p.get("pin_number") or p.get("pin") or "")
            if not comp or comp.startswith("#"):
                continue
            if (comp.startswith("H") and comp[1:].isdigit()) or (comp.startswith("TP") and comp[2:].isdigit()):
                continue
            sch_pins[(comp, pin)] = net_name

    parity_errors = []
    for k, s_net in sorted(sch_pins.items()):
        p_net = pcb_pins.get(k)
        both_nc = s_net.startswith("__unnamed_") and (p_net or "").startswith("unconnected-")
        if not both_nc and (p_net is None or s_net.lstrip("/") != p_net.lstrip("/")):
            parity_errors.append(f"{k[0]}:{k[1]} sch={s_net} pcb={p_net}")

    # Export KiCad schematic SPICE netlist to confirm valid export
    spice_cir = args.json.parent / "sch_exported.cir"
    subprocess.run(
        ["kicad-cli", "sch", "export", "netlist", "--format", "spice", "-o", str(spice_cir), str(args.sch)],
        check=True,
        capture_output=True,
        text=True,
    )

    sim_19v = run_v3_sim(19.0)
    # 15V lab supply enters before 1N5819 D_prot (~0.30V Schottky drop -> 14.7V on VCC)
    sim_15v_dprot = run_v3_sim(14.7)

    passed = (len(parity_errors) == 0) and sim_19v["pass"] and sim_15v_dprot["pass"]
    out = {
        "parity_checked": len(sch_pins),
        "parity_errors": parity_errors,
        "sim_19v": sim_19v,
        "sim_15v_via_1N5819": sim_15v_dprot,
        "pass": passed,
    }
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Parity checked: {len(sch_pins)} pins, errors={len(parity_errors)}")
    print(f"19V: Pout={sim_19v['pout_w']:.3f}W, THD={sim_19v['thd_pct']:.3f}% -> {'PASS' if sim_19v['pass'] else 'FAIL'}")
    print(f"15V (14.7V post-1N5819): Pout={sim_15v_dprot['pout_w']:.3f}W, THD={sim_15v_dprot['thd_pct']:.3f}% -> {'PASS' if sim_15v_dprot['pass'] else 'FAIL'}")
    if not passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
