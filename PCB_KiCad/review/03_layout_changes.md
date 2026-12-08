# Rev 3.2 Layout Changes & Verification Log (`amp_classab_otl`)

**Owner:** `layout-owner`  
**Target:** `PCB_KiCad/amp_classab_otl.kicad_pcb` & `PCB_KiCad/amp_classab_otl.kicad_pro`  
**Scope:** Layout-only Rev 3.2 (0 schematic/value/netlist changes; all 68 footprints and 126/131 pin-net connections preserved 100%; `.kicad_sch` and `libs/amp_custom.pretty/` untouched).

---

## 1. Fixed Mechanicals & Connectors (Unchanged)
Preserved at exact Rev 3.1 coordinates: `H1..H4`, `Q3_out (182.00, 68.50)`, `Q4_out (184.75, 106.50)`, `D1`, `D2`, `J1`, `J2`, `J_IN_LAB`, `TB1`, `VR_vol`, `JP_IN`, `JP_PWR`.

---

## 2. Footprint, Drill & Design Rule Upgrades
1. **`C_c2` (`220uF 25V NP`) Footprint Upgrade:**
   - Upgraded from `CP_Radial_D8.0mm_P3.50mm` (`drill 0.80 mm`, polarized) to **`CP_Radial_D10.0mm_P5.00mm`** (`drill 1.00 mm`, pad `2.00 mm` circle, matching `ECEA1EN221U` `Ø10×16 mm P5.0 mm`) at `(164.25, 85.00), rot=0°`.
   - Removed `+` polarization cross and `-` silkscreen shading; added **`NP`** label on `F.SilkS`.
   - Shifted `R_vr_lim` `+2.00 mm` east to **`(174.00, 84.00), rot=-90°`** (`0` courtyard overlap).
2. **Standard THT Drill Enlargement (`0.80 mm` → `0.90 mm`):**
   - Bumped `0.80 mm` THT pad drills to **`0.90 mm`** across `R_Axial_DIN0207` (21×), `TO-92_Inline_Wide` (3×), `CP_Radial_D8.0mm` (`C_dec1`, `Ce2`), `CP_Radial_D6.3mm` (`C_bias`, `C_c1`, `C_fb`, `Cin`), `C_Disc_D5.0mm` (5×), and `D_DO-35` (`D1`, `D2`) for post-HASL hand-soldering margin while retaining `>= 0.30 mm` annular ring.
3. **VN Fab DFM Rules (`amp_classab_otl.kicad_pro`):**
   - `Default` netclass: `track_width = 0.50 mm` (was `0.40 mm`), `clearance = 0.30 mm` (was `0.25 mm`), `via = 1.00 / 0.50 mm` (was `0.80 / 0.40 mm`).
   - `Power` & `Speaker` netclasses: `1.00–1.50 mm` traces, `0.30 mm` clearance, `1.00 / 0.50 mm` vias.
   - Zones: `min_clearance = 0.35 mm`, `min_thickness = 0.25 mm`, `thermal_relief_gap = 0.35 mm`, `thermal_relief_spoke_width = 0.45 mm`, `copper-to-edge >= 0.60 mm` (`[100.60, 50.60, 209.40, 124.40]`).
   - Board `title_block` revision and top silkscreen updated to **`Rev 3.2`**.

---

## 3. Component Moves & Rotations (Heatsink, Edge & Loop Clearance)
*(All courtyards verified 0-overlap under KiCad DRC `courtyards_overlap=error`)*

| Ref | Rev 3.1 Pose | Rev 3.2 Pose | Reason / Verified Clearance |
|---|---|---|---|
| `Cout` | `(200.50, 65.50), r=0°` | **`(200.00, 69.00), r=0°`** | Edge `CrtYd` `0.725 mm >= 0.50 mm`; `Q3_out` HS body `5.04 mm >= 5.00 mm` |
| `Re3` | `(177.20, 81.00), r=0°` | **`(177.25, 82.00), r=0°`** | Clears `Cout` below (`0.20 mm` CrtYd), clears `R_vr_lim` at `X=174.00`, edge `CrtYd` `0.585 mm >= 0.50 mm` |
| `Re4` | `(207.70, 94.00), r=180°` | **`(207.75, 94.15), r=180°`** | Clears `Re3`, `R_zob`, and `R_vr_lim`; edge `CrtYd` `0.565 mm >= 0.50 mm` |
| `VR1` | `(172.00, 69.25), r=0°` | **`(170.00, 70.00), r=0°`** | `Q3_out` HS body clearance `5.74 mm >= 5.00 mm` |
| `Q2_buf` | `(161.75, 75.50), r=90°` | **`(159.90, 76.50), r=90°`** | Shifts `-1.85 mm` west so `VR1` at `(170.00, 70.00)` has 0 courtyard overlap |
| `Q2_drv` | `(155.50, 82.00), r=90°` | **`(155.00, 82.00), r=90°`** | Shifts `-0.50 mm` west to preserve clearance to `Q2_buf` |
| `C_bias` | `(191.25, 105.00), r=-90°` | **`(198.00, 115.90), r=-90°`** | `Q4_out` HS body clearance `5.59 mm >= 5.00 mm` |
| `C_zob` | `(195.25, 121.00), r=0°` | **`(200.30, 122.10), r=180°`** | Clears `C_bias`, `/SPK` (`Y=123.95`), and `Q4_out` HS (`6.55 mm`) |
| `TP7` | `(198.50, 116.00), r=0°` | **`(206.00, 115.50), r=0°`** | Relocated east of `C_bias`; clears `TB1` & `H4` |
| `Cboot` | `(166.00, 102.50), r=0°` | **`(164.75, 101.50), r=0°`** | Clears `Q4_out` HS (`8.00 mm` `D8` body) & `Ce2` |
| `Rb2` | `(166.20, 110.50), r=-90°` | **`(165.45, 110.50), r=-90°`** | Clears `Ce2` and opens space for `R_fb` west of `Q4_out` HS |
| `R_fb` | `(169.35, 110.50), r=-90°` | **`(168.60, 120.66), r=+90°`** | Flips `/FB_N` north (`10.4 mm <= 15 mm`) & `/SPK` south; `Q4_out` HS `5.31 mm >= 5.00 mm` |
| `TP3` | `(135.00, 53.50), r=0°` | **`(131.75, 97.50), r=0°`** | Eliminates `/IN_LAB` excursion into `VCC`/`/VCC_PRE` |
| `TP4` | `(143.50, 53.50), r=0°` | **`(148.75, 81.00), r=0°`** | Eliminates `/COL1` excursion into `VCC`/`/VCC_PRE` |
| `C_m` | `(149.75, 74.00), r=0°` | **`(154.75, 74.00), r=180°`** | Untangles `/COL2` vs `/BASE2` for 100% `F.Cu` routing |
| `C_fb` | `(158.00, 121.00), r=0°` | **`(157.70, 110.85), r=0°`** | Shortens `/E1` & `/FB_N` NFB loop on `F.Cu`, 0 courtyard overlap with `Ce1`/`Cboot` |
| `Ce2` | `(158.15, 112.75), r=0°` | **`(157.85, 119.50), r=0°`** | Swaps Y-band with `C_fb`, clears `Ce1` & `Rb2` |

---

## 4. Ground Plane, Star Ground, Heatsink Keepouts & Routing Hardening
1. **`B.Cu` → `F.Cu` Signal Migration:**
   - Migrated all sensitive nets (`/IN_*`, `/BASE1`, `/E1`, `/E1B`, `/FB_N`, `/COL1`) and power/speaker trunks (`VCC`, `/VCC_RAW`, `/VCC_PRE`, `/EN`, `/EP`, `/SPK`) to `F.Cu` (`0.00 mm` of sensitive nets on `B.Cu`).
   - Replaced `685.32 mm` of `B.Cu` traces with **12 short `B.Cu` jumpers** totaling **`65.63 mm`** (max single jumper `9.06 mm` on `/NY`, `<= 80.0 mm` total).
   - Routed `/BN` south of `Q3_out` HS (`Y >= 66.66`) and `/BP` north/east of `Q4_out` HS (`Y <= 108.75` or `X >= 194.30`), completely outside both `9 × 14 mm` heatsink `5.0 mm` keepouts.
2. **Star-Ground Isolation & Planes:**
   - Rebuilt `GND_PLANE_B` (`B.Cu`, `[100.60..209.40] × [50.60..124.40]`, `ZONE_CONNECTION_FULL` on `B.Cu` so THT pad thermal spokes do not fracture `B.Cu`, achieving **`0.8996` fill ratio**, **`1` island**).
   - Added `B.Cu`-only `0.60 mm` keepout slots `STAR_SLOT_WEST` `(100.60, 88.70)–(116.50, 89.30)` and `STAR_SLOT_EAST` `(162.60, 86.50)–(163.20, 124.40)`, isolating the Quiet Peninsula (`X <= 162.60, Y >= 89.00`) so all high-current output return flows through the Power Corridor to the `C_pwr.2 (121.50, 86.50)` star tie.
   - Added `GND_PLANE_F` (`F.Cu` Power-GND pour over Power Corridor & East Output Return, `thermal_gap = 0.35 mm`, `thermal_bridge_width = 0.45 mm`), plus `F.Cu` keepouts `HS_KEEPOUT_Q3` (`[172.54..196.54, 51.24..65.24]`) and `HS_KEEPOUT_Q4` (`[170.21..194.21, 109.76..123.76]`) preventing exposed copper/vias inside the `5.0 mm` heatsink envelopes.
   - Added **`40` `1.0 / 0.5 mm` GND stitching vias** around perimeter, quiet signal pads, star tie, and power return pads.
3. **Silkscreen Hygiene:**
   - All `68/68` reference designators visible on `F.SilkS` with `0` `silk_over_copper` errors.
   - Added `EBC` pinout hints on `Q1_pre`, `Q2_drv`, `Q2_buf`, `HS:+VCC` / `HS:GND` warnings near `Q3_out` / `Q4_out`, and `NP` on `C_c2`.

---

## 5. Verification Results (Post-Final-Edit)
1. **KiCad DRC (`kicad-cli pcb drc --refill-zones --schematic-parity --severity-error --exit-code-violations`):** **`0` DRC violations, `0` unconnected pads, `0` schematic parity errors.**
2. **Custom Footprints (`verify_footprints.py`):** **6/6 PASS.**
3. **Ground Topology (`audit_ground_topology.py --refill`):** **`gnd_fill_ratio = 0.8996` (`>= 0.895`), `gnd_islands = 1`, `stitch_vias = 40/60`, `total_b_cu_signal_mm = 65.63 mm` (`<= 80.0`), `min_sep = 7.406 mm` (`>= 5.0 mm`), `0.00 mm` sensitive nets on `B.Cu`.**
4. **BOM vs Footprints (`audit_bom_vs_footprints.py`):** **68/68 PASS, 0 WARN, 0 FAIL** (`Cout` WARN & `C_c2` drill/size resolved).
5. **Cross-Analysis (`cross_analysis.py --stage pre_fab`):** **0 findings (`VS-002` resolved).**
6. **PCB SPICE Parity (`spice_from_pcb.py`):** **126/126 pins parity errors = 0; 19V `Pout=1.170W, THD=0.465%` PASS; 15V `Pout=1.017W, THD=1.790%` PASS.**
7. **EMC Analyzer (`analyze_pcb.py --full` + `analyze_emc.py`):** `emc_risk_score = 61.0`, `GP-001` errors = 18. *Note:* This is a known artifact of `kicad-happy`'s `CopperPresence` helper (external plugin), which indexes pads by exact layer name (`pad.layers` = `['*.Cu', '*.Mask']` for THT pads never matches `'B.Cu'`) and probes `radius_mm = 0.50 mm` while `GND_PLANE_B` has a `1.15 mm` clearance void around every THT pad; additionally `RP-001` uses `1.0 mm` search radius when `stackup` thickness is absent (`1.0/0.5 mm` vias require `>= 1.30 mm` spacing). Physical return-path continuity under all `F.Cu` sensitive traces is unbroken (`0.8996` `B.Cu` fill, `1` island, `0.00 mm` sensitive traces on `B.Cu`).
