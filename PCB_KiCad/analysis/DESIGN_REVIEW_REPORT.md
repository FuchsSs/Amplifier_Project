# Class-AB OTL 12V Audio Amplifier — Design Review Report

**Project:** `amp_classab_otl` (Rev 2.0 / Option 2 Rev 2 — 5-Block Class-AB OTL 12V / 8Ω Audio Amplifier)  
**KiCad Version:** KiCad `10.0.8` (single schematic sheet, 2-layer `110.0 × 75.0 mm` FR4 PCB)  
**Date:** 2026-12-07  
**Analyzers Run:** `kicad-cli sch erc`, `kicad-cli pcb drc`, `kicad-cli sch export netlist --format spice`, `kicad-cli pcb render`, `analyze_schematic.py`, `analyze_pcb.py --full`, `cross_analysis.py`, `analyze_emc.py`, `analyze_thermal.py` (skipped due to missing power-dissipation/datasheet cache), `analyze_gerbers.py`, plus `libngspice.so.0` (`ngspice-42`) DC OP and transient thermal verification.

---

## Overview

`amp_classab_otl` is a single-supply (`+12V DC`), 8Ω-loaded discrete Class-AB OTL audio power amplifier organized left-to-right into five functional blocks: (1) `+12V` barrel-jack power input with optional reverse-polarity diode `D_prot` / solder-jumper bypass `JP_PWR` and `2200µF` bulk filtering, (2) `3.5mm` stereo-to-mono summing input (`J2`, `R_mixL`/`R_mixR`) and `B10K` volume control (`VR_vol`), (3) `PN2222A` (`Q1`) Class-A common-emitter voltage stage with two-mode gain jumper `J_CE` (`Mode A: ~2.75×`, `Mode B: ~7.36×`), (4) dual-diode + trimmer (`D1`, `D2`, `VR1` // `R_vr_lim 10Ω`) thermal bias and bootstrapped (`Cboot`) `TIP41C`/`TIP42C` (`Q2`/`Q3`) push-pull output stage, and (5) `1000µF` OTL output coupling (`Cout`), Zobel network (`R_zob`/`C_zob`), and `KF301` speaker terminal (`TB1`).

All 6 critical hardware safety locks, schematic/PCB pin-net parity across all 49 components, `kicad-cli` ERC (`0` violations) and DRC (`0` violations, `0` unconnected items), and post-silkscreen-polish Gerber/Excellon exports (`0` errors) pass verification.

---

## Critical Findings

| Severity | Issue | Evidence Basis | Section |
| :--- | :--- | :--- | :--- |
| **WARNING** | **`JP_PWR` is open by default (`SolderJumper_2_Open`) in series/parallel with `D_prot`** — this is intentional so `D_prot` (`1N5819`/`1N4007`) provides reverse-polarity protection unless the builder deliberately bridges `JP_PWR` for zero diode drop (`~0.35V`–`0.7V` saved). Leaving `D_prot` unpopulated AND `JP_PWR` open yields no `+12V` rail. | Raw-file verified + Analyzer-derived (`SJ-DET`) | [Power Tree](#power-tree) |
| **WARNING** | **No local `datasheets/` directory (`DS-002`)** — `37/37` BOM parts have MPNs populated, but no local PDF datasheet cache exists in `datasheets/`, so manufacturer pinouts cannot be marked PDF-verified here (assessed as raw-file / convention-consistent only). | Analyzer-derived (`DS-002`) | [Not Performed / Review Limits](#not-performed--review-limits) |
| **WARNING** | **Non-standard RefDes naming (`D_prot`, `JP_PWR`, `R_LED`, `Cin`, `Cout`, `Cboot`, `Ce`, `VR_vol`, etc.)** triggers `kicad-cli sch export netlist --format spice` `"Warning: schematic has annotation errors"` (22 functional names without trailing digits). Harmless for PCB fabrication/Gerbers; affects KiCad built-in SPICE export naming only. | Raw-file verified (`kicad-cli`) | [Analyzer Verification](#analyzer-verification) |
| **WARNING** | **EMC `RP-001`: `/SPK_OUT` probe tap (`0.5mm` trace to `TP7`) uses two `0.8/0.4mm` vias at `(196.5, 87.0)` and `(196.5, 92.0)` with nearest `GND` stitching via ~8.5mm away** — benign at `<20 kHz` audio frequencies (`TP7` carries negligible probe current while the main speaker path `Cout -> TB1` stays `1.8mm` on `F.Cu`), noted for completeness. | Raw-file verified + Analyzer-derived (`RP-001`) | [EMC / Cross-Domain Analysis](#emc--cross-domain-analysis) |

**Zero CRITICAL / blocking hardware or fabrication issues remain.**

---

## Component Summary

- **Total Schematic Symbols:** `49` (`38` BOM/unique lines in `schematic.json`; `45` placed active/passive/TP parts + `4` non-BOM M3 mounting holes `H1`–`H4`)
- **Total PCB Footprints:** `49` (`49` front-side, `0` back-side; `37` through-hole parts counted in `pcb_full.json` stats; `1` coarse SMD footprint `JP_PWR` `1.0×1.5mm` pads; `7` test points `TP1`–`TP7`; `4` mounting holes `H1`–`H4`)
- **Total Nets:** `26` (`24` functional nets + `2` explicit no-connect pins on `J2.3`, `J2.4`), `90` schematic wires, `2` `no_connect` flags
- **MPN Coverage:** `37/37` BOM components (`100.0%` MPN coverage; `0` missing footprints)

| Component Type | Count | Key Parts |
| :--- | :---: | :--- |
| Resistors | 18 | `R1 (15k)`, `R2 (3.3k)`, `Rc (470R)`, `Re_min (15R)`, `Re1 (33R)`, `Re2 (68R)`, `Rb1a/b (330R)`, `Rb2 (680R)`, `R_vr_lim (10R)`, `R_mixL/R (1k)`, `R_LED (1.2k)`, `R_zob (10R)`, `Re3/Re4 (0.47R 5W)`, `VR_vol (B10K)`, `VR1 (1k 3296)` |
| Capacitors | 8 | `C_pwr (2200uF 50V)`, `Cout (1000uF 50V)`, `Ce (470uF 25V)`, `Cboot (100uF 50V)`, `C_c (47uF 50V)`, `Cin (10uF 50V)`, `C_dec (100nF)`, `C_zob (100nF)` |
| Transistors (BJTs) | 3 | `Q1 (PN2222A)`, `Q2 (TIP41C)`, `Q3 (TIP42C)` |
| Diodes & LEDs | 4 | `D_prot (1N5819/1N4007)`, `D1 (1N4148)`, `D2 (1N4148)`, `LED_PWR (RED 3mm)` |
| Connectors & Jumper | 4 | `J1 (DC5525)`, `J2 (3F07 3.5mm)`, `TB1 (KF301-2P)`, `J_CE (1x03 header)`, plus `JP_PWR` (`SolderJumper_2_Open`) |
| Test Points & Mechanical | 11 | `TP1`–`TP7` (`TP_VCC, TP_GND, TP_IN, TP_C1, TP_BIAS, TP_MID, TP_OUT`), `H1`–`H4` (`M3 3.2mm NPTH`) |

---

## Power Tree

No active voltage regulators are present; the circuit operates directly from a single external `+12V DC` wall adapter:

```
J1 (DC5525 5.5x2.5mm, Pin 1 = +12V_RAW, Pins 2+3 = GND)
 └─► [+12V_RAW] ──┬── D_prot (1N5819 / 1N4007, K -> +12V, A -> +12V_RAW) ──┐
                  └── JP_PWR (SolderJumper_2_Open, optional bypass) ───────┴──► [+12V]
                                                                                  ├── C_pwr (2200uF 50V) + C_dec (100nF) -> GND
                                                                                  ├── R_LED (1.2k) -> LED_PWR -> GND (~8.3 mA)
                                                                                  ├── R1 (15k) / R2 (3.3k) -> Q1 Bias (BASE1 = +2.00V DC)
                                                                                  ├── Rc (470R) -> Q1 Collector (COL1 = +6.78V DC)
                                                                                  ├── Rb1a (330R) -> BBOOT (+9.36V DC) -> Rb1b (330R) -> BN (+6.73V DC)
                                                                                  └── Q2 Collector (TIP41C, tab/pin 2 = +12V) -> Re3 -> MID (+6.07V DC) -> Cout -> SPK_OUT (0V DC)
```

- **`PWR_FLAG` Coverage:** Present on `+12V_RAW`, `+12V`, and `GND` (`0` ERC power-pin errors).
- **Reverse-Polarity Protection (`PD-DET` / `SJ-DET`):** `D_prot` (`A=+12V_RAW`, `K=+12V`) is in parallel with `JP_PWR` (`SolderJumper_2_Open`). Installing `D_prot` (`1N5819` Schottky `~0.35V` drop or `1N4007` `~0.7V` drop) protects the board against reversed barrel adapters while `JP_PWR` remains open.

---

## Analyzer Verification

### Component Count & Parity
- **Schematic vs. PCB Count:** `49/49` exact match (`schematic.json` `total_components = 49` == `pcb_full.json` `footprint_count = 49` == raw S-expression `(footprint` count `49`).
- **Footprint, Value, MPN & Pin-Net Parity:** Python cross-check across all `49` components confirmed `0` footprint mismatches, `0` value mismatches, `0` MPN mismatches, and `0` functional pin-to-net mismatches between `amp_classab_otl.kicad_sch` and `amp_classab_otl.kicad_pcb`.
- **SPICE Export Annotation Note:** `kicad-cli sch export netlist --format spice` succeeded (exit `0`, all passive/active connections in `PCB_KiCad/analysis/kicad_netlist.cir` match `Multisim_Sim/amp_classAB_v2_opt.cir` topology and values; subcircuit parts `Q1–Q3, D1–D2, J1–J2, VR1, VR_vol` appear as `__Ref` placeholders because KiCad simulation models are not attached), emitting `"Warning: schematic has annotation errors"` solely due to 22 descriptive non-numeric references (`D_prot`, `C_pwr`, `Cin`, `Cout`, etc.).

### Hardware Safety Locks (All 6 Verified Directly on Raw Files & Renders)

| Lock | Component & Target | Raw `.kicad_pcb` / `.kicad_sch` / Gerber Evidence | Status |
| :--- | :--- | :--- | :---: |
| **1. `J1 (DC5525)`** | `Ø 3.3mm` drills; Pin 1=`+12V_RAW`, Pin 2 & 3 BOTH=`GND`, facing West edge | `BarrelJack_DC005_5.5x2.1mm` at `(113.9, 63.5)` rot `0°`: Pad 1 `(113.90, 63.50)` `Ø 3.3mm` `/+12V_RAW`; Pad 2 `(111.40, 68.30)` `Ø 3.3mm` `GND`; Pad 3 `(107.90, 63.50)` `Ø 3.3mm` `GND`; `3× 3.3mm` PTH confirmed in `PTH.drl`. West edge `x=100.0`, front body edge `x=100.4`, opening faces West. | **PASS** *(Raw-file verified)* |
| **2. `J2 (3F07)`** | Pin 1=`GND`, outer Pin 2=`IN_R`, Pin 5=`IN_L`, inner 3/4 NC, `Ø 1.75mm` PTH + `5× 1.3mm` NPTH pegs, facing outward | `AudioJack_3.5mm_3F07_THT` at `(104.0, 103.5)` rot `0°`: Pad 1 `(104.0, 103.5)` `GND`; outer Pad 2 `(109.0, 98.5)` `/IN_R`; inner Pads 3 & 4 unconnected; outer Pad 5 `(109.0, 108.5)` `/IN_L`; `5× 1.75mm` PTH in `PTH.drl` + `5× 1.3mm` NPTH pegs in `NPTH.drl`. Barrel overhangs West edge (`x=97.5..100.5`) cleanly. | **PASS** *(Raw-file verified)* |
| **3. Electrolytic Polarities (`Cin` + 5 caps)** | Polarity matches `ngspice` DC OP (`results_ngspice_v2.txt`) | `Cin` (`10uF 50V`, rot `180°`): Pad 1 `+` `(131.5, 105.5)`=`/BASE1` (`+2.002V`), Pad 2 `-` `(129.0, 105.5)`=`/VIN_AC` (`0.000V`). Also: `C_pwr` `1(+)=+12V (+12.0V)`, `2(-)=GND (0V)`; `Ce` `1(+)=/CE_POS (+0.759V/+1.127V)`, `2(-)=GND (0V)`; `C_c` `1(+)=/COL1 (+6.784V)`, `2(-)=/NX (+6.048V)`; `Cboot` `1(+)=/BBOOT (+9.364V)`, `2(-)=/MID (+6.067V)`; `Cout` `1(+)=/MID (+6.067V)`, `2(-)=/SPK_OUT (0V)`. | **PASS** *(Raw-file + SPICE verified)* |
| **4. `VR_vol (WH148)`** | Shaft overhangs South edge; facing shaft from outside, CW moves wiper Pin 1 (`GND`) -> Pin 3 (`IN_MIX`) = louder | `Potentiometer_WH148_Horizontal` at `(121.5, 117.5)` rot `90°`: shaft points South past `y=125.0` edge (`y=121.3..136.3`). Pad 1 `(121.5, 117.5)`=`GND` (West = Left when facing shaft from South with components up), Pad 2 `(126.5, 117.5)`=`/VIN_AC`, Pad 3 `(131.5, 117.5)`=`/IN_MIX` (East = Right). Turning shaft CW sweeps wiper Left->Right (`GND -> IN_MIX`) = louder. | **PASS** *(Raw-file + geometry verified)* |
| **5. `VR1 (3296W/Y)`** | Pin 1 (`CCW`)=`/NX`, Pin 2+3=`/NY` // `R_vr_lim (10R)`, BOTH `"2"` pads shorted in copper, CCW=`0Ω` | `Potentiometer_3296W_3296Y_Universal` at `(165.5, 78.5)` rot `0°`: Pad 1 `(165.50, 78.50)`=`/NX` (screw/CCW side); inline Pad 2 `(162.96, 78.50)`=`/NY`; staggered Pad 2 `(162.96, 81.04)`=`/NY`; Pad 3 `(160.42, 78.50)`=`/NY`. `F.Cu` `0.5mm` tracks connect `(160.42,78.5)->(162.96,78.5)->(162.96,81.04)`. `R_vr_lim` (`10R`) spans `/NX <-> /NY`. CCW turn drives wiper to Pin 1 (`0Ω` -> `Iq = 28.53 mA`). | **PASS** *(Raw-file verified)* |
| **6. `Q1/Q2/Q3`, thermal/heatsink spacing, `B.Cu GND`, `F.SilkS`** | Exact BJT pin nets, heatsink clearance, `D1/D2` proximity, `Re3/Re4` gap, unbroken `GND` plane, clean `F.SilkS` | `Q1 (PN2222A)`: `1(E)=/E1, 2(B)=/BASE1, 3(C)=/COL1`; `Q2 (TIP41C)`: `1(B)=/BN, 2(C)=+12V, 3(E)=/EN`; `Q3 (TIP42C)`: `1(B)=/BP, 2(C)=GND, 3(E)=/EP`. `Q2`–`Q3` c2c=`25.00mm` with `25×15mm` heatsink boxes facing outward (`y=54.5..69.5` vs `95.0..110.0`, `25.5mm` clear gap). `D1`–`Q2`=`8.73mm` c2c (`3.5mm` Y-gap); `D2`–`Q3`=`4.78mm` c2c (`4.5mm` Y-gap). `Re3`/`Re4` `17.0mm` Y-pitch (`5.0mm` courtyard gap). `B.Cu` `GND` zone: `fill_region_count=1`, `91.7%` fill, `GND` `islands=1`, `gaps=[]`. Post-`#26` `F.SilkS` legible & non-overlapping. | **PASS** *(Raw-file + 3D visual verified)* |

### Connector & Transistor Pinout Tables (All Active / Multi-Pin Parts)

| Ref | Part / `lib_id` | Footprint | Pin Mapping (Raw PCB Pad -> Net) | Status & Basis |
| :--- | :--- | :--- | :--- | :--- |
| `Q1` | `PN2222A` (`Transistor_BJT:PN2222A`) | `TO-92_Inline_Wide` | `1(E)=/E1`, `2(B)=/BASE1`, `3(C)=/COL1` | Raw-file verified; convention-consistent with ON Semi/Fairchild `PN2222A` TO-92 E-B-C *(caution: `P2N2222A` is C-B-E — verify physical part marking!)* |
| `Q2` | `TIP41C` (`Transistor_BJT:TIP41C`) | `TO-220-3_Vertical` | `1(B)=/BN`, `2(C/Tab)=+12V`, `3(E)=/EN` | Raw-file verified; convention-consistent with JEDEC TO-220 NPN B-C-E |
| `Q3` | `TIP42C` (`Transistor_BJT:TIP42C`) | `TO-220-3_Vertical` | `1(B)=/BP`, `2(C/Tab)=GND`, `3(E)=/EP` | Raw-file verified; convention-consistent with JEDEC TO-220 PNP B-C-E |
| `J1` | `DC5525` (`Connector:Barrel_Jack_Switch`) | `amp_custom:BarrelJack_DC005_5.5x2.1mm` | `1=+12V_RAW`, `2=GND`, `3=GND` | Raw-file verified against user-confirmed DC-005 drawing (`PROGRESS.md`) |
| `J2` | `3F07` (`Connector:Conn_01x05_Pin`) | `amp_custom:AudioJack_3.5mm_3F07_THT` | `1=GND`, `2=IN_R`, `3=NC`, `4=NC`, `5=IN_L` | Raw-file verified against `PJ-307/3F07` spec in `PROGRESS.md` |
| `J_CE` | `Mode A/B` (`Connector:Conn_01x03_Pin`) | `PinHeader_1x03_P2.54mm_Vertical` | `1=E1B`, `2=CE_POS`, `3=E1A` | Raw-file verified (`1-2`: Mode A, `2-3`: Mode B) |
| `TB1` | `KF301-2P` (`Screw_Terminal_01x02`) | `TerminalBlock_Phoenix_MKDS-1,5-2-5.08` | `1=SPK_OUT`, `2=GND` | Raw-file verified |
| `VR_vol` | `B10K WH148` (`Device:R_Potentiometer`) | `amp_custom:Potentiometer_WH148_Horizontal` | `1(CCW)=GND`, `2(W)=VIN_AC`, `3(CW)=IN_MIX` | Raw-file verified (matches KiCad `Alps_RK163_Single_Horizontal` pad order) |
| `VR1` | `1k 3296W/Y` (`Device:R_Potentiometer`) | `amp_custom:Potentiometer_3296W_3296Y_Universal` | `1(CCW)=NX`, `2(W, dual)=NY`, `3(CW)=NY` | Raw-file verified (both `"2"` pads shorted in copper to Pad 3) |
| `D_prot` | `1N5819 / 1N4007` (`Device:D`) | `D_DO-41_SOD81_P10.16mm_Horizontal` | `1(K)=+12V`, `2(A)=+12V_RAW` | Raw-file verified |
| `D1`, `D2` | `1N4148` (`Device:D`) | `D_DO-35_SOD27_P7.62mm_Horizontal` | `D1`: `1(K)=NX, 2(A)=BN`; `D2`: `1(K)=BP, 2(A)=NY` | Raw-file verified |
| `LED_PWR` | `RED 3mm` (`Device:LED`) | `LED_D3.0mm` | `1(K)=GND`, `2(A)=Net-(LED_PWR-A)` | Raw-file verified |

*(All 2-pin non-polarized passives, 7 test points `TP1`–`TP7`, and 4 mounting holes `H1`–`H4` were verified for pin-net parity and excluded from pinout ambiguity risk.)*

---

## Signal Analysis Review

### Subcircuits & Filters (`schematic.json`)
- **Input Summing & Volume:** `J2.5 (IN_L)` via `R_mixL (1k)` and `J2.2 (IN_R)` via `R_mixR (1k)` sum into `IN_MIX` (`VR_vol.3`), feeding `Cin (10uF 50V)` into `BASE1`.
- **Class-A Bias & Emitter Degeneration (`VD-DET`):** `R1 (15k)` / `R2 (3.3k)` bias `Q1` base at `+2.002V DC`. Emitter string `Re_min (15R) + Re1 (33R) + Re2 (68R)` (`116Ω` DC) sets `Ic(Q1) = 11.10 mA`, `V(COL1) = 6.784V`. `J_CE` selects `Ce (470uF)` bypass to `E1B` (Mode A) or `E1A` (Mode B).
- **Bias & Bootstrap (`RC-DET`):** `Rb1a (330R)` + `Rb1b (330R)` + `Cboot (100uF)` bootstrap `BN` during positive swings (`V(BBOOT) = +9.364V DC`). `D1` + `D2` + `VR1 // R_vr_lim (10R)` set `V(BN)-V(BP) ≈ 1.373V DC` (`Iq = 28.53 mA` at `VR1=0Ω`, `32.98 mA` at `2Ω`, capped at `58.58 mA` at `VR1=1kΩ`).
- **Zobel Output Network (`RC-DET`):** `R_zob (10R)` + `C_zob (100nF)` across `SPK_OUT -> GND` (`fc = 159.15 kHz`), suppressing inductive voice-coil resonance (`70.8 kHz` peaking eliminated).
- **LED Circuit:** `R_LED (1.2k)` from `+12V` to `LED_PWR` (`I_LED ≈ (12 - 2) / 1.2k = 8.33 mA`, safe for 3mm standard red LED `20mA` max).
- **Decoupling (`DC-DET` / `DO-DET`):** `C_pwr (2200uF)` + `C_dec (100nF)` (`5.32mm` from `Q2`).

### Simulation Verification (`libngspice.so.0` / `ngspice-42`)
Because standalone CLI `ngspice` is not installed (`which ngspice` absent), `simulate_subcircuits.py` was not executed; instead, direct simulation via `/usr/lib/x86_64-linux-gnu/libngspice.so.0` on `Multisim_Sim/amp_classAB_v2_opt.cir` confirmed:
- **DC OP (`VR1 = 2Ω, 27°C`):** `V(VCC)=12.000V`, `V(BASE1)=2.002V`, `V(COL1)=6.784V`, `V(E1)=1.294V`, `V(NX)=6.048V`, `V(NY)=6.036V`, `V(BN)=6.729V`, `V(BP)=5.356V`, `V(BBOOT)=9.364V`, `V(MID)=6.067V`, `V(SPK)=0.000V`, `Iq(Q2)=32.98 mA`, `Ic(Q1)=11.10 mA` (exact match to `results_ngspice_v2.txt`).
- **AC / Transient (`results_ngspice_v2.txt`):** Mode A `Av = 2.75×` (`f_low = 22.3 Hz`, `f_high = 141.6 kHz`, `THD = 1.50% @ 73.4 mW`); Mode B `Av = 7.36×` (`f_low = 31.6 Hz`, `f_high = 141.6 kHz`, `THD = 3.62% @ 126.5 mW`).

### Bus Topology
Not applicable — pure analog audio amplifier (`bus_topology` in `schematic.json` confirms `0` I2C/SPI/UART/CAN digital buses).

---

## Power Analysis

### PDN Impedance (`schematic.json`)
`+12V` rail has `2200.1 µF` total capacitance (`C_pwr` `SRF = 39.18 kHz`, `C_dec` `SRF = 5.81 MHz`), with minimum impedance `0.0991 Ω` at `251.19 kHz` (`0.123 Ω @ 1 kHz`). The analyzer notes `SRF = 5.81 MHz` is the highest resonance; adding `100pF–1nF` MLCC is unnecessary for a `<150 kHz` linear analog audio stage.

### Power Budget & Sleep Current Audit
- `schematic.json` `power_budget` reports only passive/LED loads (`LED_PWR` via `R_LED`, `~8.33 mA` real at `Vf=2V`) because discrete BJTs have no IC power model.
- `sleep_current_audit` flags `8.99 mA` always-on (`R1/R2` `655.7 µA` + `LED_PWR` `8.33 mA`) and `61.90 mA` worst-case resistor pull-ups (`Rc`, `Rb1a`), whereas true idle draw from SPICE is `48.28 mA` (`VR1=0Ω`) to `52.73 mA` (`VR1=2Ω`) plus `~8.3 mA` LED ≈ `~56.6–61.0 mA`.

### Inrush Analysis
No automated `inrush_analysis` block was emitted (no active regulator). At power-on with a `12V` adapter, `C_pwr (2200µF)` + `Cout (1000µF)` + `Ce (470µF)` + `Cboot (100µF)` (`~3.77 mF` total) charge through adapter impedance, `D_prot` (`1N5819` surge `IFSM = 25A` or `1N4007` `IFSM = 30A` — adequate for single `2200µF` cap surge), and `1.5mm` `+12V` copper.

### Voltage Derating
All electrolytic capacitors (`C_pwr`, `Cout`, `Cboot`, `C_c`, `Cin`) are rated **`50V`** (`4.17×` margin over `12V`); `Ce` is rated **`25V`** (`>20×` margin over `1.13V` max emitter DC). `C_dec`/`C_zob` (`100nF`) should be `>= 25V` ceramic/film.

---

## PCB Layout Analysis

### Board Overview
- **Dimensions:** `110.0 × 75.0 mm` (`R=2.0mm` rounded `Edge.Cuts`, area `8250.0 mm²`), 2-layer FR4, `1.6 mm` nominal thickness (`pcb_full.json`), `1oz` (`0.035 mm`) Cu (`gerber_audit.json` stackup).
- **Routing & Connectivity:** `150` track segments (`920.09 mm` total), `23` through-vias (`21× 1.0/0.5mm`, `2× 0.8/0.4mm`), `routing_complete = true`, `unrouted_net_count = 0`, `kicad-cli` DRC = `0` violations / `0` unconnected items / `0` parity errors.

### Footprint Placement & Clearances
- **Edge Mounts & Courtyards:** `J1` (West), `J2` (West), `VR_vol` (South overhang), `TB1` (East), and corner M3 mounting holes `H1`–`H4` (`3.2mm` NPTH at `4mm` inset) are cleanly placed with zero physical collisions.
- **`Re3`/`Re4` Edge Clearance:** Courtyard sits `0.86mm` from East edge (`209.14mm` vs `210.0mm`), while Pad `Re3.2`/`Re4.1` (`207.48mm`, `2.6mm` pad) keeps **`1.22mm` copper-to-edge clearance** (well above the `0.50mm` rule).

### Via, Trace & Current Capacity
- **Power / Speaker Traces:** `+12V` (`0.8–1.5mm`, `1.5mm` main bus), `/+12V_RAW` (`1.0–1.5mm`), `/EN`, `/EP`, `/MID`, `/SPK_OUT` main path (`1.8mm`) easily support `<1.2 A` peak audio current (`1.5mm` `1oz` external trace > `3.5 A` at `ΔT=10°C` per IPC-2221).
- **Via Annular Rings:** `0.20mm` (`0.8/0.4mm`) and `0.25mm` (`1.0/0.5mm`), both exceeding the `0.15mm` minimum DRC rule (`0.4mm` min drill).

### Power & Ground (`B.Cu` Plane)
- `B.Cu` `GND_PLANE_B` is filled (`is_filled: true`), single continuous region (`fill_region_count: 1`, `7362.80 / 8029.44 mm²`, `fill_ratio: 0.917`), `connectivity_graph["GND"]` shows `1` island, `0` gaps, `0` disconnected pads, stitched with `17` `GND` vias (`1.0/0.5mm`). Only `3` short `B.Cu` jumpers exist (`+12V` `3.5mm` & `5.0mm` near `R1`/`Rc`, `/SPK_OUT` `5.0mm` on `TP7` probe tap).

### Visual 3D & Silkscreen Inspection
- Inspected fresh `1600×1200` KiCad raytraced renders after `#26` silkscreen polish:
  - `Screenshot: /home/fuchs/.gemini/antigravity/brain/2ad3cefa-0c7b-4127-a160-c4296352c2e6/pcb_3d_top.png | Clean top silkscreen, isolated Q2/Q3 heatsinks, verified cap polarities`
  - `Screenshot: /home/fuchs/.gemini/antigravity/brain/2ad3cefa-0c7b-4127-a160-c4296352c2e6/pcb_3d_bottom.png | Continuous B.Cu GND plane with 17 stitching vias`
- Confirmed `#21` silkscreen fixes landed cleanly: `VR1 CCW=GIAM Iq` relocated to `(188.0, 73.0)` between `Re3`/`Re4`, duplicate board-level `+`/`-` marks removed around `C_pwr`/`C_c`/`Cout`/`Ce`/`Cboot`/`Cin`, `H1` moved to `(104.0, 57.6)` horizontal clear of `LED_PWR`, and `VR1` Reference nudged to `(170.1, 77.2)` clear of the `CCW` arrow.

---

## Thermal Analysis

- **Automated Tool Status (`analyze_thermal.py`):** **SKIPPED (`thermal_score: null`)** — `analyze_thermal.py` returned `0` findings because `schematic.json` / `pcb_full.json` contain no IC power-dissipation metadata or cached datasheet extraction parameters for discrete BJTs/resistors.
- **Independent SPICE Thermal Assessment (`libngspice.so.0` Mode B peak @ `0.4Vpk`, `P_spk = 381 mW`):**
  - `Q2 (TIP41C)`: `0.195 W` idle -> **`0.436 W`** peak avg (`≤ 0.91 W` theoretical Class-B worst-case at clipping). With `25×15mm` isolated aluminum TO-220 heatsink (`~20–25°C/W` + `RθJC ≈ 1.9°C/W`), `Tj < 55°C` (`150°C` max). Even bare TO-220 (`~62.5°C/W`) stays `< 85°C`.
  - `Q3 (TIP42C)`: `0.200 W` idle -> **`0.402 W`** peak avg (`Tj < 55°C` heatsinked).
  - `Q1 (PN2222A)`: `0.061 W` idle -> `0.040 W` signal avg (`TO-92` `~200°C/W` -> `ΔT ≈ 12°C`, `Tj ≈ 37°C`).
  - `Re3, Re4` (`0.47Ω 5W`): `0.011–0.013 W` avg (`>380×` power rating margin), spaced `5.0mm` courtyard-to-courtyard.
  - `D1, D2` (`1N4148`): placed `3.5mm` / `4.5mm` from `Q2` / `Q3` to track thermal drift (`25°C -> 75°C` `Iq` drift only `+5.5%` in `results_ngspice_v2.txt`).

---

## EMC / Cross-Domain Analysis

- **`cross_analysis.py`:** `0` errors, `0` warnings, `1` info finding (`VS-002`: heuristic `100 MHz` `λ/20 = 73.2mm` via-stitching grid note; `17` GND vias are already well distributed across this `<150 kHz` audio board). `CC-001`, `EG-001`, `XV-001..003`, `NR-001`, `RP-002`, `PS-002` all returned `0` findings.
- **`analyze_emc.py`:** Score `67.0/100` (`27` findings: `18` error, `5` warning, `4` info) — **all `error` findings (`16× GP-001`, `2× IO-001`) are low-frequency THT audio board false positives** (detailed in [False Positives / Reviewer Overrides](#false-positives--reviewer-overrides)). Only `RP-001` on `/SPK_OUT` (`TP7` probe tap via pair at `(196.5, 87.0)/(196.5, 92.0)`) is a real geometric observation, and is electrically benign at audio frequencies.

---

## Gerber Analysis

Ran `analyze_gerbers.py PCB_KiCad/fab/gerbers/` on the post-`#26` re-export (`20:48`):
- **Layer Completeness (`completeness.complete = true`):** All 7 expected layers present (`F.Cu`, `B.Cu`, `F.Mask`, `B.Mask`, `F.SilkS`, `B.SilkS`, `Edge.Cuts`), `missing = []`, `extra = []`, plus `amp_classab_otl-PTH.drl`, `amp_classab_otl-NPTH.drl`, `amp_classab_otl-job.gbrjob`, and both drill-map PDFs.
- **Drill Classification (`126` total holes):**
  - Vias: `23` (`2× 0.4mm`, `21× 0.5mm`).
  - PTH Component Holes: `99` (`43× 0.8mm`, `6× 0.9mm`, `14× 1.0mm`, `10× 1.1mm`, `11× 1.2mm`, `2× 1.3mm` `TB1`, `5× 1.75mm` `J2`, `3× 3.3mm` `J1`).
  - NPTH Holes: `9` (`5× 1.3mm` `J2` positioning pegs + `4× 3.2mm` `H1`–`H4` M3 mounting holes).
- **Trace Widths & Pad Summary:** `0.4mm` min feature (`0.4, 0.5, 0.6, 0.8, 1.0, 1.5, 1.8 mm`), `2` SMD apertures (`JP_PWR`), `46` via apertures, `99` THT holes.
- **Board Dimensions:** `110.15 × 75.15 mm` (`gbrjob` / `Edge.Cuts` `110.0 × 75.0 mm`), matching `pcb_full.json`.
- **Archive & Auxiliary Outputs:** `PCB_KiCad/fab/amp_classab_otl_gerbers.zip` (10 files, `88,549 bytes`), `amp_classab_otl_cpl.csv`, `amp_classab_otl_1to1_print.pdf`. `0` Gerber errors; `2× GR-002` warnings are false positives (explained below).

---

## Quality & Manufacturing

### Assembly Complexity
Low (`score 19/100`; `35` easy THT parts + `1` coarse SMD solder jumper `JP_PWR` `1.0×1.5mm` + mounting/TP pads — ideal for hand soldering).

### Test Coverage
`7/7` functional nodes covered (`TP1=+12V`, `TP2=GND`, `TP3=VIN_AC`, `TP4=COL1`, `TP5=NX`, `TP6=MID`, `TP7=SPK_OUT`). Only `+12V_RAW` has no dedicated TP (accessible directly on `J1.1` / `D_prot.2`).

### BOM Optimization
`12` unique resistor values, `7` unique capacitor values (`16` single-use passive values — expected for an educational discrete Class-A/AB topology; no consolidation needed).

### Sourcing Audit
`37/37` BOM parts (`100%`) carry explicit MPNs; no distributor preference asserted.

### Component Lifecycle Status
Not performed (`LC-007` — `--lifecycle` flag not passed; offline audit without distributor API keys).

### Ordering Notes
2-layer FR4, `1.6 mm` thickness, `1oz` (`0.035 mm`) Cu, green solder mask / white silkscreen (`F.SilkS`), HASL (lead-free or leaded; `copper_finish` set to `"None"` in `.gbrjob` — select standard HASL when ordering), **Standard capability tier** (`0.4mm` min trace, `0.25mm` min clearance, `0.4mm` min drill, `0.20mm` min annular ring), no stencil required (THT + manual solder jumper `JP_PWR`). Note `110 × 75 mm` exceeds `100 × 100 mm` promo pricing tier (`DFM-001`), which is intentional to preserve safe clearances for `5W` resistors, `50V` caps, and isolated `TO-220` heatsinks.

---

## All Issues & Suggestions

| Severity | Rule / Source | Detail |
| :--- | :--- | :--- |
| **WARNING** | `SJ-DET` (`schematic.json`) | `JP_PWR` (`SolderJumper_2_Open`) is open by default; either populate `D_prot` (`1N5819`/`1N4007`) for reverse-polarity protection OR bridge `JP_PWR` with solder before testing. |
| **WARNING** | `DS-002` (`schematic.json`) | No local `datasheets/` PDF directory present (`37/37` parts have MPNs). Verify `Q1` (`PN2222A` E-B-C vs `P2N2222A` C-B-E) physical package pinout before soldering. |
| **WARNING** | `kicad-cli` SPICE export | 22 descriptive refdes names without trailing digits trigger KiCad SPICE annotation warning (non-blocking for PCB fab). |
| **WARNING** | `RP-001` (`emc.json`) | `/SPK_OUT` `TP7` sense tap transitions `F.Cu <-> B.Cu` via two `0.8/0.4mm` vias at `(196.5, 87.0)` / `(196.5, 92.0)` with nearest GND via ~8.5mm away (benign at `<20 kHz`). |
| **SUGGESTION** | `LC-007` (`schematic.json`) | Run `--lifecycle` when connected with API keys if transitioning from student prototype to volume production. |
| **SUGGESTION** | `Potentiometer_WH148_Horizontal` | Uses `${KICAD9_3DMODEL_DIR}` 3D model path so the `WH148` STEP model did not render in KiCad 10's 3D viewer (`F.Fab`/`F.SilkS`/pads/drills are unaffected). |

---

## Positive Findings

1. **Zero ERC, Zero DRC, Zero Gerber Errors:** `kicad-cli` ERC (`0` violations), `kicad-cli` DRC (`0` violations, `0` unconnected items, `0` parity errors), and `analyze_gerbers.py` (`0` errors, `complete: true`) all pass cleanly.
2. **All 6 Hardware Safety Locks Verified:** `J1` (`3.3mm` drills, Pin 2+3 GND), `J2` (`1.75mm` drills, `5× 1.3mm` NPTH pegs, outer Pin 2/5 signal), `Cin` + 5 electrolytic polarities match `ngspice` DC OP, `VR_vol` CW = louder on South edge, `VR1` universal `3296W/Y` with `10Ω` safety shunt + `CCW = 0Ω`, and `Q1/Q2/Q3` pinouts/heatsink isolation.
3. **Unbroken `B.Cu` Ground Plane:** `91.7%` fill ratio (`fill_region_count = 1`), `17` stitching vias, `1` unified `GND` island, and main speaker paths routed `1.8mm` purely on `F.Cu`.
4. **Clear Assembly Documentation & Testability:** `7` labeled test points (`VCC, GND, IN, C1, BIAS, MID, OUT`), explicit `1E 2B 3C` / `B C E` / `E C B` / `B:TO A:SACH` / `VR1 CCW=GIAM Iq` silkscreen, and isolated `25×15mm` heatsink keepouts.

---

## False Positives / Reviewer Overrides

1. **`GP-001` (`emc.json`, `16` errors + `4` warnings):** `analyze_pcb.py` `return_path_continuity` samples every `2.0mm` along `F.Cu` signal traces with `radius_mm = 0.5mm`, crediting via antipads (`_in_via_antipad`) **but not THT component pad antipads**. On short THT-to-THT interconnects (`6.4–17.4mm` like `/E1A`, `/BN`, `/NY`, `/IN_R`, `/E1`), samples land inside THT pad clearance holes in the `B.Cu` `GND` zone, creating false low-coverage metrics despite a verified continuous `91.7%` `B.Cu` ground plane (`pcb_3d_bottom.png`). **Dismissed.**
2. **`CP-002` (`pcb_full.json`, `46` info):** `CopperPresence` checks zone fill directly beneath THT footprint/pad coordinates where KiCad's `B.Cu` zone clears around non-GND THT pads (`1.6–4.8mm` pads + `0.35mm` clearance). Expected behavior on a 2-layer THT board. **Dismissed.**
3. **`PM-002` (`pcb_full.json`, `J2` 3.0mm / `VR_vol` 11.55mm / `J1` 0.1mm overhangs, `Re3`/`Re4` 0.86mm edge):** `J2` barrel and `VR_vol` shaft intentionally overhang the board edge for panel/cable access; `Re3`/`Re4` `0.86mm` refers to `F.CrtYd`, while actual pad copper maintains `1.22mm` (`> 0.50mm` rule) from the East edge. **Dismissed.**
4. **`IO-001` / `IO-002` / `EP-AUD` (`emc.json` & `schematic.json`):** Flags `J1`, `J2`, `J_CE`, `TB1` for lacking ferrite beads / TVS ESD arrays / multiple GND pins. `J_CE` is an internal 3-pin jumper header; `J1/J2/TB1` are low-frequency hobby analog audio/12V connections (`J1` has `2` GND pins + `C_pwr`/`C_dec`). **Downgraded to optional future EMI hardening.**
5. **`RS-001` (`schematic.json`):** Flags `VIN_AC` as an unsourced power rail because its name starts with `VIN_`; `VIN_AC` is an AC-coupled audio signal node (`VR_vol.2 -> Cin.2 -> TP3`). **Dismissed.**
6. **`LD-DET` / `PL-001` (`schematic.json`):** Misattributes `Q2`/`Q3` as driving `LED_PWR` because all three share `+12V`/`GND` rails (`LED_PWR` is driven directly by `+12V` through `R_LED`). **Dismissed.**
7. **`GR-002` (`gerber_audit.json`, `2` warnings):** `F.Cu` (`103.48×66.5mm`) and `Edge.Cuts` (`110.0×75.0mm`) differ in bounding-box size simply because copper traces/pads stay inset from the `110×75mm` board edge; all Gerbers share identical `Original` KiCad coordinates. **Dismissed.**
8. **`TE-001` / `FD-001` / `OR-001` (`pcb_full.json`):** `TE-001` flags `5/24` (`21%`) net coverage because internal resistor junctions (`E1`, `BN`, `BP`, `ZOB`) need no dedicated test points (all 7 bring-up nodes have TPs); `FD-001` is N/A for hand-soldered THT assembly (`JP_PWR` is a manual solder bridge); `OR-001` reflects intentional radial/Block-4 component placement. **Dismissed.**

---

## Not Performed / Review Limits

- **Datasheet PDF Extraction (`DS-002`):** No `datasheets/` directory or cached JSON extractions exist in the workspace; pinout checks are raw-file and JEDEC/industry-convention verified rather than PDF-datasheet verified.
- **Automated Thermal Tool (`analyze_thermal.py`):** Skipped (`thermal_score: null`) due to absent datasheet extraction / power metadata; replaced by independent `libngspice.so.0` transient dissipation analysis above.
- **Automated `spice` Skill Runner (`simulate_subcircuits.py`):** Not run because standalone `ngspice` CLI binary is absent; verified directly via `libngspice.so.0` (`ngspice-42`) against `Multisim_Sim/amp_classAB_v2_opt.cir`.
- **Component Lifecycle Audit (`LC-007`):** Not performed (`--lifecycle` omitted; offline review without distributor API credentials).
- **Prior Review Delta:** No prior PCB design-review report existed in the project; in-session silkscreen revisions (`#25 -> #26 -> #27`) were re-verified end-to-end.

---

## Final Verdict / Readiness Statement

**READY FOR PROTOTYPE FABRICATION (CONDITIONAL ON ASSEMBLY CHECKS):**  
`amp_classab_otl` passes all KiCad 10 ERC (`0`), DRC (`0`), schematic-PCB parity (`49/49`), 6 hardware safety locks, continuous `B.Cu` ground plane verification, and Gerber/Excellon manufacturing completeness checks (`0` errors). The Gerber archive [`amp_classab_otl_gerbers.zip`](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/fab/amp_classab_otl_gerbers.zip) is ready for 2-layer `1.6mm` `1oz` FR4 fabrication. During hand assembly, confirm `Q1` is genuine `PN2222A` (`E-B-C`), populate `D_prot` (or bridge `JP_PWR`), and set `VR1` full `CCW` (`0Ω`) prior to first power-on.
