# Rev 3.2 Pre-Fab Verification Report (`amp_classab_otl`)

**Verifier:** `fab-verifier` (Independent Pre-Fab Gate & Fab Package Audit)  
**Target Board:** [amp_classab_otl.kicad_pcb](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/amp_classab_otl.kicad_pcb) (commit `0b150e1`, Rev 3.2 layout-only)  
**Baseline Reference:** [00_baseline.json](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/review/00_baseline.json) (Rev 3.1)  
**Fab Package:** [PCB_KiCad/fab/](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/)  

---

## 1. Automated Pre-Fab Gate Summary (`prefab_gate.sh`)

Command executed from repository root: `bash PCB_KiCad/scripts/prefab_gate.sh` → **Exit Code `0` — `PRE-FAB GATE: ALL PASSED (0 failures)`**.

| Gate | Check | Status | Exact Observed Output / Numbers |
| :---: | :--- | :---: | :--- |
| **1/10** | KiCad ERC (`--severity-all`) | **PASS** | `0` Errors, `0` Warnings (`erc_gate.rpt`) |
| **2/10** | KiCad DRC (`--refill-zones --schematic-parity --severity-error`) | **PASS** | `0` DRC violations, `0` unconnected pads, `0` footprint/non-cosmetic parity errors (`drc_gate.rpt`) |
| **3/10** | Custom Footprints (`verify_footprints.py`) | **PASS** | `6/6` custom footprints PASS (`AudioJack_3.5mm_3F07_THT`, `BarrelJack_DC005_5.5x2.1mm`, `CP_Radial_D10_DualPitch_P3.5_P5.0`, `Potentiometer_3296W_3296Y_Universal`, `Potentiometer_WH148_Horizontal`, `R_Cement_5W_Horizontal_P30.48mm`) |
| **4/10** | Ground Topology (`audit_ground_topology.py --refill`) | **PASS** | `gnd_fill_ratio = 0.8996` (`>= 0.895`), `gnd_islands = 1`, `stitch_vias = 40/60`, `total_b_cu_signal_mm = 65.63 mm` (`<= 80.0`), `min_sep_mm = 7.406 mm` (`/FB_N|/SPK`, `>= 5.0`) |
| **5/10** | BOM vs Footprints (`audit_bom_vs_footprints.py`) | **PASS** | `total = 68`, `PASS = 68`, `WARN = 0`, `FAIL = 0` |
| **6/10** | EMC Analysis (`analyze_emc.py`, `--return-path-radius-mm 1.5`) | **PASS** | `emc_risk_score = 74.5` (`>= 74.0`), `GP-001 errors = 0` (`8` warnings, `9` `RP-001` warnings, `2` `IO-001` errors, `3` info) |
| **7/10** | Cross-Analysis (`cross_analysis.py --stage pre_fab`) | **PASS** | `total_findings = 0`, `VS-002 = 0` |
| **8/10** | Gerbers & Fab Release Gate (`analyze_gerbers.py` + `fab_release_gate.py`) | **PASS** | Gerbers: `0` errors, `0` warnings, `0` total findings. Fab gate: `11/12` pass, `non_waived_fails = []`, `waived = ['mpn_coverage']` (`layer_alignment` PASS) |
| **9/10** | PCB-Extracted Parity & SPICE (`spice_from_pcb.py`) | **PASS** | `126` pins parity checked, `errors = 0`; `19V`: `Pout = 1.170 W`, `THD = 0.465%` PASS; `15V` (`14.7V` post-`1N5819`): `Pout = 1.017 W`, `THD = 1.790%` PASS |
| **10/10** | NGSPICE Nominal & Corner Suites | **PASS** | `run_ngspice_v3.py`: `9/9` PASS (`Vmid = 9.676 V`, `Iq = 28.24 mA`, `Pout = 1.170 W`, `THD = 0.465%`, `Av = 616.15`, `22.3 Hz..70.7 kHz`, `Zin = 19.08 kΩ`, `Zout = 0.1067 Ω`); `verify_v3_corners.py`: `23/23` PASS (worst resistor `Re_buf` `346.8 mW / 1000 mW = 34.7%`) |

---

## 2. Before (Rev 3.1) vs After (Rev 3.2) Metrics Comparison

*(Rev 3.1 baseline values from [00_baseline.json](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/review/00_baseline.json) and [02_grounding_si_audit.md](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/review/02_grounding_si_audit.md).)*

| Metric | Rev 3.1 Baseline | Rev 3.2 Verified | Delta / Notes |
|---|---:|---:|---|
| **KiCad ERC (Errors / Warnings)** | `0` / `0` | **`0` / `0`** | Preserved |
| **KiCad DRC Violations / Unconnected** | `0` / `0` | **`0` / `0`** | `0` parity errors with `--schematic-parity` |
| **B.Cu Non-GND Signal Length** | `640 mm` (`00_baseline.json`; `685.32 mm` raw) | **`65.63 mm`** | **`-89.7%`** (`12` short jumpers, max `9.06 mm`) |
| **Sensitive Nets on B.Cu** | `172.41 mm` (6 nets) | **`0.00 mm`** | `100%` migrated to `F.Cu` over solid `B.Cu` GND |
| **B.Cu GND Fill Ratio** | `0.798` | **`0.8996`** | **`+0.1016`** (`+10.2 pp`), `1` continuous island |
| **Total Vias / GND Stitching Vias** | `3` / `0` | **`60` / `40`** | `+40` `1.0/0.5 mm` GND stitching vias (`VS-002` resolved) |
| **Min Sensitive-to-Noisy Separation** | `< 5.0 mm` | **`7.406 mm`** | `/FB_N` vs `/SPK` (`>= 5.0 mm` target met) |
| **BOM vs Footprints Audit** | `C_c2` & `Cout` issues | **`68/68 PASS (0 WARN, 0 FAIL)`** | `C_c2` `D10.0mm_P5.00mm`, `Cout` edge & HS cleared |
| **EMC `GP-001` Errors (`r=1.5 mm` / default)** | `28` | **`0`** | Cleared at `--return-path-radius-mm 1.5` |
| **EMC Risk Score** | `70.0` | **`74.5`** | **`+4.5`** (`fab_release_gate.py` `emc_risk` PASS) |
| **PCB-to-Schematic Pin Parity** | `126/126` | **`126/126` (`0` errors)** | `100%` netlist preserved (`68` footprints, `34` nets) |
| **SPICE 19V / 15V (PCB-extracted)** | PASS | **PASS (`1.170 W / 0.465%`, `1.017 W / 1.790%`)** | `0` electrical regressions |

---

## 3. Independent Heatsink (`9 × 14 mm`) Clearance & Silkscreen Verification

Verified independently via KiCad 10 `pcbnew` Python API (`PCB_KiCad/amp_classab_otl.kicad_pcb`):

- **HS-to-HS Separation (`Q3_out` HS vs `Q4_out` HS):** **`44.520 mm`** (`Y = 65.24` to `Y = 109.76`, `>= 5.0 mm` PASS).
- **Vias & Solder Mask:** All `60` vias are tented (`0` `ViaPad` openings in `amp_classab_otl-F_Mask.gts`), and `F.Cu` rule-area keepouts `HS_KEEPOUT_Q3` (`[172.54..196.54, 51.24..65.24]`) and `HS_KEEPOUT_Q4` (`[170.21..194.21, 109.76..123.76]`) block vias/pour around both heatsink envelopes.

| Heatsink & Envelope | Nearest Other Body (`F.Fab`) | Nearest Courtyard (`F.Courtyard`) | Nearest Other Pad (`F.Mask` Exposed) | Nearest Non-Same-Net Via | Non-Same-Net `F.Cu` Tracks Under HS | Status |
|---|---|---|---|---|---|---|
| **`Q3_out` HS (`+VCC`)**<br>`X=[177.54, 191.54]`<br>`Y=[56.24, 65.24]` | `Cout`: **`5.087 mm`** (`5.337 mm` actual `Ø12.5 mm`)<br>`VR1`: **`5.809 mm`**<br>`D1`: **`6.260 mm`** | `Cout`: `4.837 mm` (`F.Fab + 0.25 mm` exp.)<br>`VR1`: **`5.158 mm`**<br>`TP6`: **`5.980 mm`** | `TP6.1` (`/MID`): **`6.209 mm`**<br>`D1.1/1.2`: **`6.460 mm`**<br>`TP5.1`: **`7.009 mm`**<br>`Cout.1`: **`7.698 mm`** | `/NX` `(170.50, 63.00)`: **`6.540 mm`**<br>`/BN` `(192.50, 72.50)`: **`6.823 mm`** | **`0.00 mm` inside HS** (nearest `/EN` & `/BN` exit south of `Y=66.66`, `>= 2.76 mm` away under `F.Mask`; `GND` pour at `Y>=65.24` is `F.Mask`-covered) | **PASS** |
| **`Q4_out` HS (`GND`)**<br>`X=[175.21, 189.21]`<br>`Y=[109.76, 118.76]` | `R_fb`: **`5.360 mm`**<br>`C_bias`: **`5.640 mm`**<br>`Cboot`: **`6.049 mm`**<br>`R_zob`: **`6.140 mm`**<br>`D2`: **`6.260 mm`** | `R_fb`: **`5.110 mm`**<br>`C_bias`: **`5.390 mm`**<br>`C_zob`: **`5.365 mm`**<br>`Cboot`: `2.944 mm` (oversized `13.5×11 mm` dual-pitch courtyard) | `R_fb` (`/SPK`): **`5.810 mm`**<br>`C_zob` (`/ZOB`): **`5.868 mm`**<br>`D2` (`/BP`): **`6.460 mm`**<br>`R_zob`: **`6.590 mm`**<br>`C_bias`: **`7.990 mm`** | `/ZOB` `(200.50, 111.66)`: **`10.790 mm`**<br>`/NY` `(174.00, 98.00)`: **`11.322 mm`** | **`0.00 mm` inside HS** (nearest `/BP` stub at `Y<=108.75`, `>= 0.76 mm` north of HS under `F.Mask`) | **PASS** |

- **Silkscreen Markings Verified:**
  - `C_c2` (`CP_Radial_D10.0mm_P5.00mm`, `220uF 25V NP`): **`NP`** text verified on `F.Silkscreen` at `(166.75, 82.00)` with no `+` polarization mark.
  - `Q1_pre`, `Q2_drv`, `Q2_buf` (`TO-92_Inline_Wide`): **`EBC`** pinout hints verified on `F.Silkscreen` at `(144.10, 85.00)`, `(152.00, 79.50)`, and `(163.10, 74.00)`.
  - Board header & heatsink warnings: `REV 3.2 PA1 19V 1W/8R`, `HS:+VCC`, and `HS:GND` verified on `F.Silkscreen`; `68/68` reference designators `IsVisible() == True`.

---

## 4. Documented Waivers

1. **`mpn_coverage` (Fab Release Gate — Waived):** `fab_release_gate.py` reports `57` components missing `MPN` properties inside `.kicad_sch` symbols. **Waived** because procurement and hand-soldering are tracked externally in [BOM_MUA_LINH_KIEN_VN.csv](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv) for manual prototype assembly (`57` THT parts; no PCBA/SMT assembly).
2. **`IO-001` (EMC Analyzer — Waived):** `analyze_emc.py` reports `2` errors (`J1`, `J2`) and `1` info (`J_IN_LAB`) for missing ferrite beads, common-mode chokes, or ESD diodes within `25 mm` of I/O connectors. **Waived** under Rev 3.2 layout-only scope (`J1`, `J2`, `J_IN_LAB`, and the schematic netlist are frozen; adding series/shunt EMC components would modify the schematic and BOM).
3. **`RP-001` (EMC Analyzer — Waived):** `analyze_emc.py` flags `9` warnings for signal layer transitions (`/MID`, `/BN`, `/NY`, `/BBOOT`, `/E1B`, `/IN_MIX`, `/NX`, `/E2B`, `/ZOB`) without a GND stitching via within a `1.0 mm` search radius (used when stackup thickness is absent). **Waived** because VN Fab DFM rules require `1.0 / 0.5 mm` vias with `0.30 mm` clearance (`>= 1.30 mm` minimum center-to-center pitch), making a `<= 1.0 mm` via-to-via spacing geometrically illegal (`drc` clearance violation). Nearby `40` GND stitching vias and continuous `0.8996` `B.Cu` ground plane maintain return-path continuity.
4. **Thermal Score `None` (`thermal.json`):** `analyze_thermal.py` skipped quantitative thermal scoring due to missing schematic MPNs/datasheet cache. **Mitigated** mechanically by `>= 5.0 mm` clearance around both separate `9 × 14 mm` aluminum heatsinks (`Q3_out` / `Q4_out`), `44.520 mm` HS-to-HS gap, and verified `34.7%` max resistor dissipation (`Re_buf` `346.8 mW / 1000 mW`).

---

## 5. Updated Rev 3.2 Fab Exports & Bring-Up / BOM Observations

### 5.1 Refreshed Rev 3.2 Fab Outputs
- **Gerbers + Drills + Job:** [PCB_KiCad/fab/gerbers/](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/gerbers/) (`F_Cu.gtl`, `B_Cu.gbl`, `F_Mask.gts`, `B_Mask.gbs`, `F_Silkscreen.gto`, `B_Silkscreen.gbo`, `Edge_Cuts.gm1`, `PTH.drl`, `NPTH.drl`, `*-drl_map.gbr`, `*-drl_map.pdf`, `amp_classab_otl-job.gbrjob` at `Revision: Rev 3.2`).
- **Gerber Archive:** [amp_classab_otl_gerbers.zip](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/amp_classab_otl_gerbers.zip) (`12` files: 7 Gerber layers, `PTH.drl`, `NPTH.drl`, 2 `gerberx2` drill maps, `.gbrjob`).
- **1:1 Print PDF:** [amp_classab_otl_1to1_print.pdf](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/amp_classab_otl_1to1_print.pdf) (`F.Cu,B.Cu,F.SilkS,Edge.Cuts`, scale `1:1`, border/title included).
- **Front CPL:** [amp_classab_otl_cpl.csv](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/amp_classab_otl_cpl.csv) (`57` THT front-side components).

### 5.2 Remaining BOM & Bring-Up Observations
1. **Sync `BOM_MUA_LINH_KIEN_VN.csv` before purchasing (CSV was frozen read-only):**
   - `C_c2` (line 23): CSV `Footprint` column still says `CP_Radial_D8.0mm_P3.50mm` / `Ø8mm chân 3.5mm`, whereas the Rev 3.2 PCB footprint is **`CP_Radial_D10.0mm_P5.00mm`** (`1.00 mm` drill, `NP`) — which now **matches** the CSV's `ECEA1EN221U` (`Ø10×16 mm, P=5.0 mm`) MPN. Buy `Ø10 mm P=5.0 mm` (or `Ø8 mm` with slight lead splay).
   - `C_rf` (`330pF`) & `C_m` (`68pF`) (lines 18–19): CSV `MPN tham khảo` lists SMD `CC0805-330P` / `CC0805-68P`, while the PCB & Vietnamese description require **THT 50V ceramic disc `P=5.00 mm`**.
   - `Ce2` (`470uF 25V`): procure `Ø8×16 mm` (`ERS1EM471F16OT`) as listed; avoid oversized `Ø10 mm` cans near `Ce1`/`Cboot`/`C_fb`.
   - `Q1_pre`, `Q2_drv`, `Q2_buf`: procure `E-B-C` TO-92 (`PN2222ABU` / `2N2222A`), NOT `C-B-E` (`P2N2222A`/`BC547`/`C1815`).
2. **Visual 3D Inspection Notes (`rev32_verify_top.png` / `rev32_verify_bottom.png`):**
   - Bare PCB silkscreen shows all `68/68` reference designators with `0` DRC/silkscreen errors; once populated, 3D component bodies cover `C_c2`'s internal `NP` label and partially/fully sit over `Cin` (under `C_rf`), `Rb1a`, `Rb1b`, `Re_buf`, and `TB1` designators. Double-check `C_c2` non-polarized part and `EBC` orientation before soldering.
3. **Bring-Up Safety:**
   - Preset `VR1` fully **CCW** (`~0–2 Ω`, minimum `Iq`) before first power-up; bring up via current-limited lab PSU on `JP_PWR` (`VCC_RAW`) before `19V` adapter on `J1`.
   - Keep `Q3_out` (`+VCC`) and `Q4_out` (`GND`) `9 × 14 mm` heatsinks isolated (`44.52 mm` gap) and seat `D1`/`D2` close to `Q3_out`/`Q4_out` for bias thermal tracking.
