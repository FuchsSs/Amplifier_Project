# Class-AB OTL 12V Audio Amplifier — KiCad 10 PCB Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Design, verify (ERC, DRC, SPICE, EMC, Thermal, Gerber DFM), and export manufacturing-ready 2-layer PCB fabrication files for the 5-block Class-AB OTL 12V/8Ω audio amplifier in KiCad 10 at `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/`.

**Architecture:** Single 2-layer FR4 PCB (`100mm × 70mm`, `1.6mm`, `1oz Cu`, green solder mask, white top silkscreen) laid out strictly left-to-right matching the 5 Multisim functional blocks (`Input & Volume -> Class-A Preamp -> Vbe Bias & Thermal -> Class-AB OTL Power -> Power Filter & Speaker`). Top layer (`F.Cu`) routes signal and power traces cleanly (`>= 1.5mm` for high-current power/output rails, `0.4mm` for signal), while bottom layer (`B.Cu`) forms a continuous `GND Plane` with thermal reliefs and clean separation between small-signal ground and high-current speaker/power ground returns.

**Tech Stack:** KiCad `10.0.8` (`kicad-cli`, Python `pcbnew`), `kicad-happy` (`kicad`, `spice`, `emc`, `bom`, `jlcpcb` analyzers), `KiCAD-MCP-Server` (`v2.10.0` via `kicad_mcp`), `ngspice`.

**Spec:** Based on user-confirmed physical BOM & Multisim netlist [amp_classAB.cir](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/amp_classAB.cir), [Chat1.pdf](file:///home/fuchs/Documents/Amplifier_Project/Chat1.pdf) (pp. 20–21), BKS Hardware rules, and user confirmation on `2026-12-07`.

---

## Global Constraints

- **Target workspace directory:** `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/` (`amp_classab_otl.kicad_pro`, `amp_classab_otl.kicad_sch`, `amp_classab_otl.kicad_pcb`).
- **KiCad version:** `10.0.8` native S-expression format; zero SWIG/KiCad-5 legacy workarounds.
- **PCB Fab Rules (Vietnam 2-layer FR4 fast-turn baseline / JLCPCB Standard compatibility):**
  - Board outline: `Edge.Cuts` closed rectangle `100mm × 70mm` (2mm corner radius), `4× M3` mounting holes (`3.2mm` non-plated drill, `6.0mm` keepout ring) at corners `(4, 4)` inset.
  - Minimum trace width: `0.4mm` (signal), `1.5mm–2.0mm` (`+12V`, `SPK_NODE`, `SPK_OUT`, high-current `GND` spurs); minimum clearance: `0.25mm` (polygon clearance `0.35mm`).
  - Minimum via: `0.8mm` outer diameter / `0.4mm` drill (`0.5mm` drill for power/stitching vias).
  - Bottom layer (`B.Cu`): Solid copper pour connected to `GND`, isolated from board edge by `0.5mm` rule/keepout.
  - Top silkscreen (`F.SilkS`): `1.0mm × 1.0mm` text, `0.15mm` line width, block labels (`1. NGUON 12V`, `2. NGO VAO`, `3. TIEN KĐ`, `4. BU NHIET`, `5. CONG SUAT`, `6. XUAT LOA`), polarity `+ / -` near `J1`, `TB1`, and every electrolytic capacitor; zero silkscreen overlapping solder mask openings (`F.Mask`).
- **Confirmed Physical Components & Footprints:**
  - `J1` (`DC-005 / DC5525 5.5×2.5mm`): Custom THT footprint `BarrelJack_DC005_5.5x2.1mm` derived verbatim from user's Linh Kiện Thành Công / DC5525 drawing (`13.5mm` rear `+12V` center pin `#1`, `11.0mm / +4.8mm` side sleeve `GND` pin `#2`, `7.5mm` middle switch pin `#3` bridged to `GND` so plug insertion never disconnects ground; **round holes `Ø 3.3mm`** per user preference for easy solder filling without fab slot fee), followed by **series reverse-polarity protection diode footprint `D_prot` (`1N5819 / 1N4007`) with parallel solder-jumper `JP_PWR`** so user can install diode protection or bridge directly.
  - `J2` (`3F07 / PJ-307 3.5mm 5-pin THT`): Custom THT footprint `AudioJack_3.5mm_3F07_THT` verified against manufacturer `PJ-307 / PJ-307C` LCSC datasheets (`C2939173` / `C16684`): **`Pin 1=GND` at `(0, 0)`, outer `Pin 2=Right` at `(+5.0, +5.0)` and outer `Pin 5=Left` at `(+5.0, -5.0)`, inner `Pin 3/4 = NC switches` at `(+5.0, ±2.5)` left unconnected**, **`Ø 1.75mm` round drills** to clear `1.5×0.8mm` (`1.70mm` diagonal) flat blades, plus **`5× Ø 1.3mm` NPTH holes** for bottom plastic positioning pegs; passive stereo-to-mono summing (`R_mixL = 1kΩ` on Pin 5, `R_mixR = 1kΩ` on Pin 2) before `VR_vol`.
  - `VR_vol` (`B10K WH148`): `Potentiometer_THT:Potentiometer_Alps_RK163_Single_Horizontal` (`5.0mm` pin pitch, `5.0mm` shaft-to-pin offset, `1.2mm` drill; **verified CW direction: Pin 1 CCW = `GND`, Pin 2 Wiper = `Cin (-)` (`0V`), Pin 3 CW = `IN_MIX` so turning clockwise increases volume**).
  - `VR1` (`3296W/Y 1kΩ`): Custom universal 4-hole footprint `Potentiometer_3296W_3296Y_Universal` accepting **both** inline `3296W` `(0,0)-(-2.54,0)-(-5.08,0)` and staggered triangle `3296Y` `(-2.54,+2.54)`, wired `Pin 1+2` so **CCW turn = `0Ω` minimum `Iq`**, in parallel with safety shunt **`R_vr_lim = 10Ω 1/4W`** (caps `R_eff <= 10Ω` -> `Iq <= 59 mA`).
  - `Re3, Re4` (`0.47Ω 5W` sứ trắng 2 đầu chân nằm ngang): `Resistor_THT:R_Axial_Power_L25.0mm_W9.0mm_P30.48mm` (`Ø 1.2mm` drills, `27.94–30.48mm` span for clean lead bend without stressing ceramic body).
  - `C_pwr` (`2200µF 50V`): `Capacitor_THT:CP_Radial_D16.0mm_P7.50mm` (`Ø 1.2mm` drills, reserved `18mm` silkscreen/courtyard clearance).
  - `Cout` (`1000µF 50V`): `Capacitor_THT:CP_Radial_D13.0mm_P5.00mm` (`Ø 1.2mm` drills, confirmed from user's JWCO 50V grid photo: `Ø 13mm`, `5.0mm` pitch).
  - `Cin` (`10µF 50V` — **CRITICAL POLARITY: `+` to `BASE1 (+2.0V)`, `-` to `VR_vol` wiper (`0V`)**), `C_c` (`47µF 50V`), `Ce` (`470µF 16–25V`, dual-pitch `P3.50mm / P5.00mm` custom footprint), `Cboot` (`100µF 50V` bootstrap: `+` to `BBOOT (+9.36V)`, `-` to `MID (+6.07V)`, dual-pitch `P3.50mm / P5.00mm` custom footprint): fits both `Ø 8mm` and `Ø 10mm` radial caps without bending leads, plus optional DNI RF-shunt pad `C_rf (470pF–1nF)` at `IN_MIX -> GND`.
  - **Zobel Output Stability Network:** `R_zob = 10Ω 1/4W–1/2W` in series with `C_zob = 100nF` across speaker output (`SPK -> GND`) to damp inductive voice-coil (`8Ω + 0.4mH`) ultrasonic peaking (`70.8 kHz`), plus DNI Miller pad `C_bc (100pF)` across `Q1` B–C.
  - **Finalized Option 2 Rev 2 Tuned Values:** `R1 = 15kΩ`, `R2 = 3.3kΩ`, `Rc = 470Ω`, `Re_min = 15Ω`, `Re1 = 33Ω`, `Re2 = 68Ω`, `Ce = 470µF 16–25V`, `C_c = 47µF`, `Rb1a = 330Ω`, `Rb1b = 330Ω`, `Cboot = 100µF`, `R_vr_lim = 10Ω // VR1`, `Rb2 = 680Ω`, plus **DNI (Do Not Install) pads `Rf` + `Cf` (`SPK -> BASE1`)** for optional NFB experimentation.
  - `C_dec` (`100nF`): `Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm`, placed within `<= 8mm` loop of `J1` / `Q2, Q3` collectors.
  - `Q1` (`2N2222` TO-92): Verified pinout symbol (`Q_NPN_EBC` for `PN2222A` unless user confirms `P2N2222A` CBE) + `Package_TO_SOT_THT:TO-92_Inline_Wide`.
  - `Q2` (`TIP41C`), `Q3` (`TIP42C`): `Package_TO_SOT_THT:TO-220-3_Vertical` with explicit `28mm × 18mm` courtyard reservation for TO-220 aluminum heatsinks; `D1, D2` (`1N4148`, `D_DO-35_SOD27_P7.62mm_Horizontal`) placed thermally adjacent (`<= 6mm`) to `Q2/Q3` heatsinks.
  - **Additions:** Power indicator LED `LED_PWR` (Red/Green `3mm` THT `LED_D3.0mm`) + `R_LED` (`1.2kΩ 1/4W`, ~8.3mA at 12V), 3-pin mode jumper `J_CE` (`PinHeader_1x03_P2.54mm_Vertical`: Config A `Re2` bypass vs Config B full `Re1+Re2` bypass), and 7 test points (`TP_VCC`, `TP_GND`, `TP_IN`, `TP_C1`, `TP_BIAS`, `TP_MID`, `TP_OUT`) using `TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm`.

## Review Focus

1. **DC-005 Pinout Reversal Hazard:** KiCad's stock `BarrelJack_Horizontal` numbers Pin 2 (`-6, 0`) on the spring switch and Pin 3 (`-3, +4.7`) on the fixed sleeve — opposite to the user's Thành Công datasheet; verify custom footprint pins match datasheet AND bridge middle+side ground lugs so plug insertion never cuts ground.
2. **High-Voltage `50V` Capacitor & `5W` Resistor Mechanical Collision:** `2200µF 50V` (~16–18mm Ø) and two `0.47Ω 5W` cement blocks (~25×9mm each) plus two TO-220 heatsinks easily overlap on a compact board; enforce non-overlapping `3D/CrtYd` bounding boxes and inspect rendered SVG/PNG before Gerber export.
3. **`3F07` 5-Pin Audio Jack Footprint & Stereo-to-Mono Shorting:** KiCad 10 has no built-in `3F07` THT footprint; build custom footprint from caliper/datasheet dimensions and decouple L+R inputs via `R_mix1/R_mix2` (e.g., `1kΩ` or `1kΩ` + DNI pad) instead of hard-shorting stereo source channels.
4. **`2N2222` TO-92 E-B-C vs C-B-E Variant Trap:** Standardize schematic pin numbering against physical package marking (`PN2222A` = `1:E, 2:B, 3:C`; `P2N2222A` = `1:C, 2:B, 3:E`) before syncing schematic to PCB.
5. **Thermal Runaway on `VR1` Bias String:** Wire `VR1 (3296W 1kΩ)` with wiper tied to Pin 1 (rheostat mode) + label `TP_BIAS`/`TP_MID` clearly on `F.SilkS` with initial-turn trim instruction (`VR1 = 0Ω` before power-on!) to protect `TIP41C/TIP42C` during bring-up.

---

### Task 1: Project Scaffold & Verified Custom Component Library

**Files:**
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/amp_classab_otl.kicad_pro`
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/sym-lib-table`
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fp-lib-table`
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/libs/amp_custom.pretty/BarrelJack_DC005_5.5x2.1mm.kicad_mod`
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/libs/amp_custom.pretty/AudioJack_3.5mm_3F07_THT.kicad_mod`
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/libs/amp_custom.pretty/R_Cement_5W_Horizontal_P27.94mm.kicad_mod`
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/scripts/verify_footprints.py`

**Interfaces:**
- Produces project-local footprint library `amp_custom` mapped in `fp-lib-table` with verified coordinates for `J1` (`DC-005`), `J2` (`3F07`), and `Re3/Re4` (`5W` ceramic).

- [ ] **Step 1: Initialize KiCad 10 project structure and library tables**
  Create `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/amp_classab_otl.kicad_pro` with KiCad 10 design rules (`min_track_width = 0.25mm`, `min_clearance = 0.25mm`, `min_via_diameter = 0.8mm`, `min_via_drill = 0.4mm`, `min_silk_clearance = 0.15mm`), plus `fp-lib-table` pointing `${KIPRJMOD}/libs/amp_custom.pretty`.

- [ ] **Step 2: Author `BarrelJack_DC005_5.5x2.1mm.kicad_mod` from user's Thành Công drawing**
  Anchor Pin 1 (`+12V` rear center blade, `13.5mm` from front edge) at `(0, 0)`, Pin 3 (middle switch blade, `7.5mm` from front -> `(-6.0, 0)`), and Pin 2 (side sleeve `GND` blade, `11.0mm` from front, `+4.8mm` offset -> `(-2.5, 4.8)`). Draw front overhang `F.Fab` & `F.SilkS` box matching `9.0mm × 14.2mm` body and clear polarity `+` / `-` silkscreen.

- [ ] **Step 3: Author `AudioJack_3.5mm_3F07_THT.kicad_mod` & `5W` resistor courtyard**
  Create `AudioJack_3.5mm_3F07_THT` from verified `PJ-307 / PJ-307C` datasheet (`14.0mm × 12.0mm`, **`Ø 1.75mm` round drills** for `1.5×0.8mm` pins, **`5× Ø 1.3mm` NPTH positioning peg holes**, Pin 1=GND, Pin 2=Right outer, Pin 5=Left outer, Pin 3/4=NC inner) and wrap `R_Cement_5W_Horizontal_P30.48mm` with `25mm × 10mm` body + `33mm × 12mm` courtyard so two side-by-side 5W blocks never collide.

- [ ] **Step 4: Run verification script on custom footprints**
  Run: `python3 /home/fuchs/Documents/Amplifier_Project/PCB_KiCad/scripts/verify_footprints.py` and `kicad-cli fp export svg` on `libs/amp_custom.pretty`.
  Expected: Zero syntax errors, pin numbering (`1,2,3` and `1..5`) verified, drill diameters `>= 1.0mm`, courtyard non-zero on all custom footprints.

---

### Task 2: Complete KiCad 10 Schematic, ERC & SPICE Equivalence Check

**Files:**
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/amp_classab_otl.kicad_sch`
- Test: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/analysis/schematic.json`

**Interfaces:**
- Consumes: `amp_custom` footprints + standard KiCad 10 symbols (`Device`, `Connector`, `Transistor_BJT`, `Diode`).
- Produces: Netlist-complete `amp_classab_otl.kicad_sch` with footprint & BOM properties populated on every symbol.

- [ ] **Step 1: Generate clean hierarchical/partitioned schematic (`amp_classab_otl.kicad_sch`)**
  Place 5 framed functional blocks left-to-right matching the approved Option 2 diagram (`amp_classAB_v2_opt.cir`):
  1. `J1 (DC5525 / DC-005)` -> `LED_PWR` + `R_LED (1.2k)` + `C_pwr (2200uF 50V)` + `C_dec (100nF)` -> `PWR_FLAG` & `+12V` / `GND`.
  2. `J2 (3F07)` -> `R_mixL (1k)` / `R_mixR (1k)` -> `VR_vol (WH148 B10K)` -> `Cin (10uF 50V)`.
  3. Pre-amp CE: `R1 (15k)`, `R2 (3.3k)`, `Q1 (2N2222A PN2222 EBC)`, `Rc (470R)`, `Re_min (15R)`, `Re1 (33R)`, `Re2 (68R)`, `J_CE (3-pin jumper)`, `Ce (470uF 25V)`, `C_c (47uF 50V)`, plus DNI pads `Rf / Cf` (`SPK -> BASE1`).
  4. Thermal bias & Bootstrapped Class-AB power: `Rb1a (330R)`, `Rb1b (330R)`, `Cboot (100uF 50V)` to `MID`, `D1, D2 (1N4148)`, `VR1 (3296W 1k)` rheostat in parallel with **`R_vr_lim (10R 1/4W)`**, `Rb2 (680R)`, `Q2 (TIP41C)`, `Q3 (TIP42C)`, `Re3, Re4 (0.47R 5W)`.
  5. Output & Test Points: `Cout (1000uF 50V)`, `TB1 (KF301-2P)`, plus `TP_VCC`, `TP_GND`, `TP_IN`, `TP_C1`, `TP_BIAS`, `TP_MID`, `TP_OUT`.

- [ ] **Step 2: Run KiCad 10 ERC and `kicad-happy` schematic analyzer**
  Run:
  ```bash
  kicad-cli sch erc --severity-all --exit-code-violations -o PCB_KiCad/analysis/erc.rpt PCB_KiCad/amp_classab_otl.kicad_sch
  python3 /home/fuchs/kicad-happy/skills/kicad/scripts/analyze_schematic.py PCB_KiCad/amp_classab_otl.kicad_sch --output PCB_KiCad/analysis/schematic.json
  ```
  Expected: `0` ERC errors/warnings (`PWR_FLAG` present on `+12V` and `GND`), `transistor_pin_analysis[]` confirms exact `B/C/E` net mapping on `Q1`, `Q2`, `Q3`, component count matches updated Option 2 BOM.

- [ ] **Step 3: Export KiCad SPICE netlist and re-verify against Option 2 baseline**
  Run:
  ```bash
  kicad-cli sch export netlist --format spice -o PCB_KiCad/analysis/kicad_netlist.cir PCB_KiCad/amp_classab_otl.kicad_sch
  kicad-cli sch export svg -o PCB_KiCad/analysis/ PCB_KiCad/amp_classab_otl.kicad_sch
  ```
  Verify gain (`Av ≈ 2.7x` Mode A / `7.2x` Mode B), quiescent current (`Iq ≈ 28–34mA`), midpoint voltage `V(MID) ≈ 6.07V`, and THD match `Multisim_Sim/results_ngspice_v2.txt`.

---

### Task 3: PCB Layout, Mechanical Floorplan & Board Sync

**Files:**
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/amp_classab_otl.kicad_pcb`
- Output: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/analysis/placement_preview.svg`

**Interfaces:**
- Consumes: `amp_classab_otl.kicad_sch` netlist & footprints.
- Produces: Placed `amp_classab_otl.kicad_pcb` with locked I/O edges, mounting holes, heatsink clearances, and zero courtyard overlaps.

- [ ] **Step 1: Import schematic connectivity & footprints into `amp_classab_otl.kicad_pcb`**
  Create board (`100mm × 70mm` rounded `Edge.Cuts`, `4× M3` mounting holes) and sync every component, pad net, and netclass (`Power`: width `1.5mm`, `Speaker`: width `1.8mm`, `Signal`: width `0.4mm`) via `pcbnew` / `KiCAD-MCP-Server`.

- [ ] **Step 2: Lock mechanical perimeter & large power components**
  - West/Front edge: `J2 (3F07)` audio jack & `VR_vol (WH148)` shaft facing outward cleanly (no interference with `C_pwr` or mounting holes).
  - North/Rear-Left edge: `J1 (DC-005)` barrel jack overhanging rear edge + `C_pwr (2200µF 50V)` (`18mm` dia) + `C_dec (100nF)` + `LED_PWR` nearby.
  - Center: Block 3 (`Q1, R1, R2, Rc, Re1, Re2, J_CE, Ce`) away from high-current traces; `D1, D2` positioned right between/next to `Q2, Q3` TO-220 heatsinks (`28mm × 18mm` reserved keepout per transistor, tab facing heatsink side).
  - East/Output edge: `Re3, Re4` (`0.47Ω 5W` horizontal/vertical cleanly spaced `>= 4mm` apart for airflow), `Cout (1000µF 50V)`, and `TB1 (KF301-2P SPK_OUT)` facing East edge.
  - Place all 7 `TP_*` pads along an accessible strip near top/front edge for easy multimeter/oscilloscope probing.

- [ ] **Step 3: Check courtyard & mechanical clearances**
  Run `analyze_pcb.py` courtyard check and export SVG/3D view (`kicad-cli pcb render`) to visually inspect spacing of `WH148`, `2200µF/1000µF 50V`, `5W` cement resistors, and TO-220 heatsinks before routing.

---

### Task 4: Copper Routing, Bottom `GND Plane`, Silkscreen & Multi-Domain Audits

**Files:**
- Modify: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/amp_classab_otl.kicad_pcb`
- Output: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/analysis/pcb_full.json`, `emc.json`, `drc.rpt`

**Interfaces:**
- Consumes: Placed `amp_classab_otl.kicad_pcb`.
- Produces: Fully routed 2-layer PCB with filled `B.Cu` GND plane, zero DRC violations, and verified silkscreen.

- [ ] **Step 1: Route power, speaker, and signal traces cleanly on `F.Cu` (minimize `B.Cu` crossings)**
  - Route `+12V` bus (`1.5mm`), `SPK_NODE` / `SPK_OUT` (`1.8mm–2.0mm`), and `Q2/Q3` collector/emitter paths (`1.5mm`) purely on `F.Cu` with chamfered 45° corners.
  - Route small-signal audio (`0.4mm`) on `F.Cu` well clear of power traces; use short `B.Cu` jumpers (`<= 10mm`) only where strictly unavoidable so the bottom `GND Plane` remains unbroken.

- [ ] **Step 2: Create `B.Cu` GND copper zone + stitching vias + tidy `F.SilkS`**
  - Add solid `GND` zone on `B.Cu` (`clearance = 0.35mm`, `min_width = 0.25mm`, `thermal_gap = 0.4mm`, `thermal_bridge_width = 0.5mm`), add `GND` stitching vias around `J1`, `Q1`, `Q2/Q3`, and `TB1`, then refill zones (`pcbnew.ZONE_FILLER`).
  - Position all reference designators (`R1`, `Q1`...), values where helpful, polarity `+ / -` markers, block boundary silkscreen lines + Vietnamese/English titles, and bring-up warning (`VR1=0R truoc khi cap nguon!`) with zero pad overlap.

- [ ] **Step 3: Run KiCad DRC + full `kicad-happy` audit suite**
  Run:
  ```bash
  kicad-cli pcb drc --severity-all --refill-zones --exit-code-violations -o PCB_KiCad/analysis/drc.rpt PCB_KiCad/amp_classab_otl.kicad_pcb
  python3 /home/fuchs/kicad-happy/skills/kicad/scripts/analyze_pcb.py PCB_KiCad/amp_classab_otl.kicad_pcb --full --schematic PCB_KiCad/analysis/schematic.json --output PCB_KiCad/analysis/pcb_full.json
  python3 /home/fuchs/kicad-happy/skills/kicad/scripts/cross_analysis.py --schematic PCB_KiCad/analysis/schematic.json --pcb PCB_KiCad/analysis/pcb_full.json
  python3 /home/fuchs/kicad-happy/skills/emc/scripts/analyze_emc.py --schematic PCB_KiCad/analysis/schematic.json --pcb PCB_KiCad/analysis/pcb_full.json --output PCB_KiCad/analysis/emc.json
  ```
  Expected: `0` DRC errors, `0` unconnected nets, `0` courtyard collisions, `0` silkscreen-over-pad violations, GND return path unbroken under signal traces.

---

### Task 5: Vietnam Fab Gerber/Drill Export, Visual Verification & Assembly Guide

**Files:**
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/gerbers/*` (`F_Cu`, `B_Cu`, `F_Mask`, `B_Mask`, `F_Silkscreen`, `Edge_Cuts`, `.drl`)
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/amp_classab_otl_gerbers.zip`
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv`
- Create: `/home/fuchs/Documents/Amplifier_Project/PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md`

- [ ] **Step 1: Export Gerber + Excellon drill + BOM + 2D/3D inspection renders**
  Run `kicad-cli pcb export gerbers`, `kicad-cli pcb export drill` (`--excellon-units mm --generate-map`), `kicad-cli sch export bom`, and `kicad-cli pcb render` (Top & Bottom 3D PNGs).

- [ ] **Step 2: Run Gerber DFM verification & inspect rendered PNGs**
  Run:
  ```bash
  python3 /home/fuchs/kicad-happy/skills/kicad/scripts/analyze_gerbers.py PCB_KiCad/fab/gerbers/
  ```
  Inspect top/bottom 3D PNG renders directly via `read_file` to verify pad masks, `F.SilkS` readability, `GND` plane fill, and connector orientation, then zip Gerbers cleanly into `PCB_KiCad/fab/amp_classab_otl_gerbers.zip`.

- [ ] **Step 3: Write bring-up & measurement guide (`HUONG_DAN_HAN_VA_DO_KIEM.md`)**
  Document soldering order (low components -> tall capacitors/5W resistors -> heatsinks/connectors), exact pre-power resistance check (`J1` `+12V` vs `GND`), `VR1` zero-bias starting position, expected voltages at `TP_VCC` (`12.0V`), `TP_C1`, `TP_BIAS`, `TP_MID` (`~6.0V`), `TP_OUT`, and `J_CE` jumper behavior.
