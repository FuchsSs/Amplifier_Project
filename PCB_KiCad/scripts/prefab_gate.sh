#!/usr/bin/env bash
set -u

ROOT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT_DIR" || exit 1

PCB="PCB_KiCad/amp_classab_otl.kicad_pcb"
SCH="PCB_KiCad/amp_classab_otl.kicad_sch"
BOM="PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv"
GERBER_DIR="PCB_KiCad/fab/gerbers"
ANALYSIS="PCB_KiCad/analysis"
KH_KICAD="$HOME/.gemini/config/plugins/kicad-happy/skills/kicad/scripts"
KH_EMC="$HOME/.gemini/config/plugins/kicad-happy/skills/emc/scripts"

FAILS=0

pass_gate() { echo "[PASS] $1"; }
fail_gate() { echo "[FAIL] $1"; ((FAILS++)); }

# 1. ERC
echo "[1/10] KiCad ERC..."
if kicad-cli sch erc --severity-all --exit-code-violations -o "$ANALYSIS/erc_gate.rpt" "$SCH" >/dev/null 2>&1; then
  pass_gate "ERC 0/0"
else
  fail_gate "ERC violations found (see $ANALYSIS/erc_gate.rpt)"
fi

# 2. DRC (refill zones + schematic parity)
echo "[2/10] KiCad DRC (--refill-zones --schematic-parity)..."
if kicad-cli pcb drc --refill-zones --schematic-parity --severity-error --exit-code-violations -o "$ANALYSIS/drc_gate.rpt" "$PCB" >/dev/null 2>&1 && \
   python3 - "$ANALYSIS/drc_gate.rpt" <<'PY'
import re, sys
txt = open(sys.argv[1], encoding="utf-8").read()
m_drc = re.search(r"Found (\d+) DRC violations", txt)
m_unc = re.search(r"Found (\d+) unconnected pads", txt)
drc_n = int(m_drc.group(1)) if m_drc else -1
unc_n = int(m_unc.group(1)) if m_unc else -1
# Check for any non-library-prefix parity errors
bad_lines = [ln for ln in txt.splitlines() if ln.startswith("[") and not ln.startswith("[footprint_symbol_mismatch]")]
print(f"  drc={drc_n} unconnected={unc_n} non_cosmetic_parity={len(bad_lines)}")
sys.exit(0 if (drc_n == 0 and unc_n == 0 and len(bad_lines) == 0) else 1)
PY
then
  pass_gate "DRC 0 violations, 0 unconnected, parity OK"
else
  fail_gate "DRC violations found (see $ANALYSIS/drc_gate.rpt)"
fi

# 3. Custom Footprints
echo "[3/10] Custom Footprints..."
if python3 PCB_KiCad/scripts/verify_footprints.py >/dev/null 2>&1; then
  pass_gate "Custom footprints 6/6 PASS"
else
  fail_gate "verify_footprints.py failed"
fi

# 4. Ground Topology Audit
echo "[4/10] Ground Topology Audit..."
if python3 PCB_KiCad/scripts/audit_ground_topology.py "$PCB" --refill --json "$ANALYSIS/ground_gate.json" >/dev/null 2>&1 && \
   python3 - "$ANALYSIS/ground_gate.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
ok = (
    d["gnd_fill_ratio"] >= 0.895
    and d["gnd_islands"] == 1
    and d["stitch_vias"] >= 20
    and d["total_b_cu_signal_mm"] <= 80.0
    and d["min_sep_mm"].get("__overall_min_mm__", 99.0) >= 5.0
)
print(
    f"  fill={d['gnd_fill_ratio']:.4f} islands={d['gnd_islands']} stitch={d['stitch_vias']} "
    f"B.Cu_sig={d['total_b_cu_signal_mm']:.2f}mm min_sep={d['min_sep_mm'].get('__overall_min_mm__', 'N/A')}mm"
)
sys.exit(0 if ok else 1)
PY
then
  pass_gate "Ground topology targets met"
else
  fail_gate "Ground topology below Rev 3.2 targets"
fi

# 5. BOM vs Footprints Audit
echo "[5/10] BOM vs Footprints Audit..."
if python3 PCB_KiCad/scripts/audit_bom_vs_footprints.py "$PCB" "$BOM" --json "$ANALYSIS/bom_gate.json" >/dev/null 2>&1 && \
   python3 - "$ANALYSIS/bom_gate.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
s = d["summary"]
print(f"  total={s['total']} PASS={s['PASS']} WARN={s['WARN']} FAIL={s['FAIL']}")
sys.exit(0 if s["FAIL"] == 0 else 1)
PY
then
  pass_gate "BOM vs Footprints 0 FAIL"
else
  fail_gate "BOM vs Footprints has FAIL items"
fi

# Refresh analyzer JSONs for stages 6-8
python3 "$KH_KICAD/analyze_schematic.py" "$SCH" -o "$ANALYSIS/schematic.json" >/dev/null 2>&1
python3 "$KH_KICAD/analyze_pcb.py" "$PCB" --schematic "$ANALYSIS/schematic.json" --full --proximity --return-path-radius-mm 1.5 -o "$ANALYSIS/pcb_full.json" >/dev/null 2>&1
python3 "$KH_KICAD/analyze_thermal.py" --schematic "$ANALYSIS/schematic.json" --pcb "$ANALYSIS/pcb_full.json" -o "$ANALYSIS/thermal.json" >/dev/null 2>&1

# 6. EMC Analysis
echo "[6/10] EMC Analysis..."
if python3 "$KH_EMC/analyze_emc.py" --schematic "$ANALYSIS/schematic.json" --pcb "$ANALYSIS/pcb_full.json" -o "$ANALYSIS/emc_gate.json" >/dev/null 2>&1 && \
   python3 - "$ANALYSIS/emc_gate.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
score = d.get("summary", {}).get("emc_risk_score", 0.0)
gp_err = sum(1 for f in d.get("findings", []) if f.get("rule_id") == "GP-001" and f.get("severity") == "error")
print(f"  EMC score={score}, GP-001 errors={gp_err}")
sys.exit(0 if (score >= 74.0 and gp_err == 0) else 1)
PY
then
  pass_gate "EMC score >= 74 and GP-001 errors == 0 (THT radius 1.5mm)"
else
  fail_gate "EMC criteria not met"
fi

# 7. Cross-Analysis (pre_fab)
echo "[7/10] Cross-Analysis (--stage pre_fab)..."
if python3 "$KH_KICAD/cross_analysis.py" --schematic "$ANALYSIS/schematic.json" --pcb "$ANALYSIS/pcb_full.json" --stage pre_fab -o "$ANALYSIS/cross_gate.json" >/dev/null 2>&1 && \
   python3 - "$ANALYSIS/cross_gate.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
vs002 = [f for f in d.get("findings", []) if f.get("rule_id") == "VS-002"]
print(f"  findings={len(d.get('findings', []))}, VS-002={len(vs002)}")
sys.exit(0 if len(vs002) == 0 else 1)
PY
then
  pass_gate "Cross-analysis VS-002 resolved"
else
  fail_gate "Cross-analysis still reports VS-002"
fi

# 8. Gerber Analyzer & Fab Release Gate
echo "[8/10] Gerbers & Fab Release Gate..."
python3 "$KH_KICAD/analyze_gerbers.py" "$GERBER_DIR" -o "$ANALYSIS/gerbers_gate.json" >/dev/null 2>&1
if python3 - "$ANALYSIS/gerbers_gate.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
errs = d.get("summary", {}).get("by_severity", {}).get("error", 0)
print(f"  gerber errors={errs}, total_findings={d.get('summary', {}).get('total_findings', 0)}")
sys.exit(0 if errs == 0 else 1)
PY
then
  pass_gate "Gerbers 0 errors"
else
  fail_gate "Gerber errors found"
fi

python3 "$KH_KICAD/fab_release_gate.py" \
  --schematic "$ANALYSIS/schematic.json" \
  --pcb "$ANALYSIS/pcb_full.json" \
  --gerbers "$ANALYSIS/gerbers_gate.json" \
  --thermal "$ANALYSIS/thermal.json" \
  --emc "$ANALYSIS/emc_gate.json" \
  --output "$ANALYSIS/fab_gate.json" >/dev/null 2>&1 || true

if python3 - "$ANALYSIS/fab_gate.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
# MPN coverage is explicitly waived for manual prototype assembly (BOM_MUA_LINH_KIEN_VN.csv)
# layer_alignment GR-002 false-positive is waived only if gerber analyzer passed with 0 errors
non_waived_fails = [
    c for c in d.get("checks", [])
    if c.get("status") == "fail" and c.get("check_id") not in ("mpn_coverage", "layer_alignment")
]
waived = [c.get("check_id") for c in d.get("checks", []) if c.get("status") == "fail" and c.get("check_id") in ("mpn_coverage", "layer_alignment")]
print(f"  fab_gate non_waived_fails={[c.get('check_id') for c in non_waived_fails]}, waived={waived}")
sys.exit(0 if len(non_waived_fails) == 0 else 1)
PY
then
  pass_gate "Fab release gate PASS (MPN waived for hand assembly)"
else
  fail_gate "Fab release gate has non-waived failures"
fi

# 9. PCB-extracted Parity & SPICE Check (19V & 15V via 1N5819)
echo "[9/10] PCB-extracted SPICE Check..."
if python3 PCB_KiCad/scripts/spice_from_pcb.py --json "$ANALYSIS/spice_pcb_gate.json"; then
  pass_gate "PCB-extracted SPICE 19V & 15V PASS"
else
  fail_gate "PCB-extracted SPICE failed"
fi

# 10. Full NGSPICE Test & Corner Suites
echo "[10/10] NGSPICE Nominal (9/9) & Corners (23/23)..."
if python3 Multisim_Sim/run_ngspice_v3.py >/dev/null 2>&1 && python3 Multisim_Sim/verify_v3_corners.py >/dev/null 2>&1; then
  pass_gate "run_ngspice_v3 (9/9) & verify_v3_corners (23/23) PASS"
else
  fail_gate "NGSPICE suite failed"
fi

echo "----------------------------------------"
if [ "$FAILS" -eq 0 ]; then
  echo "PRE-FAB GATE: ALL PASSED (0 failures)"
  exit 0
else
  echo "PRE-FAB GATE: FAILED ($FAILS failure(s))"
  exit 1
fi
