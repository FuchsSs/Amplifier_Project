# Mechanical, BOM & Pinout Audit — Class-AB OTL 1W/8Ω Amplifier (Rev 3.1 → Rev 3.2)

- **Scope:** Read-only audit of [amp_classab_otl.kicad_pcb](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/amp_classab_otl.kicad_pcb), [BOM_MUA_LINH_KIEN_VN.csv](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv), [pcb_full.json](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/analysis/pcb_full.json), [schematic.json](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/analysis/schematic.json), and [libs/amp_custom.pretty/](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/libs/amp_custom.pretty).
- **Board Spec:** `110.00 × 75.00 mm` (`X = [100.00, 210.00]`, `Y = [50.00, 125.00]`, `R = 2.0 mm` corners), 2 layers, FR-4 `1.6 mm`, `1 oz`, HASL.
- **VN Fab DFM Targets:** Signal `>= 0.50 mm`, Power `>= 1.00 mm`, Vias `1.0/0.5 mm`, Clearance `>= 0.30 mm`, Copper/Body-to-Edge `>= 0.50 mm`, Drill `>= lead_diagonal + 0.20 mm` (post-HASL), Heatsink (`9 × 14 mm`) clearance `>= 5.0 mm`.
- **Inventory & Net Check:** `68/68` PCB footprints match `68/68` schematic components and `68/68` BOM designators; `131/131` named pin-net connections match (`J2` pins 3 & 4 intentionally NC).

## Summary Counts

| Status | Count | Scope |
| --- | :---: | --- |
| **PASS** | **16** | Fixed connectors (`J1`, `J2`, `JP_PWR`, `J_IN_LAB`, `JP_IN`, `TB1`, `VR_vol`), `H1..H4`, `TP1..TP7`, `C_pwr`, `Re_buf`, `D_prot`, `D1/D2`, `Q3_out/Q4_out` pinouts & `44.52 mm` HS-to-HS gap, all 10 polarized cap polarities, 131/131 pin-net matches |
| **WARN** | **9** | Post-HASL drill margin on `0.80 mm` holes (`DIN0207`, `TO-92`, `D8mm`, `C_Disc`, `DO-35`) and `J1`/`VR_vol`/`TB1` tight blade drills; `Re3/Re4` & `C_fb` edge margin (`0.58–0.64 mm`); `Ce2` D8mm vs D10mm risk; `Cboot/Ce1` `P3.5/P6.0` dual pitch; `J2`/`VR_vol` intentional overhangs; `2N2222A` vs `P2N2222A` pinout risk; BOM/PCB value string diffs |
| **FAIL** | **5** | (1) `Cout` right-edge (`0.22 mm` CrtYd) & `Q3_out` HS (`4.91 mm`); (2) `Q3_out` HS vs `F.Cu` `/BN` trace (`-0.25 mm`) & `VR1` (`3.61 mm`); (3) `Q4_out` HS vs `C_bias` (`0.31 mm`), `Cboot` (`2.28 mm`), `R_fb` (`4.56 mm`), `F.Cu` `/BP` (`2.01 mm`); (4) `C_c2` BOM MPN `ECEA1EN221U` (`Ø10×16 P5.0`) vs `D8.0mm P3.50mm` polarized FP; (5) `C_rf`/`C_m` BOM MPNs (`CC0805-*` SMD) vs THT `C_Disc P5.00mm` |

---

## 1. Master Audit Findings (`Ref | Check | Status | Action`)

| Ref | Check | Status | Action |
| --- | --- | --- | --- |
| `Cout` | Edge clearance & `Q3_out` HS clearance (`D13.0mm P5.00mm`, `pos=(200.50,65.50)`) | **FAIL** | `F.CrtYd` is `0.22 mm` (`F.SilkS` `0.32 mm`, `F.Fab` `0.45 mm`) from right edge `X=210.00`, and body is `4.91 mm` (`4.69 mm` CrtYd) from `Q3_out` HS. **Minimal Rev 3.2 move:** shift to `(200.22, 68.00)` (`dx=-0.28, dy=+2.50`) → CrtYd edge `0.50 mm`, body edge `0.78 mm`, `Q3_out` HS `5.02 mm`, `Re3` CrtYd `0.20 mm`. **Optimal:** nudge `Re3`/`Re4` `-1.0 mm` left and move `Cout` to `(200.00, 69.00)`. |
| `Q3_out` HS & `/BN`, `VR1` | `9×14 mm` HS envelope (`X=[177.54,191.54], Y=[56.24,65.24]`, `+VCC`) vs copper/bodies | **FAIL** | `F.Cu` `/BN` track `(166.50,64.66)->(178.16,64.66)->(182.00,68.50)` passes directly under `Q3_out` HS (`d=-0.25 mm`); `VR1` (`(172.00,69.25)`) body is `3.61 mm` (`2.99 mm` CrtYd) from HS. Reroute `/BN` on `B.Cu` or south of `Y=66.50` / left of `X=172.54`; move `VR1` to `(170.00, 70.00)` (`5.74 mm` from HS). |
| `Q4_out` HS & `C_bias`, `Cboot`, `R_fb`, `/BP` | `9×14 mm` HS envelope (`X=[175.21,189.21], Y=[109.76,118.76]`, `GND`) vs copper/bodies | **FAIL** | `C_bias` body is `0.31 mm` (Pad 2 `/BP` `1.92 mm`, Pad 1 `/BN` `4.15 mm`) from HS; `Cboot` is `2.28 mm` from HS; `R_fb` body is `4.56 mm` (`pads 5.06 mm`) from HS; `F.Cu` `/BP` traces (`d=2.01..4.38 mm`) & `/BN` (`4.93 mm`). Move `C_bias` to `(198.00, 116.25)` + `C_zob` to `(195.30, 122.60)` + `TP7` to `(206.00, 115.50)`; move `Cboot` to `(164.75, 101.50)`; shift `R_fb` `-0.50 mm` to `(168.85, 110.50)` (`Rb2` to `165.70`, `Ce2` to `157.65`). |
| `C_c2` | BOM MPN vs Footprint & Polarity (`220uF 25V NP`) | **FAIL** | BOM specifies `ECEA1EN221U` (`Ø10.0×16.0 mm, P=5.0 mm`), while PCB uses `CP_Radial_D8.0mm_P3.50mm` (`drill 0.80 mm`, polarized `+`/`-` silkscreen) with `0.20 mm` CrtYd gap to `R_vr_lim`. Upgrade footprint to `CP_Radial_D10_DualPitch_P3.5_P5.0` (or `D10.0mm_P5.00mm`, drill `1.00–1.10 mm`) with NP marking and shift `R_vr_lim` `+2.0 mm` (`X=174.00`); or source a verified `Ø8×12 mm P3.5 mm` 25V NP part. |
| `C_rf`, `C_m` | BOM MPN vs Footprint (`C_Disc_D5.0mm_W2.5mm_P5.00mm`) | **FAIL** | BOM MPNs `CC0805-330P` / `CC0805-68P` are **0805 SMD MLCCs**, mismatching THT `5.00 mm` pitch disc footprint. Update BOM MPNs to THT 50V ceramic P5.0mm (e.g., Murata `RDE5C1H331J0K1H03B` / `RDE5C1H680J0K1H03B` or local 50V ceramic disc 330pF/68pF). |
| `R11..Re2_unb` (21×), `C_Disc` (5×), `D1/D2`, `C_bias..Cin` (4×), `Ce2/C_dec1`, `Q1_pre/Q2_drv/Q2_buf` | `0.80 mm` drill margin after HASL (`~0.72–0.75 mm` finished) | **WARN** | Leads: 1/4W `MFR-25` `Ø0.55 mm` (`0.17–0.20 mm` clr), `D8mm` cap `Ø0.60 mm` (`0.12–0.15 mm` clr), `TO-92` `0.45×0.48 mm` (`diag 0.66 mm`, up to `0.72 mm` max → `0.03–0.09 mm` clr!), `D1/D2` `Ø0.52 mm` (`~0.20 mm` clr), `D6.3mm` `Ø0.50 mm` (`~0.22 mm` clr). Recommend enlarging `0.80 mm` drills to **`0.90 mm`** in Rev 3.2 (preserves `0.30–0.35 mm` annular ring on `1.50–1.60 mm` pads) or requiring `0.80 mm` finished hole spec. |
| `J1` (`DC5525`) | Drill `3.30 mm`, pitch, footprint name (`BarrelJack_DC005_5.5x2.1mm`) | **WARN** | Flat terminals `~2.5–3.0 × 0.3 mm` (`diag 2.52–3.02 mm`): `3.30 mm` round drill gives `~0.20–0.70 mm` post-HASL (tight if vendor lug is full `3.0 mm` wide; verify lug width or bump drill to `3.40–3.50 mm`). Footprint pinout matches `DC005-2.5` (`5.5×2.5 mm`) despite `5.5x2.1mm` name. |
| `VR_vol` (`WH148`) | Drill `1.20 mm`, `5.00 mm` pitch, South edge overhang | **WARN** | Flat lugs `~0.9–1.0 × 0.35 mm` (`diag 0.97–1.06 mm`): `1.20 mm` drill gives `~0.09–0.18 mm` post-HASL (`1.30 mm` safer). Shaft overhangs South edge `Y=125.00` by `11.35 mm` intentionally (`pad-to-edge = 6.00 mm`, body front edge `3.70 mm` inside board). |
| `TB1` (`KF301-2P`) | Drill `1.30 mm`, `5.08 mm` vs `5.0 mm` pitch, edge margin | **WARN** | BOM MPN `KF301-5.0-2P` (`5.0 mm` pitch, `Δ=0.08 mm` over 2 pins = fits; `KF301-5.08-2P` is exact). Pin `~0.9×0.9`–`1.0×1.0 mm` (`diag 1.27–1.41 mm` vs `1.30 mm` drill; KEFA spec recommends `1.2–1.3 mm`). `F.CrtYd` `0.62 mm` / `F.SilkS` `0.36 mm` / pad `4.45 mm` to right edge. |
| `Re3`, `Re4` | `R_Cement_5W_Horizontal_P30.48mm` right-edge margin & body size | **WARN** | Ceramic body (`22.0×9.5 mm` actual `SQP5W`, `25.0×10.0 mm` `F.Fab`) is `4.94–6.56 mm` from `X=210.00`; pads are `1.00–1.02 mm` (`>= 0.50 mm`); only `F.CrtYd` is `0.62–0.64 mm` from edge. Acceptable, or shift `-1.0 mm` left (`Re3 -> 176.20, 82.00`, `Re4 -> 206.70, 94.50`) to give `1.62 mm` CrtYd edge margin and aid `Cout`. |
| `Ce2` (`470uF 25V`) | Body `Ø8.0×16 mm` vs `Cboot` (`0.05 mm` CrtYd) & `Ce1` (`0.40 mm` CrtYd) | **WARN** | `CP_Radial_D8.0mm_P3.50mm` matches `ERS1EM471F16OT` (`8×16 mm`), but generic VN `470uF 25V` caps are often `Ø10 mm` and would collide with `Cboot`/`Ce1`. Enforce `Ø8×16 mm` in purchasing; moving `Cboot` clears the `0.05 mm` CrtYd pinch. |
| `Cboot`, `Ce1` | Dual-pitch `P3.5 / P6.0` pad spacing vs `P5.0 mm` | **WARN** | Pin 2 pads are at `3.5 mm` (fits `Ø8 mm` `ERS1HM101F12OT`) and `6.0 mm` (`1.0 mm` wider than `5.0 mm` standard for `Ø10 mm` caps — requires `0.5 mm/lead` splay). Drills `1.10/1.00 mm`, annular `0.40 mm` PASS. |
| `J2` (`PJ-307`) | Left-edge overhang & `1.75 mm` PTH / `1.30 mm` NPTH | **WARN** | Barrel overhangs `X=100.00` by `2.50 mm` intentionally (`CrtYd` `3.03 mm`); body edge is `0.50 mm` inside board; nearest NPTH peg wall is `0.85 mm >= 0.50 mm`. Ensure fab keeps routing tabs clear of left edge at `Y=[96,110]`. Min annular ring on ovals is `0.20 mm` (`>= 0.15 mm`). |
| `C_fb` | Bottom-edge margin (`(158.00, 121.00)`, `D6.3mm`) | **WARN** | `F.CrtYd` is `0.58 mm` (`F.Fab` `0.80 mm`, `Pad 1` `3.20 mm`) from bottom edge `Y=125.00`. Passes `>= 0.50 mm`, but nudging `-0.50 mm` (`Y=120.50`) increases V-cut margin to `1.08 mm`. |
| `Q1_pre`, `Q2_drv`, `Q2_buf` | `2N2222A` TO-92 `E-B-C` vs `P2N2222A` (`C-B-E`) hazard | **PASS** | PCB silkscreen flat face (`+X`) & pads `1=E, 2=B, 3=C` match `PN2222ABU` (`E-B-C`) 100%. Add `E B C` silkscreen note and warn builders never to drop in `P2N2222A`/`BC547`/`C1815` without lead swap. |
| `Q3_out`, `Q4_out` | `TIP41C` / `TIP42C` pinout, pitch, drill `1.10 mm`, HS separation | **PASS** | `1=B, 2=C(tab), 3=E`, `P=2.54 mm`, drill `1.10 mm` vs `0.87×0.56 mm` max (`diag 1.03 mm`, typ `0.93 mm`), tab-to-tab rear gap `44.52 mm`, rear space `15.24 mm` (`6.24 mm` behind `9 mm` HS to edge). |
| `D_prot`, `D1`, `D2` | Diode polarity, drill, `4.00 mm` c-to-c thermal placement | **PASS** | `D_prot` (`1N5819`, `1.10 mm` drill vs `0.86 mm` lead) `K` band & `'K'` text match `VCC`; `D1` `K=/NX`, `D2` `K=/BP` match bias string; `D1`/`D2` `4.00 mm` from `Q3/Q4` pins (`6.21 mm` from HS). |
| `LED_PWR` | `LED_D3.0mm` polarity & drill `0.90 mm` | **PASS** | Pad 1 (`GND`, flat side on silkscreen) = Cathode, Pad 2 (`/LED_A`) = Anode; `2.54 mm` pitch, `0.90 mm` drill vs `0.5×0.5 mm` (`diag 0.71 mm`) PASS. |
| `Cin`, `C_c1`, `C_fb`, `Ce1`, `Ce2`, `C_dec1`, `Cboot`, `C_bias`, `Cout`, `C_pwr` | Polarity vs DC operating point & silkscreen `+`/`-` | **PASS** | All 10 polarized electrolytics match DC OP polarity (`Pad 1 (+)` > `Pad 2 (-)` in every case) and KiCad `+` / shaded `-` silkscreen. |
| `C_pwr` | `2200uF 50V` `CP_Radial_D16.0mm_P7.50mm` fit & drill | **PASS** | `ERE1HM222L30OT` (`Ø16×30 mm, P7.5 mm`, `Ø0.80 mm` lead) vs `1.20 mm` drill (`+0.40 mm` clr), `>= 2.15 mm` body clearance to `R11`/`JP_PWR`. |
| `Re_buf` | `300Ω 1W` `R_Axial_DIN0411_L9.9mm_D3.6mm_P12.70mm` | **PASS** | `1.20 mm` drill vs `Ø0.80 mm` 1W lead (`+0.40 mm`), `12.70 mm` pitch, body `9.9×3.6 mm` fits cleanly. |
| `VR1` | `3296W/Y` universal footprint (`0.90 mm` drill, `CCW` silk) | **PASS** | Fits both `3296W` inline & `3296Y` staggered (`Pin 2` dual pads); `0.90 mm` drill vs `0.51 mm` pin (`+0.39 mm`); `CCW` arrow on Pin 1 (`/NX`). *(See `Q3_out` HS row for `VR1` placement shift.)* |
| `JP_PWR`, `J_IN_LAB`, `JP_IN` | `2.54 mm` PinHeaders (`1.00 mm` drill) & silk labels | **PASS** | `1.00 mm` drill vs `0.64 mm` square pin (`diag 0.905 mm` — note post-HASL `~0.93 mm` fits `0.64 mm` pins cleanly, `1.05 mm` optional), `2.54 mm` pitch, `+V`/`GND`/`IN`/`1-2:MUS 2-3:LAB` silk verified. |
| `H1..H4` | `MountingHole_3.2mm_M3` corner holes | **PASS** | `3.20 mm` NPTH at `(104,54)`, `(206,54)`, `(104,121)`, `(206,121)`; hole wall `2.40 mm` to edge (`>= 0.50 mm`), `CrtYd` `0.52–0.53 mm` to edge. |
| `TP1..TP7` | `TestPoint_THTPad_D2.0mm_Drill1.0mm` | **PASS** | `2.00 mm` pad, `1.00 mm` drill, `0.50 mm` annular ring, `2.50 mm` pad-to-edge on `TP1..TP6`. *(Shift `TP7` to `(206.00,115.50)` only to make room for `C_bias`.)* |
| All 68 Refs | PCB ↔ Schematic ↔ BOM consistency | **WARN** | All 68 refs & 131 named pin-nets match. Minor text-only value string diffs (`JP_PWR`, `J_IN_LAB`, `R_LED`, `TP1..TP7`); real BOM fixes needed for `C_c2`, `C_rf`, `C_m` above. |

---

## 2. Footprint Audit Summary (All 68 Parts / 23 Unique Footprints)

- **Hasl Drill Rule:** Standard HASL reduces finished plated hole diameter by `~0.05–0.08 mm`. To guarantee `finished_drill >= lead_diagonal + 0.20 mm`:
  - `0.80 mm` drills (`R_Axial_DIN0207`, `TO-92_Inline_Wide`, `CP_Radial_D8.0mm`, `C_Disc_D5.0mm`, `D_DO-35`) yield `~0.72–0.75 mm` post-HASL → **WARN** for `0.55–0.60 mm` leads and `TO-92` (`diag 0.66–0.72 mm`). Enlarging to `0.90 mm` in Rev 3.2 eliminates tight-fit risk while keeping `>= 0.30 mm` annular ring.
  - `0.90 mm` (`LED_D3.0mm`, `VR1`), `1.00 mm` (`PinHeader`, `TP1..TP7`), `1.10 mm` (`TO-220`, `D_prot`, `Cboot/Ce1 Pin1`), `1.20 mm` (`Cout`, `C_pwr`, `Re_buf`, `Re3/Re4`), `1.75 mm` (`J2`) all pass comfortably (`VR_vol` `1.20 mm` and `J1` `3.30 mm` are tight on max-width flat lugs → **WARN**).

---

## 3. Heatsink Clearance Analysis (`Q3_out` & `Q4_out`, `9 × 14 mm`)

Each TO-220 (`10.0 mm` wide, `1.27 mm` metal tab at rear) uses a back-mounted conductive aluminum heatsink **`9.0 mm` rear depth × `14.0 mm` width** centered on Pin 2 (`tab`).

- **`Q3_out` (`TIP41C`, tab = `+VCC`, `pos=(182.00, 68.50)`, `rot=0°`, rear silk `Y=65.24` / Fab `65.35`):**
  - Heatsink envelope: **`X = [177.54, 191.54]`, `Y = [56.24, 65.24]`** (margin to top board edge `Y=50.00` = `6.24 mm`, rear space behind tab = `15.24 mm`).
  - **Collisions / `< 5.0 mm` Violations:**
    - **`F.Cu` `/BN` trace:** `(166.50,64.66)->(178.16,64.66)->(182.00,68.50)` passes **directly under** the heatsink (`d = -0.25 mm`) → **FAIL**. (`F.Cu` `VCC` trace `(184.54,51.45)->(184.54,68.50)` is same net as tab, though keeping `F.Cu` clear under heatsink contact area is still good practice.)
    - **`VR1`:** body at `3.61 mm` (`2.99 mm` CrtYd) from HS → **FAIL** (move to `(170.00, 70.00)` → `5.74 mm`).
    - **`Cout`:** body at `4.91 mm` (`4.69 mm` CrtYd) from HS → **FAIL** (move to `(200.22, 68.00)` or `(200.00, 69.00)` → `5.02–5.09 mm`).
    - **Note on `F.Cu` `/NX` & `B.Cu` `/EN`:** `F.Cu` `/NX` (`3.76 mm`) and `B.Cu` `/EN` (`2.76 mm`) are solder-masked tracks (not exposed copper; `B.Cu` is on opposite side of 1.6 mm FR-4). `D1` body/pads are `6.21 mm` / `6.46 mm` (**PASS**). `Re3` body/pads are `10.71 mm` / `14.46 mm` (**PASS**).
- **`Q4_out` (`TIP42C`, tab = `GND`, `pos=(184.75, 106.50)`, `rot=180°`, rear silk `Y=109.76` / Fab `109.65`):**
  - Heatsink envelope: **`X = [175.21, 189.21]`, `Y = [109.76, 118.76]`** (margin to bottom board edge `Y=125.00` = `6.24 mm`, rear space behind tab = `15.24 mm`; HS-to-HS separation from `Q3_out` HS = **`44.52 mm`** **PASS**).
  - **Collisions / `< 5.0 mm` Violations:**
    - **`C_bias`:** body at **`0.31 mm`** (`0.09 mm` CrtYd), Pad 2 (`/BP`) at **`1.92 mm`**, Pad 1 (`/BN`) at **`4.15 mm`** → **FAIL** (relocate to `(198.00, 116.25), rot=-90` → `5.59 mm` Fab / `5.36 mm` CrtYd).
    - **`Cboot`:** body at **`2.28 mm`** (`1.42 mm` CrtYd) → **FAIL** (move to `(164.75, 101.50)` → `6.00 mm`).
    - **`R_fb`:** body at **`4.56 mm`** (`4.34 mm` CrtYd; pads `5.06 mm`) → **FAIL** (shift `-0.50 mm` to `(168.85, 110.50)` → `5.06 mm`).
    - **`F.Cu` `/BP` (`d=2.01..4.38 mm`) & `/BN` (`d=4.93 mm`) traces:** `/BP` trace routed to old `C_bias` position clears once `C_bias` moves; keep `Q4_out.1–D2.1` `/BP` stub north of `Y=106.5` (`>= 3.26 mm` from HS) or on `B.Cu`. `B.Cu` `/SPK` (`-0.50 mm`) and `/BP` (`0.51 mm`) are on the bottom layer (`1.6 mm` FR-4 isolation from top heatsink), **OK** under solder mask.
    - **`D2`, `Re4`, `R_zob`, `C_zob`, `TB1`, `TP7`:** `D2` `6.21 mm`, `Re4` `10.71 mm`, `R_zob` `5.86 mm`, `C_zob` `6.06 mm` (`5.02 mm` CrtYd), `TB1` `9.79 mm`, `TP7` `8.29 mm` (**PASS**).

---

## 4. Board-Edge Clearance & Exact Move Recommendations

| Ref | Current Edge Distance (to `X=[100,210], Y=[50,125]`) | Assessment | Recommended Rev 3.2 Coordinate |
| --- | --- | --- | --- |
| `Cout` | Right edge (`X=210`): CrtYd `0.22 mm` (~`0.25 mm`), Silk `0.32 mm`, Fab `0.45 mm` | **FAIL** (`< 0.50 mm` V-cut/edge & `4.91 mm` to `Q3_out` HS) | **Minimal (Cout only):** `pos=(200.22, 68.00), rot=0°` (`ΔX=-0.28, ΔY=+2.50`) → CrtYd edge `0.50 mm`, Fab edge `0.78 mm` (`1.03 mm` for actual `Ø12.5 mm`), `Q3_out` HS `5.02 mm`, `Re3` CrtYd `0.20 mm`.<br>**Optimal (with Re3/Re4 nudge):** `pos=(200.00, 69.00), rot=0°` (`ΔX=-0.50, ΔY=+3.50`) → CrtYd edge `0.72 mm`, Fab `1.00 mm`, `Q3_out` HS `5.09 mm`. |
| `Re3`, `Re4` | Right edge (`X=210`): CrtYd `0.64 / 0.62 mm`, Pads `1.02 / 1.00 mm`, Ceramic body `4.94 / 6.56 mm` | **WARN** (passes `>= 0.50 mm`, tight CrtYd for V-cut) | **Optional nudge `-1.0 mm` left:** `Re3` → `(176.20, 82.00)` (`ΔX=-1.0, ΔY=+1.0`), `Re4` → `(206.70, 94.50)` (`ΔX=-1.0, ΔY=+0.5`) → CrtYd edge `1.62–1.64 mm`, Pads `2.00–2.02 mm`. |
| `C_fb` | Bottom edge (`Y=125`): CrtYd `0.58 mm`, Fab `0.80 mm` | **WARN** (marginal for V-cut) | Optional nudge `-0.50 mm` up: `(158.00, 120.50)` → CrtYd `1.08 mm`. |
| `J2` | Left edge (`X=100`): Fab barrel overhang `-2.50 mm`, CrtYd `-3.03 mm`, body edge `+0.50 mm`, NPTH hole wall `0.85 mm` | **PASS (Intentional)** | Fixed. Keep panel routing tabs away from `X=100, Y=[96,110]`. |
| `VR_vol` | South edge (`Y=125`): Fab shaft overhang `-11.35 mm`, CrtYd `-11.57 mm`, body front `+3.70 mm`, pads `+6.00 mm` | **PASS (Intentional)** | Fixed. Keep panel routing tabs away from `Y=125, X=[117,136]`. |

---

## 5. Complete Pinout & Polarity Verification Table

| Ref | Part / Package | PCB Pad → Net (from `.kicad_pcb`) | Silkscreen / Footprint Convention | DC OP / Functional Check | Status |
| --- | --- | --- | --- | --- | --- |
| `Q1_pre` | `2N2222A` (`TO-92_Inline_Wide`) | `1:/E1`, `2:/BASE1`, `3:/COL1` | Flat face `+X` (`143.35`); facing flat face leads down: `1=E, 2=B, 3=C` | Matches `PN2222ABU` (`E-B-C`). **Do not substitute `P2N2222A`/`BC547` (`C-B-E`)** | **PASS** |
| `Q2_drv` | `2N2222A` (`TO-92_Inline_Wide`) | `1:/E2`, `2:/BASE2`, `3:/COL2` | Flat face `+X` (`157.35`); facing flat face leads down: `1=E, 2=B, 3=C` | Matches `PN2222ABU` (`E-B-C`) | **PASS** |
| `Q2_buf` | `2N2222A` (`TO-92_Inline_Wide`) | `1:/E_BUF`, `2:/COL2`, `3:VCC` | Flat face `+X` (`163.60`); facing flat face leads down: `1=E, 2=B, 3=C` | Matches `PN2222ABU` (`E-B-C`), EF buffer (`C=VCC`) | **PASS** |
| `Q3_out` | `TIP41C` (`TO-220-3_Vertical`) | `1:/BN`, `2:VCC`, `3:/EN` | Tab North (`Y=65.35`); front view leads down: `1=B, 2=C/tab, 3=E` | Standard JEDEC TO-220 NPN (`B-C-E`), tab = `+VCC` | **PASS** |
| `Q4_out` | `TIP42C` (`TO-220-3_Vertical`) | `1:/BP`, `2:GND`, `3:/EP` | Tab South (`Y=109.65`, `rot=180°`); front view leads down: `1=B, 2=C/tab, 3=E` | Standard JEDEC TO-220 PNP (`B-C-E`), tab = `GND` | **PASS** |
| `D_prot` | `1N5819` (`DO-41`) | `1:VCC`, `2:/VCC_RAW` | Cathode band + `'K'` on Pad 1 (`VCC`) | Series reverse-polarity diode (`VCC_RAW -> VCC`) | **PASS** |
| `D1` | `1N4148` (`DO-35`) | `1:/NX`, `2:/BN` | Cathode band + `'K'` on Pad 1 (`/NX`) | Forward-biased `/BN (~10.3V) -> /NX (~9.66V)` | **PASS** |
| `D2` | `1N4148` (`DO-35`) | `1:/BP`, `2:/NY` | Cathode band + `'K'` on Pad 1 (`/BP`) | Forward-biased `/NY (~9.6V) -> /BP (~8.9V)` | **PASS** |
| `LED_PWR` | `RED 3mm` (`LED_D3.0mm`) | `1:GND`, `2:/LED_A` | Flat bevel + square Pad 1 on `GND` (Cathode) | Short lead (`K`) → `GND`, long lead (`A`) → `/LED_A` | **PASS** |
| `Cin` | `10uF 50V` (`D6.3 P2.5`) | `1(+):/BASE1`, `2(-):/IN_RF` | `+` on Pad 1, shaded `-` on Pad 2 | `+2.97 V` > `0.00 V` (`Δ=+2.97 V`) | **PASS** |
| `C_c1` | `10uF 50V` (`D6.3 P2.5`) | `1(+):/COL1`, `2(-):/BASE2` | `+` on Pad 1, shaded `-` on Pad 2 | `+9.00 V` > `+3.19 V` (`Δ=+5.81 V`) | **PASS** |
| `C_fb` | `100uF 25V` (`D6.3 P2.5`) | `1(+):/E1`, `2(-):/FB_N` | `+` on Pad 1, shaded `-` on Pad 2 | `+2.32 V` > `0.00 V` (`Δ=+2.32 V`) | **PASS** |
| `Ce1` | `470uF 25V` (`D10 Dual`) | `1(+):/E1B`, `2(-):GND` | `+` at `144.10`, `-` at `154.30` | `+2.30 V` > `0.00 V` | **PASS** |
| `Ce2` | `470uF 25V` (`D8.0 P3.5`) | `1(+):/E2B`, `2(-):GND` | `+` on Pad 1, shaded `-` on Pad 2 | `+2.49 V` > `0.00 V` | **PASS** |
| `C_dec1` | `470uF 25V` (`D8.0 P3.5`) | `1(+):/VCC_PRE`, `2(-):GND` | `+` on Pad 1, shaded `-` on Pad 2 | `+17.63 V` > `0.00 V` | **PASS** |
| `Cboot` | `100uF 50V` (`D10 Dual`) | `1(+):/BBOOT`, `2(-):/MID` | `+` at `163.60`, `-` at `173.80` | `BBOOT (~14.3V)` > `MID (+9.68V)` | **PASS** |
| `C_bias` | `47uF 50V` (`D6.3 P2.5`) | `1(+):/BN`, `2(-):/BP` | `+` on Pad 1, shaded `-` on Pad 2 | `/BN (~10.3V)` > `/BP (~8.9V)` (`Δ≈+1.3–1.4 V`) | **PASS** |
| `Cout` | `1000uF 50V` (`D13.0 P5.0`) | `1(+):/MID`, `2(-):/SPK` | `+` on Pad 1, shaded `-` on Pad 2 | `+9.68 V` > `0.00 V` | **PASS** |
| `C_pwr` | `2200uF 50V` (`D16.0 P7.5`) | `1(+):VCC`, `2(-):GND` | `+` on Pad 1, shaded `-` on Pad 2 | `+18.65..19.00 V` > `0.00 V` | **PASS** |
| `C_c2` | `220uF 25V NP` (`D8.0 P3.5`) | `1:/E_BUF`, `2:/NX` | **Polarized `+`/`-` silkscreen** on NP part | `E_BUF (~9.67V) ≈ NX (~9.66V)`, non-polarized OK either way; fix FP size/NP silk | **FAIL** |
| `J1` | `DC5525` | `1:/VCC_RAW`, `2:GND`, `3:GND` | `+` on Pin 1, `-` on Pin 2/3 | Center pin `+`, barrel sleeve/shunt `GND` | **PASS** |
| `J2` | `PJ-307` (`3F07`) | `1:GND`, `2:/IN_R`, `3:NC`, `4:NC`, `5:/IN_L` | Outer Ring/Tip pads 2 & 5; Pin 1 GND | Matches stereo TRS `PJ-307C` | **PASS** |
| `VR_vol` | `WH148 B10K` | `1:GND`, `2:/IN_VOL`, `3:/IN_MIX` | Looking at shaft front: `1=Left(CCW)`, `2=Wiper`, `3=Right(CW)` | Turning CW moves wiper toward `/IN_MIX` = louder | **PASS** |
| `VR1` | `3296W/Y 1k` | `1:/NX`, `2:/NY`, `3:/NY` | `CCW` arrow on Pin 1 (`/NX`); Pin 2+3 shorted to `/NY` | Turning CCW shorts `/NX` to `/NY` (`0 Ω` = min `Iq`) | **PASS** |
| `TB1` | `KF301-2P` | `1:/SPK`, `2:GND` | Silkscreen `SPK+` at `Y=115.20`, `GND` at `Y=100.80` | Matches `Pad 1 (/SPK)` South & `Pad 2 (GND)` North | **PASS** |

---

## 6. BOM Supplement Table (MPN, Exact Body Dimensions & VN Suppliers — No Value Changes)

> Additions/corrections recommended for [BOM_MUA_LINH_KIEN_VN.csv](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv) (`STT 1–48`; lines `49–51` are off-board accessories).

| STT | Designator | Value | MPN (Xác thực / Đề xuất) | LCSC | Kích thước thân (`Ø×H` / `L×W×H`, Pitch, Chân) | Nhà cung cấp VN tham khảo |
| :---: | --- | --- | --- | --- | --- | --- |
| 1, 36 | `Q1_pre, Q2_drv, Q2_buf` | `2N2222A` | `PN2222ABU` (onsemi, **E-B-C**) | `C896866` | `TO-92`: `4.58 × 3.56 × 4.58 mm`, `P=2.54 mm` (bẻ), chân `0.45×0.48 mm` | Linh Kiện Thành Công / Hshop / Banlinhkien (đo xác nhận `E-B-C` trước hàn) |
| 2, 48 | `JP_PWR, J_IN_LAB, JP_IN` | `PinHeader 1x02 / 1x03` | `PM2.54-1x2PZZ` / `PM2.54-1x3PZZ` | `C2883695` / `C2883696` | `5.08×2.54×8.5 mm` (`1x2`) / `7.62×2.54×8.5 mm` (`1x3`), `P=2.54 mm`, pin `□0.64 mm` | Hshop / Nshop / Banlinhkien / Thế Giới IC |
| 3 | `Re_buf` | `300 1W` | `MF1W-300R` / `MFR100FTE52-300R` | — | `DIN0411`: `Ø3.6 × L9.9 mm`, `P=12.70 mm`, chân `Ø0.80 mm` | Banlinhkien / Thành Công / Thế Giới IC |
| 4–16, 39–41 | `R*` (21× 1/4W) | `10..150k` | `MFR-25FBF52-*` (Yageo 1/4W 1%) | — | `DIN0207`: `Ø2.4–2.5 × L6.3 mm`, `P=10.16 mm`, chân `Ø0.55 mm` | Banlinhkien / Hshop / Nshop / Thành Công |
| 17 | `C_rf` | `330pF` | **Sửa:** `RDE5C1H331J0K1H03B` *(thay cho `CC0805-330P`)* | — | Tụ gốm cắm `50V`: `D5.0 × T2.5 mm`, `P=5.00 mm`, chân `Ø0.50 mm` | Banlinhkien / Thành Công / Nshop (tụ gốm 331 50V chân 5mm) |
| 18 | `C_m` | `68pF` | **Sửa:** `RDE5C1H680J0K1H03B` *(thay cho `CC0805-68P`)* | — | Tụ gốm cắm `50V`: `D5.0 × T2.5 mm`, `P=5.00 mm`, chân `Ø0.50 mm` | Banlinhkien / Thành Công / Nshop (tụ gốm 68pF 50V chân 5mm) |
| 19, 27 | `C_dec2, C_dec, C_zob` | `100nF` | `178MU0002` (KNSCHA MLCC THT) | `C5632426` | `D5.0 × H4.0 × T2.5 mm`, `P=5.08 mm`, chân `Ø0.50 mm` | Banlinhkien / Hshop / Nshop (tụ 104 50V chân 5mm) |
| 20, 29 | `C_c1, Cin` | `10uF 50V` | `ERS1HM100D11OT` (AISHI) | `C106654` | `Ø5.0 × H11.0 mm`, `P=2.0 mm` (vừa pad `P2.5 mm`, max `Ø6.3 mm`), chân `Ø0.50 mm` | Banlinhkien / Thành Công / Thế Giới IC |
| 21 | `C_fb` | `100uF 25V` | `ERS1EM101E11OT` (AISHI) | `C106667` | `Ø6.3 × H11.0 mm`, `P=2.50 mm`, chân `Ø0.50 mm` | Banlinhkien / Thành Công / Hshop |
| 22 | `C_c2` | `220uF 25V NP` | `ECEA1EN221U` (Panasonic SU Bi-Polar) | — | **`Ø10.0 × H16.0 mm`, `P=5.00 mm`**, chân `Ø0.60 mm` *(cần đổi FP PCB sang D10 P5.0!)* | Thế Giới IC / ICĐC / Shopee (lưu ý đúng loại **NP/BP** `Ø10mm`) |
| 23 | `C_dec1, Ce2` | `470uF 25V` | `ERS1EM471F16OT` (AISHI) | `C106651` | **`Ø8.0 × H16.0 mm`**, `P=3.50 mm`, chân `Ø0.60 mm` *(bắt buộc `Ø8mm`, tránh `Ø10mm`)* | Banlinhkien / Thành Công / Thế Giới IC |
| 24 | `Cboot` | `100uF 50V` | `ERS1HM101F12OT` (AISHI) | `C112510` | `Ø8.0 × H12.0 mm`, `P=3.50 mm` (hoặc `Ø10×12.5 P5.0`), chân `Ø0.60 mm` | Banlinhkien / Thành Công / Hshop |
| 25 | `Ce1` | `470uF 25V` | `ERS1EM471F16OT` (AISHI) | `C106651` | `Ø8.0 × H16.0 mm`, `P=3.50 mm` (FP hỗ trợ tới `Ø10 mm`), chân `Ø0.60 mm` | Banlinhkien / Thành Công |
| 26 | `C_bias` | `47uF 50V` | `ERS1HM470E11OT` (AISHI) | `C106665` | `Ø6.3 × H11.0 mm`, `P=2.50 mm`, chân `Ø0.50 mm` | Banlinhkien / Thành Công |
| 28 | `C_pwr` | `2200uF 50V` | `ERE1HM222L30OT` (AISHI) | `C383050` | `Ø16.0 × H30.0 mm`, `P=7.50 mm`, chân `Ø0.80 mm` | Banlinhkien / Thành Công / Thế Giới IC |
| 30 | `Cout` | `1000uF 50V` | `50PX1000MEFC12.5X25` (Rubycon) | `C88721` | `Ø12.5 × H25.0 mm` (tối đa `Ø13.0 mm`), `P=5.00 mm`, chân `Ø0.60–0.80 mm` | Banlinhkien / Thành Công / Thế Giới IC |
| 31 | `D_prot` | `1N5819` | `1N5819` (DO-41 1A 40V) | `C402218` | `DO-41`: `Ø2.7 × L5.2 mm`, `P=10.16 mm`, chân `Ø0.71–0.86 mm` | Banlinhkien / Hshop / Nshop / Thành Công |
| 32 | `D1, D2` | `1N4148` | `1N4148` (DO-35) | `C402212` | `DO-35`: `Ø2.0 × L4.0 mm`, `P=7.62 mm`, chân `Ø0.50 mm` | Banlinhkien / Hshop / Nshop / Thành Công |
| 33 | `LED_PWR` | `RED 3mm` | `TZ-L2-03YYBR2RDJ30-003` | `C779429` | `Ø3.0 × H5.2 mm`, `P=2.54 mm`, chân `0.50×0.50 mm` (`diag 0.71 mm`) | Banlinhkien / Hshop / Nshop |
| 34 | `J1` | `DC5525 5.5x2.5mm` | `DC005-2.5` | `C7507454` | `14.2 × 9.0 × 11.0 mm`, kim tâm `2.5 mm`, 3 chân dẹt `~2.5–3.0×0.3 mm` | Linh Kiện Thành Công / Hshop / Nshop |
| 35 | `J2` | `3F07 / PJ-307` | `PJ-307` / `PJ-307C` | `C2939173` | `14.0 × 12.0 × 6.0 mm` (barrel nhô `3.0 mm`), 5 chân PTH + 5 chốt nhựa `Ø1.2 mm` | Linh Kiện Thành Công / Banlinhkien / Hshop |
| 37 | `Q3_out` | `TIP41C` | `TIP41C` (ST / onsemi) | `C963394` | `TO-220`: `10.1 × 4.5 × 9.15 mm` (+tab `6.4 mm`), `P=2.54 mm`, chân `0.87×0.56 mm` max | Banlinhkien / Hshop / Thành Công |
| 38 | `Q4_out` | `TIP42C` | `TIP42C` (ST / onsemi) | `C2900601` | `TO-220`: `10.1 × 4.5 × 9.15 mm` (+tab `6.4 mm`), `P=2.54 mm`, chân `0.87×0.56 mm` max | Banlinhkien / Hshop / Thành Công |
| 42 | `Re3, Re4` | `0.47 5W` | `SQP5W-0R47J` | — | Sứ trắng `22.0 × 9.5 × 9.5 mm` (`±1 mm`), `P=30.48 mm`, chân `Ø0.80 mm` | Banlinhkien / Thành Công / Nshop |
| 43 | `TB1` | `KF301-2P` | `KF301-5.0-2P` (hoặc `KF301-5.08-2P`) | `C474881` | `10.0 × 7.5–8.0 × 10.0 mm`, `P=5.0/5.08 mm`, chân `0.9×0.9 mm` (`0.67–1.0 mm`) | Banlinhkien / Hshop / Nshop / Thành Công |
| 44 | `VR1` | `1k 3296W/Y` | `3296W-1-102` (Bourns) | `C118949` | `9.53 × 4.83 × 10.03 mm`, `P=2.54 mm`, chân `Ø0.51 mm` | Banlinhkien / Hshop / Nshop / Thế Giới IC |
| 45 | `VR_vol` | `B10K WH148` | `WH148-B10K-15MM` | — | Thân `Ø17 × 9.5 mm`, trục `L15 mm` nhô `11.35 mm`, `P=5.00 mm`, chân `~1.0×0.35 mm` | Banlinhkien / Hshop / Nshop / Thành Công |
| 46–47 | `H1..H4`, `TP1..TP7` | M3 / TestPoint | Không mua (hoặc `PinHeader 1x01`) | — | `H1..H4`: `NPTH Ø3.2 mm`; `TP1..TP7`: `Pad Ø2.0 mm, Drill Ø1.0 mm` | — |
