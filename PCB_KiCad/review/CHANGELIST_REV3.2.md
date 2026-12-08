# Approved Rev 3.2 Changelist (Gate A Sign-Off)

**Sources merged:** `01_mech_bom_audit.md` (#4) + `02_grounding_si_audit.md` (#5)  
**Target:** `PCB_KiCad/amp_classab_otl.kicad_pcb` (Layout-only Rev 3.2; 0 schematic/value/netlist changes; 68 parts / 131 named pin-nets preserved).

---

## 1. Fixed Placements (DO NOT MOVE)
- `H1..H4` (`(104,54)`, `(206,54)`, `(104,121)`, `(206,121)`)
- `Q3_out` (`(182.00, 68.50)`), `Q4_out` (`(184.75, 106.50)`)
- `D1`, `D2`, `J1`, `J2`, `J_IN_LAB`, `TB1`, `VR_vol`, `JP_IN`, `JP_PWR`

## 2. Approved Component Moves, Rotations & Footprint/Drill Upgrades
1. **Board edge & `Q3_out` `9 × 14 mm` HS (`X=[177.54,191.54], Y=[56.24,65.24]`) clearance (`≥ 5.0 mm`):**
   - `Cout`: move to **`(200.00, 69.00), rot=0°`** (`CrtYd edge 0.72 mm`, `Q3_out HS 5.09 mm`)
   - `Re3`: nudge `-1.0 mm` left to **`(176.20, 82.00)`** (`CrtYd edge 1.64 mm`)
   - `Re4`: nudge `-1.0 mm` left to **`(206.70, 94.50)`** (`CrtYd edge 1.62 mm`)
   - `VR1`: move to **`(170.00, 70.00)`** (`5.74 mm` clear of `Q3_out` HS)
2. **`Q4_out` `9 × 14 mm` HS (`X=[175.21,189.21], Y=[109.76,118.76]`) clearance (`≥ 5.0 mm`):**
   - `C_bias`: move to **`(198.00, 116.25), rot=-90°`** (`5.36+ mm` clear of `Q4_out` HS)
   - `C_zob`: move to **`(195.30, 122.60)`** (check `C_bias` & `/SPK` clearance; adjust slightly if needed)
   - `TP7`: move to **`(206.00, 115.50)`** (check `TB1`/`Re4` clearance)
   - `Cboot`: move to **`(164.75, 101.50)`** (`6.00 mm` clear of `Q4_out` HS)
   - `Rb2`: move to **`(164.75, 110.50), rot=-90°`**
   - `R_fb`: move & flip to **`(168.00, 120.66), rot=+90°`** (`1=/SPK` south, `2=/FB_N` north; `/FB_N` = `9.06 mm`, `5.71+ mm` clear of `Q4_out` HS, `≥ 10.16 mm` from `/SPK`)
3. **Input / Preamp / NFB loop tightening:**
   - `TP3` (`TP_IN`): move to **`(132.00, 97.50)`** (eliminates `/IN_LAB` excursion into `VCC`/`/VCC_PRE`)
   - `TP4` (`TP_C1`): move to **`(148.50, 81.00)`** (eliminates `/COL1` excursion into `VCC`/`/VCC_PRE`)
   - `C_m`: move & rotate to **`(154.75, 74.00), rot=180°`**
   - `C_fb`: move to **`(156.50, 109.50), rot=0°`** (Optional: `-0.5 mm` safety checked against `Ce2`/`Re2_byp`)
   - `Ce2`: move to **`(157.00, 119.50), rot=0°`**
4. **`C_c2` Footprint Upgrade & Standard THT Drills:**
   - Upgrade `C_c2` (`220uF 25V NP`) footprint on `.kicad_pcb` to **`CP_Radial_D10.0mm_P5.00mm`** (drill `1.00 mm`, matching `ECEA1EN221U` `Ø10×16mm P5.0mm`) with non-polarized **`NP`** silkscreen (remove `+` polarization mark), and shift `R_vr_lim` `+2.0 mm` right to **`X=174.00`** (keeping `0` courtyard overlap).
   - Bump `0.80 mm` THT pad drills on standard footprints (`R_Axial_DIN0207`, `TO-92_Inline_Wide`, `CP_Radial_D8.0mm`, `C_Disc_D5.0mm`, `D_DO-35`) to **`0.90 mm`** (preserving `>= 0.30 mm` annular ring on `>= 1.50 mm` pads) for clean post-HASL hand soldering. Do NOT edit `PCB_KiCad/libs/amp_custom.pretty/`.

## 3. Ground Plane, Star Ground & Routing Hardening
1. **Netclass & VN DFM Rules:**
   - `Default`: trace `>= 0.50 mm`, clearance `>= 0.30 mm`, vias **`1.0 / 0.5 mm`**.
   - `Power` / `Speaker` (`VCC`, `/SPK`, `/MID`, power GND branches): `>= 1.00 mm` (up to `1.5–1.8 mm` on `C_pwr↔Q3_out↔Cout↔TB1` where spacing permits), 45° bends, no acute angles.
   - Zone clearance `0.35 mm`, copper-to-edge `>= 0.50 mm` (`[100.60, 50.60, 209.40, 124.40]`).
2. **Keep `/BN` & `/BP` clear of heatsinks:**
   - Route `F.Cu` `/BN` south of `Q3_out` heatsink (`Y >= 66.5` or `B.Cu` jumper south of HS) — NEVER inside `X=[172.54..196.54], Y=[51.24..65.24]`.
   - Route `F.Cu` `/BP` clear of `Q4_out` heatsink keepout (`X=[170.21..194.21], Y=[109.76..123.76]`).
3. **`B.Cu` → `F.Cu` Signal Migration:**
   - Move `B.Cu` traces to `F.Cu` (`0.00 mm` of sensitive nets `/IN_*`, `/BASE1`, `/E1*`, `/FB_N`, `/COL1` on `B.Cu`).
   - Keep `B.Cu` non-GND signal total **`≤ 80.0 mm`** (max `10.0 mm` per short jumper, using `1.0/0.5 mm` vias).
   - Maintain **`>= 5.0 mm`** spacing between sensitive (`/IN_*`, `/BASE1`, `/E1*`, `/FB_N`, `/COL1`) and noisy (`/SPK`, `/MID`, `/BBOOT`, `VCC`, `/ZOB`) tracks (`prefab_gate.sh` checks same-layer `min_sep_mm`). Keep `R_fb`/`C_m` traces `<= 15 mm` and away from `/SPK`.
4. **Star Ground & Planes:**
   - `B.Cu` `GND` zone: rebuild for **`fill_ratio >= 0.895`** (`1` single island, `>= 0.94` under input zone), with `0.60 mm` `B.Cu`-only keepout slots isolating the quiet input peninsula except through `C_pwr.2 (121.50, 86.50)` (`02_grounding_si_audit.md` §2.2).
   - `F.Cu` Power-GND pour (`GND_PLANE_F`): cover Power Corridor & East Output Return (`0.35 mm` clearance, remove orphans, keep clear of quiet peninsula & heatsink exposed-copper areas).
   - Add **`>= 20` (target ~40) `1.0/0.5 mm` GND stitching vias** per `02_grounding_si_audit.md` §4.4, adjusting `PERIM_S1` / `GND_C_ZOB` around moved `C_bias`/`C_zob`/`TP7` so there are 0 DRC clearance issues.

## 4. Silkscreen & Metadata
- Ensure `68/68` reference designators visible on `F.SilkS`, clean (no pad overlaps).
- Verify polarity marks on all 10 polarized electrolytics, `D_prot`/`D1`/`D2`, `LED_PWR`; label `C_c2` **`NP`**; add `E B C` pin hints on `Q1_pre`, `Q2_drv`, `Q2_buf`; add `+VCC` / `GND` heatsink warnings near `Q3_out` / `Q4_out`.
- Update board `title_block` revision to **`Rev 3.2`**.
