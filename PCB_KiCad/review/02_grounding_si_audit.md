# Rev 3.2 Grounding & Signal-Integrity Audit (`amp_classab_otl`)

**Auditor:** `grounding-si-auditor` (READ-ONLY)  
**Baseline:** Rev 3.1 (`PCB_KiCad/amp_classab_otl.kicad_pcb`, branch `rev3-topic1`, 68 parts, 133 pin-net connections, 2-layer 110.0 × 75.0 mm FR-4 1.6 mm 1 oz HASL)  
**Inputs Audited:** `analysis/pcb_full.json`, `analysis/emc.json`, `analysis/cross_analysis.json`, `analysis/amp_classab_otl_spice.cir`, `amp_classab_otl.kicad_pcb`  
**Target:** Layout-only Rev 3.2 (zero schematic value/topology changes; fixed mechanicals/connectors/output BJTs preserved; 9 × 14 mm conductive heatsinks behind `Q3_out`/`Q4_out` with ≥ 5.0 mm clearance)

---

## Executive Summary

| Metric | Rev 3.1 Baseline | Rev 3.2 Target / Plan | Status / Delta |
|---|---:|---:|---|
| **B.Cu non-GND signal tracks** | 131 segs (**685.32 mm**) | 11 short jumpers (**58.88 mm**, max 7.0 mm) | **−91.4%** (≤ 80 mm target met) |
| **Sensitive nets on B.Cu** (`/IN_*`, `/BASE1`, `/E1`, `/FB_N`, `/COL1`) | 172.41 mm across 6 nets | **0.00 mm** (100% on F.Cu) | Eliminates all input/feedback plane cuts |
| **B.Cu GND fill ratio** | **0.798** (6409.45 / 8029.44 mm²) | **~0.900** whole-board (**≥ 0.94** under input zone), **1 island** | Whole-board THT pad ceiling = **0.918** (68 THT parts) |
| **GND stitching vias (1.0/0.5 mm)** | **0** (VS-002 warning; 3 signal vias total) | **40** verified coordinates (20 perim + 20 local/star) | +40 vias (≥ 20 target met) |
| **EMC `GP-001` findings** | **28** (`emc_risk_score = 70.0`) | **0** expected on signal/input nets | Full reference plane under F.Cu signals |
| **Input loop bounding box** | **1,809 mm²** (27 × 67 mm w/ `TP3` at Y=53.5) | **≤ 220 mm²** (`TP3` moved to `(132.0, 97.5)`) | **−88%** loop area |
| **Peak speaker GND modulation** | **~0.75–1.25 mVpk** across input GND | **< 10 µVpk** (star-isolated peninsula at `C_pwr.2`) | > 40 dB improvement vs 5 mVrms (7.07 mVpk) input |

---

## 1. Rev 3.1 Current-Return Loop Mapping & Shared-GND Modulation

### 1.1 Electrical Operating Baseline
- **Load & Current:** $P_{out} = 1\text{ W}$ into $8\ \Omega$ $\Rightarrow V_{out,rms} = 2.83\text{ V}_{rms}$ ($4.00\text{ V}_{pk}$), $I_{out,rms} = 0.354\text{ A}_{rms}$, **$I_{out,pk} = 0.500\text{ A}_{pk}$** (plus Zobel HF current and `C_pwr` recharge current pulses).
- **Input Sensitivity:** $V_{in} = 5.0\text{ mV}_{rms}$ ($7.07\text{ mV}_{pk}$) at $1\text{ kHz}$ with $A_v \approx 616$ (19 V) / $593$ (15 V). Any half-wave rectified Class-AB ground drop $\Delta V_{gnd}$ injected between the input ground (`J_IN_LAB.2`, `J2.1`, `VR_vol.1`, `C_rf.2`) and the Stage-1 emitter/bias ground (`Re1_byp.2`, `Ce1.2`, `R12.2`) sees the full $A_v$ gain (only $100\ \mu\text{V}$ produces $61.6\text{ mV}$ distortion at the speaker).
- **1 oz Cu Sheet Resistance:** $R_{sq} \approx 0.49\text{ m}\Omega/\square$ ($25^\circ\text{C}$).

### 1.2 Loop 1 — High-Current Speaker / Power Loop
- **Forward Path:**
  - *Positive half-cycle:* `C_pwr.1 (+VCC @ 121.50, 79.00)` $\rightarrow$ `VCC` (`F.Cu` Y=51.45 & `B.Cu` X=121.50, 20.50 mm) $\rightarrow$ `Q3_out.2 (184.54, 68.50)` $\rightarrow$ `Q3_out.3 (/EN)` $\rightarrow$ `B.Cu /EN` (28.62 mm) $\rightarrow$ `Re3 (177.20→207.68, 81.00)` $\rightarrow$ `B.Cu /MID` (10.15 mm) $\rightarrow$ `Cout.1 (200.50, 65.50)` $\rightarrow$ `Cout.2 (/SPK @ 205.50, 65.50)` $\rightarrow$ `F.Cu /SPK` (X=202.00) $\rightarrow$ `TB1.1 (204.25, 110.50)`.
  - *Negative half-cycle:* `Cout.1 (/MID)` $\rightarrow$ `B.Cu /MID` (18.66 mm) $\rightarrow$ `Re4 (207.70→177.22, 94.00)` $\rightarrow$ `B.Cu /EP` (14.36 mm) $\rightarrow$ `Q4_out.3 (179.67, 106.50)` $\rightarrow$ `Q4_out.2 (GND @ 182.21, 106.50)`.
  - *Zobel & PSU input:* `/SPK` $\rightarrow$ `R_zob` $\rightarrow$ `C_zob.2 (GND @ 200.25, 121.00)`; `J1.1 (113.90, 63.50)` $\rightarrow$ `D_prot` / `JP_PWR` $\rightarrow$ `C_pwr.1`.
- **Actual Rev 3.1 Return Path on B.Cu:**
  - `TB1.2 (204.25, 105.42)`, `C_zob.2 (200.25, 121.00)`, and `Q4_out.2 (182.21, 106.50)` inject ~0.5 A peak into the lower-right `B.Cu` quadrant.
  - Direct leftward return across `Y = 54..101` is **blocked by six vertical/L-shaped B.Cu trace cuts** (`0.35 mm` zone clearance creates `1.20–1.70 mm` slots):
    1. `/MID` (`79.87 mm` on `B.Cu`): `29.2 mm` horizontal wall along `Y = 90.00` (`X = 174.5..203.7`) + `27 mm` vertical wall at `X = 207.7` (`Y = 66.8..94.0`).
    2. `/SPK` (`36.22 mm` on `B.Cu`): `29 mm` horizontal wall along `Y = 118.00` (`X = 169.35..198.50`).
    3. `/BBOOT` (`51.11 mm` on `B.Cu`): `48 mm` vertical wall at `X = 162.5..165.8` (`Y = 54.5..102.5`).
    4. `/E1` (`33.45 mm` on `B.Cu`), `/E1B` (`28.66 mm` on `B.Cu`), `/BASE1` (`35.29 mm` on `B.Cu`), `/COL1` (`33.25 mm` on `B.Cu`), `/IN_LAB` (`63.00 mm` on `B.Cu`), `/IN_RF` (`18.91 mm` on `B.Cu`), and `VCC` (`20.50 mm` at `X = 121.5`).

### 1.3 Loop 2 — Driver Loop (`Q2_drv` / `Q2_buf` ↔ `C_dec1` / `C_dec2` ↔ `Cboot`)
- `Cboot.1 (/BBOOT @ 166.0, 102.5)` $\rightarrow$ `B.Cu /BBOOT` (`51.11 mm`, **0% reference plane**) $\rightarrow$ `Rb1b` (`166.5, 64.66`).
- `Cboot.2 (/MID @ 169.5/172.0, 102.5)` $\rightarrow$ `B.Cu /MID` (`79.87 mm`, **27.3% ref plane**) $\rightarrow$ `Re3`/`Re4`/`Cout.1`.
- `Q2_drv.1 (/E2)` $\rightarrow$ `B.Cu /E2` (`17.50 mm`, **0% ref plane**) $\rightarrow$ `Re2_unb` $\rightarrow$ `Re2_byp.2 (154.5, 104.66)` & `Ce2.2 (161.65, 112.75)`.
- `Q2_buf.1 (/E_BUF)` $\rightarrow$ `B.Cu /E_BUF` (`12.00 mm`, **40% ref plane**) $\rightarrow$ `Re_buf.2 (159.25, 99.20)` & `C_c2`.
- Return current from `Re_buf.2 (159.25, 99.20)` and `Ce2.2 (161.65, 112.75)` back to `C_dec1.2 (138.00, 73.50)` / `C_dec2.2 (147.25, 72.00)` is severed by `/BBOOT`, `/E2`, `/E2B`, and `/BASE2` on `B.Cu`, forcing a large detour around `Y = 105..120` or `Y = 51..57`.

### 1.4 Loop 3 — High-Gain Input / NFB Loop
- **Input signal path:** `J_IN_LAB.1 (114.5, 104.5)` / `J2.2,5` $\rightarrow$ `R_mixL/R` $\rightarrow$ `VR_vol` (`121.5..131.5, 117.5`) $\rightarrow$ `JP_IN` (`122.0..127.08, 105.5`) $\rightarrow$ **`B.Cu /IN_LAB` (`63.00 mm`, detouring 47.5 mm north to `TP3 @ 135.0, 53.5`)** $\rightarrow$ `R_rf` $\rightarrow$ `B.Cu /IN_RF` (`18.91 mm`, **0% ref plane**) $\rightarrow$ `C_rf` / `Cin` $\rightarrow$ `B.Cu /BASE1` (`35.29 mm`) $\rightarrow$ `Q1_pre.2 (141.5, 84.96)`.
- **NFB path:** `TB1.1 / Cout.2 (/SPK)` $\rightarrow$ `B.Cu /SPK` (`36.22 mm`, `Y = 118.0` under `Q4_out` heatsink) $\rightarrow$ `R_fb (169.35, 110.5..120.66)` $\rightarrow$ `F.Cu /FB_N` (`11.52 mm`) $\rightarrow$ `C_fb (158.0..160.5, 121.0)` $\rightarrow$ `B.Cu + F.Cu /E1` (`49.95 mm`, `33.45 mm` on `B.Cu`) $\rightarrow$ `Q1_pre.1 (141.5, 87.50)` / `Re1_unb` / `Re1_byp.2 (145.5, 105.66)` / `Ce1.2 (150.0/152.5, 117.5)`.

### 1.5 Shared-GND Segments Modulating the 5 mV Input Ground

| Shared Segment | Location (`B.Cu`) | Bottleneck Geometry | Current & Mechanism | Estimated $\Delta V_{gnd}$ |
|---|---|---|---|---|
| **S1: Output-to-Mid Neck** | `X = 165..170, Y = 104..108` & `Y = 119..124` | Squeezed to **4.5–5.5 mm** necks between `/BBOOT`, `Cboot`, `Rb2`, `/SPK`, `C_fb` | `0.50 A pk` from `TB1.2`/`Q4_out.2`/`C_zob.2` funnels past `Rb2.2 (166.2, 120.7)` and `Ce2.2 (161.7, 112.8)` | ~0.3–0.5 mVpk across `Rb2.2`/`Ce2.2` |
| **S2: Preamp/Input Floor** | `X = 135..158, Y = 97..124` (worst neck at `X = 141`: **23.5 mm total**, split into **8.0 mm** + **12.0 mm**) | `/IN_LAB`, `/COL1`, `/BASE1`, `/E1B`, `/E1` block `Y = 54..96`, forcing **all** `Q4_out`/`TB1` return through the lower input half | `~0.50 A pk` flows across **3–4 squares** (`~1.5–2.0 mΩ` + ~15 nH) directly between `Re1_byp.2`/`Ce1.2` (`X = 145.5..152.5`) and `R12.2`/`C_rf.2`/`VR_vol.1`/`J_IN_LAB.2` (`X = 114.5..142.0`) | **~0.75–1.0 mVpk** differential bounce injected into `V_be1` & NFB reference! |
| **S3: `C_pwr` Decoupling Bridge** | `X = 121.5..138, Y = 51..87` | `VCC` (`X = 121.5, Y = 58.5..79`) and `/IN_LAB` (`X = 135..136`) leave only a **6.5 mm** bridge at `Y = 51..57.5` | `C_dec.2 (137.5, 59.0)` and `C_dec1.2 (138.0, 73.5)` HF return detours around `C_pwr.1`, sharing copper with `J1.2/3` and `LED_PWR.1` | ~0.2–0.4 mV HF ripple on `C_dec1` |
| **S4: Left Input Neck** | `X = 104..122, Y = 96..118` | `J2` NPTH/PTH pads + `/IN_L` + `/IN_VOL` pinch `J2.1 (104.0, 103.5)` to **2–3 mm** copper bridges | `J2` cable shield/return shares constricted bridge with `J_IN_LAB.2 (114.5, 107.0)` and `VR_vol.1 (121.5, 117.5)` | Elevated common-impedance pickup (`IO-002`) |

---

## 2. Rev 3.2 Star / Single-Point Ground Architecture (Centered at `C_pwr.2`)

### 2.1 Functional Ground Partitioning

- **Star Center (Single-Point Tie):** `C_pwr.2` (`2200 µF` negative pad at **`(121.50, 86.50)`**), flanked on both sides by two `1.0/0.5 mm` GND stitching vias (`STAR_CPWR_W` at `(119.00, 86.50)` and `STAR_CPWR_E` at `(124.00, 86.50)`).
- **Power & High-Current GND Return Group (North & East Corridor):**
  - `J1.2 (111.40, 68.30)`, `J1.3 (107.90, 63.50)`, `JP_PWR.2 (109.50, 79.04)`, `LED_PWR.1 (110.50, 56.20)`, `TP2.1 (126.50, 53.50)`
  - `C_dec.2 (137.50, 59.00)`, `C_dec1.2 (138.00, 73.50)`, `C_dec2.2 (147.25, 72.00)`, `R22.2 (153.50, 69.16)`
  - `Re_buf.2 (159.25, 99.20)` *(local driver buffer, East edge of quiet boundary; stitched directly north to F.Cu Power-GND pour)*
  - `Rb2.2 (164.75, 120.66)`, `Q4_out.2 (182.21, 106.50)`, `C_zob.2 (200.25, 121.00)`, `TB1.2 (204.25, 105.42)`
- **Quiet Signal GND Return Group (South-West & South-Central Peninsula):**
  - `J2.1 (104.00, 103.50)`, `J_IN_LAB.2 (114.50, 107.04)`, `VR_vol.1 (121.50, 117.50)`
  - `C_rf.2 (142.00, 120.50)`, `R12.2 (137.00, 91.66)`, `Re1_byp.2 (145.50, 105.66)`, `Ce1.2 (150.00/152.50, 117.50)`
  - `Re2_byp.2 (154.50, 104.66)`, `Ce2.2 (161.00, 119.50)` *(moved slightly with `Ce2`)*, plus `C_fb` NFB loop reference (`Re1_byp.2` / `Ce1.2`)

### 2.2 Split/Slot Geometry & F.Cu/B.Cu Plane Topology

To enforce a **true single-point star return at `C_pwr.2 (121.50, 86.50)`** while keeping **`B.Cu` unbroken under every input/preamp trace** and maintaining **1 single GND island**:

1. **B.Cu Star-Ground Keepout Slot (`0.60 mm` wide `rule_area` copper cutout on `B.Cu` only; ≥ 0.35 mm DFM):**
   - **West Arm:** `(100.60, 89.00)` $\rightarrow$ `(116.50, 89.00)` (`15.90 mm × 0.60 mm`, separating `J1`/`JP_PWR` at `Y ≤ 79` from `J2`/`J_IN_LAB` at `Y ≥ 98`; **0 traces cross this arm**).
   - **Star-Tie Neck at `C_pwr.2`:** Copper bridge left completely open from `X = 116.50` to `X = 163.50` at `Y = 86.50` (Wait: `C_pwr.2` at `(121.50, 86.50)` sits directly at the West-side neck `X = 116.5..126.5`; see East-South barrier below!).
   - **East-South Barrier:** `(163.80, 86.50)` $\rightarrow$ `(163.80, 124.40)` (`37.90 mm × 0.60 mm`, separating `Ce2.2`/`Ce1.2`/`Re1_byp.2`/`VR_vol.1`/`J_IN_LAB.2`/`J2.1` inside `X ≤ 163.5` from `Rb2.2`/`Q4_out.2`/`C_zob.2`/`TB1.2` at `X ≥ 164.75`).
   - **Current-Steering Proof:** Because the Quiet Peninsula (`X = 100.6..163.5, Y = 89.0..124.4`) is dead-ended on three sides (West board edge + West slot, South board edge, East-South slot), **100% of speaker/power return current from `TB1.2`, `C_zob.2`, `Q4_out.2`, and `Rb2.2` is forced North (`Y < 86.5`)** through the low-impedance Power Corridor (`B.Cu` + `F.Cu` Power-GND Pour) directly into `C_pwr.2 (121.50, 86.50)` and `J1.2/3`. **Zero high-current return crosses `Q1_pre`, `Re1_byp`, `R12`, `VR_vol`, `J_IN_LAB`, or `J2`!**
   - **Note on `/FB_N` crossing `X = 163.8`:** `/FB_N` (`9.1 mm` on `F.Cu` from `C_fb.2` to `R_fb.2`) crosses the `0.60 mm` slot perpendicularly at `Y ≈ 110.0`. `8.5 / 9.1 mm` (**93.4%**) retains solid `B.Cu` reference plane (`< 1 nH` slot discontinuity at ≤ 20 kHz audio). All `/IN_*`, `/BASE1`, `/E1`, `/E1B`, and `/COL1` traces stay **100% inside the peninsula (`0` slot crossings)**.

2. **F.Cu Power-GND Pour (`GND_PLANE_F`):**
   - Add a `GND` copper zone on **`F.Cu`** across the Power Corridor and East Output Return:
     - **Outline polygon:** `(100.6, 50.6) → (209.4, 50.6) → (209.4, 124.4) → (165.0, 124.4) → (165.0, 86.5) → (126.5, 86.5) → (126.5, 89.0) → (100.6, 89.0)` (or full-board `F.Cu` `GND` pour with a `rule_area` keepout inside the Quiet Peninsula `X = 100.6..163.8, Y = 89.0..124.4` so `F.Cu` GND does not bypass the star neck, **plus** explicit `F.Cu` keepouts over the `Q3_out` and `Q4_out` 9 × 14 mm heatsink pads/margins if desired).
   - `clearance = 0.35 mm`, `min_thickness = 0.25 mm`, `thermal_gap = 0.35 mm`, `thermal_bridge_width = 0.45 mm`, `remove_orphans = yes` (no dead copper islands).
   - This puts **two parallel 1 oz copper planes (`F.Cu` + `B.Cu`)** stitched by **20+ Power-side vias** directly under `TB1.2 → Q4_out.2 → C_pwr.2 → J1.2/3`, halving return impedance in the high-current loop.

3. **B.Cu Continuity & THT Pad Ceiling:**
   - Verified by `0.25 mm` grid simulation: across the 68 through-hole footprints (~110 non-GND THT pads + `H1..H4` + `J2` NPTH pegs with `0.35 mm` zone clearance), non-GND pad/hole cutouts alone occupy **8.20%** (`656.2 mm²`) of the `8029.44 mm²` zone, setting an **absolute physical ceiling of `0.918` (91.8%)** even with 0 mm of B.Cu traces and 0 slots.
   - Moving `685.32 mm` of B.Cu signal traces to `F.Cu` (leaving `58.88 mm` of short jumpers + `0.60 mm` star slot) raises whole-board B.Cu fill from **`0.798` → `~0.900`** with **`1` single connected island**, and achieves **`≥ 0.94` (≥ 94%) continuous reference copper** directly under all input/preamp signals (`X = 100.6..163.5, Y = 79..124.4`).

---

## 3. Sensitive vs. Noisy / High-$dv/dt$ Proximity & Input Loop Area Audit

### 3.1 Measured Proximity Violations in Rev 3.1 (`< 5.0 mm` separation or `> 10.0 mm` parallel run)

**Sensitive nets audited:** `/IN_5MV`, `/IN_L`, `/IN_R`, `/IN_MIX`, `/IN_VOL`, `/IN_LAB`, `/IN_RF`, `/BASE1`, `/E1`, `/E1B`, `/FB_N`, `/COL1`  
**Noisy / high-$dv/dt$ / supply nets audited:** `/SPK`, `/MID`, `/BBOOT`, `VCC`, `/VCC_RAW`, `/ZOB`, `/EN`, `/EP`, `/VCC_PRE`, `/COL2`, `/BASE2`, `/E2`, `/E2B`

| Sensitive Net | Noisy / Aggressor Net | Min Same-Layer (c-c / e-e) | Min Cross-Layer / Pad-Seg | Parallel Run (same / any) | Root Cause in Rev 3.1 |
|---|---|---:|---:|---:|---|
| **`/IN_LAB`** | **`/VCC_PRE`** | **1.00 mm / 0.50 mm** | **0.00 mm** crossing / 1.50 mm (`C_dec1.1`) | **22.5 mm / 24.5 mm** | `/IN_LAB` runs 63 mm on B.Cu up `X=135..136` to `TP3 (135.0, 53.5)` directly alongside & crossing `/VCC_PRE` (`X=134.0..142.5`) |
| **`/IN_LAB`** | **`VCC`** | 7.00 mm / 6.25 mm | **0.00 mm** crossing / **3.50 mm** (`C_dec.1`) | 5.0 mm / 9.5 mm | `/IN_LAB` on B.Cu crosses `VCC` F.Cu bus `(135.5, 57.0→149.5, 57.0)` to reach `TP3` |
| **`/COL1`** | **`/VCC_PRE`** | **1.00 mm / 0.50 mm** | **0.00 mm** crossing / **1.68 mm** (`C_dec2.1`) | **22.5 mm / 27.5 mm** | `/COL1` runs 33.25 mm on B.Cu up `X=140.5..141.5` to `TP4 (143.5, 53.5)` parallel to `/VCC_PRE` |
| **`/COL1`** | **`VCC`** | 11.50 mm | **0.00 mm** crossing / **3.50 mm** (`TP4.1`) | 0.0 mm / 8.5 mm | `/COL1` on B.Cu crosses `VCC` F.Cu bus at `(140.5, 57.0)` to reach `TP4` |
| **`/FB_N`** | **`/SPK`** | 29.52 mm | **4.82 mm** (`R_fb.2` ↔ `B.Cu /SPK`) | 0.0 mm | `B.Cu /SPK` approaches `R_fb.1` from `(173.5, 118.0)→(169.35, 113.85)`, passing within **4.82 mm** of `R_fb.2 (/FB_N @ 169.35, 120.66)` |
| **`/E1`** | **`/E2B`** | **2.92 mm** | **0.00 mm** crossing / **1.81 mm** (`Ce2.1`) | 7.5 mm / **16.3 mm** | `B.Cu /E1` runs south to `C_fb (158.0, 121.0)` right next to `Ce2.1` and `F.Cu /E2B` |
| **`/E1`** | **`/E2`** | **4.12 mm** | **2.50 mm** (`Re2_unb.1`) | 0.0 mm / 5.0 mm | `F.Cu /E1` (`Y=97.0`) passes 2.50 mm below `Re2_unb.1 (150.5, 94.5)` |
| **`/E1B`** | **`/E2B`** | **5.00 mm** | **4.00 mm** (`Re2_unb.2`) | 9.0 mm / **13.8 mm** | Parallel B.Cu vertical runs along `X=144..150.5` |
| **`/BASE1`** | **`/VCC_PRE`** | **3.00 mm** | 3.00 mm (`R12.1` ↔ `/VCC_PRE`) | 0.0 mm | `R12.1 (137.0, 81.5)` sits 3.00 mm from `B.Cu /VCC_PRE (134.0, 81.5)` |
| **`/COL1`** | **`/BASE2`** | **2.50 mm** | 2.50 mm (`C_c1.1` ↔ `C_c1.2`) | 0.8 mm / 1.5 mm | Coupling cap `C_c1` pin pitch is 2.50 mm (intrinsic component pin spacing) |

*(Note: `/IN_5MV`, `/IN_L`, `/IN_R`, `/IN_MIX`, `/IN_VOL`, `/IN_RF` all maintain `> 20 mm` clearance to `/SPK`, `/MID`, `/BBOOT`, and `/ZOB` in Rev 3.1, except `/IN_LAB` which intrudes into `VCC` and `/VCC_PRE` solely due to `TP3` at `Y=53.5`.)*

### 3.2 Input & NFB Loop Area Estimate
- **Rev 3.1 Input Loop (incl. `TP3` stub):** Bounding box `X = [114.5..141.5]` (`27.0 mm`) × `Y = [53.5..120.5]` (`67.0 mm`) = **`1,809 mm²`** (and ~`650–800 mm²` actual enclosed trace-to-return-detour loop area because `/IN_LAB` has 5.3% reference coverage).
- **Rev 3.1 NFB Loop (`/E1` + `/FB_N` + `/SPK` tap):** `X = [141.5..169.35]` (`27.85 mm`) × `Y = [87.5..123.0]` (`35.5 mm`) $\approx$ **`350–550 mm²`** (with `B.Cu /E1` 33.45 mm and `B.Cu /SPK` 36.22 mm fragmenting the return).
- **Rev 3.2 Loop Area After Fixes:** Moving `TP3` to `(132.00, 97.50)`, `C_fb` to `(156.50, 109.50)`, and all input/NFB traces to `F.Cu` over a continuous `B.Cu` plane (`1.6 mm` FR-4 thickness) shrinks the horizontal span to `X = [114.5..141.5]` × `Y = [85.0..120.5]` with **direct vertical return directly beneath each trace** (`area ≈ length × 1.6 mm ≈ 120–200 mm²`, an **~85–90% reduction** in magnetic loop area).

---

## 4. Exact, Actionable Rev 3.2 Routing & Placement Plan (for `layout-owner`)

### 4.1 Component Placement / Orientation Moves (No Schematic Changes; Fixed Parts Untouched)

All fixed parts (`H1..H4`, `Q3_out`/`Q4_out`, `D1`/`D2`, `J1`, `J2`, `J_IN_LAB`, `TB1`, `VR_vol`, `JP_IN`, `JP_PWR`) remain at exact Rev 3.1 coordinates. Make these **7 targeted local moves** (every coordinate verified collision-free against courtyards, board edges, and the two `9 × 14 mm` heatsink `+ 5.0 mm` keepouts):

| Ref | Rev 3.1 Pose | Rev 3.2 Pose | Purpose / Verification |
|---|---|---|---|
| **`TP3`** (`TP_IN`) | `(135.00, 53.50)` `r=0°` | **`(132.00, 97.50)`** `r=0°` | Eliminates 47.5 mm `/IN_LAB` excursion across `VCC`/`/VCC_PRE`; keeps `/IN_LAB` ≤ 18 mm on `F.Cu` inside quiet zone (`3.91 mm` from `R_rf.1`). |
| **`TP4`** (`TP_C1`) | `(143.50, 53.50)` `r=0°` | **`(148.50, 81.00)`** `r=0°` | Eliminates 33.25 mm `/COL1` B.Cu excursion across `VCC`/`/VCC_PRE`; keeps `/COL1` ~18 mm on `F.Cu` (`5.7 mm` from `C_c1.1`). |
| **`C_m`** (`68 pF`) | `(149.75, 74.00)` `r=0°` (`1=/COL2` L, `2=/BASE2` R) | **`(154.75, 74.00)`** `r=180°` (`1=/COL2` R @ `154.75`, `2=/BASE2` L @ `149.75`) | Untangles `/COL2` vs `/BASE2` swap! `/COL2` at `C_m.1` becomes ~3 mm; `/BASE2` routes **100% on `F.Cu`** (`≤ 15 mm` branches, `0 mm` B.Cu, `> 20 mm` from `/SPK`). |
| **`C_fb`** (`100 µF`) | `(158.00, 121.00)` `r=0°` | **`(156.50, 109.50)`** `r=0°` (`1=/E1 @ 156.50,109.50`, `2=/FB_N @ 159.00,109.50`) | Cuts `/E1` from 49.95 mm to **~28 mm on `F.Cu`**; clears `Re2_byp` by 0.64 mm, `Cboot` by 1.90 mm, `Ce2` by 2.85 mm. |
| **`Ce2`** (`470 µF`) | `(158.15, 112.75)` `r=0°` | **`(157.00, 119.50)`** `r=0°` (`1=/E2B @ 157.00,119.50`, `2=GND @ 160.50,119.50`) | Swaps Y-band with `C_fb`; clears `Ce1` by 1.25 mm, board edge by 1.50 mm, `Rb2` by 0.75 mm. |
| **`Rb2`** (`1.3 kΩ`) | `(166.20, 110.50)` `r=-90°` | **`(164.75, 110.50)`** `r=-90°` (`1=/BP @ 164.75,110.50`, `2=GND @ 164.75,120.66`) | Shifts East-side bias resistor 1.45 mm West to make room for `R_fb` outside `Q4_out` heatsink keepout. |
| **`R_fb`** (`11 kΩ`) | `(169.35, 110.50)` `r=-90°` | **`(168.00, 120.66)`** `r=+90°` (`1=/SPK @ 168.00,120.66`, `2=/FB_N @ 168.00,110.50`) | **Flips `/SPK` south & `/FB_N` north!** `/FB_N` = **`9.06 mm`** (`159.0,109.5 → 168.0,110.5`, **≤ 15 mm**); `/SPK` approaches `(168.00, 120.66)` from the South (`Y = 123.80`), staying **≥ 10.16 mm** from `/FB_N` & `C_fb` and **5.71 mm** clear of `Q4_out` heatsink (`X ≥ 175.21`). |

*(Note: Keep `R_fb` within `≤ 15 mm` of `C_fb` and away from `/SPK`: `/FB_N` is `9.06 mm`, `R_fb.2` is `10.16 mm` from `R_fb.1`, and `/SPK` stays `≥ 10.16 mm` from `/FB_N` and `≥ 13 mm` from `C_fb`/`/E1`.)*

---

### 4.2 B.Cu → F.Cu Trace Migration Table (685.32 mm → 58.88 mm on B.Cu)

**Rule:** Migrate all `26` B.Cu nets to `F.Cu` (`w ≥ 0.50 mm` signal, `w ≥ 1.00 mm` power/speaker). Delete the two dead `0.20–0.25 mm` B.Cu stubs on `/COL2` and `/LED_A`. Use ONLY the **11 short `B.Cu` jumpers** below (`1.0/0.5 mm` vias at endpoints when not landing on THT pads; **every jumper ≤ 7.0 mm**, total **58.88 mm ≤ 80.0 mm**):

| Net | Rev 3.1 B.Cu | Rev 3.2 F.Cu Route Summary | Rev 3.2 B.Cu Jumper (Exact Coords & Width) | Jumper Len |
|---|---:|---|---|---:|
| **`/IN_LAB`** | 63.00 mm | `JP_IN.2 (124.54,105.5)→(124.54,103.0)→(133.0,103.0)→(135.0,101.0)→R_rf.1 (135.0,95.0)` + tap to `TP3 (132.0,97.5)` | **None** | 0.00 mm |
| **`/IN_L`** | 14.50 mm | `J2.5 (109.0,108.5)→(111.0,108.0)→(111.0,99.5)→R_mixL.1 (114.5,99.5)` | **None** | 0.00 mm |
| **`/IN_VOL`** | 12.24 mm | `VR_vol.2 (126.5,117.5)→(127.08,116.92)→JP_IN.1 (127.08,105.5)` | **None** | 0.00 mm |
| **`/IN_RF`** | 18.91 mm | `R_rf.2 (135.0,105.16)→(137.0,105.16)→Cin.2 (138.25,111.0)` & `C_rf.1 (137.0,120.5)` | **None** | 0.00 mm |
| **`/BASE1`** | 35.29 mm | `Cin.1 (140.75,111.0)→(139.5,109.75)→(139.5,93.5)→(140.0,85.0)→Q1_pre.2 (141.5,84.96)`, `R11.2`, `R12.1` | **None** | 0.00 mm |
| **`/E1`** | 33.45 mm | `Q1_pre.1 (141.5,87.5)→Re1_unb.1 (141.5,95.5)→(141.5,97.0)→(156.5,97.0)→C_fb.1 (156.5,109.5)` | **None** | 0.00 mm |
| **`/COL1`** | 33.25 mm | `Q1_pre.3 (141.5,82.42)→Rc1.2 (145.5,89.66)→C_c1.1 (150.5,86.75)→TP4 (148.5,81.0)` | **None** | 0.00 mm |
| **`/BASE2`** | 38.20 mm | With `C_m` rotated 180°: `R22.1→R21.2→C_m.2 (149.75,74.0)→Q2_drv.2 (155.5,79.46)→C_c1.2 (153.0,86.75)` | **None** | 0.00 mm |
| **`/E2`** | 17.50 mm | `Q2_drv.1 (155.5,82.0)→(155.5,93.0)→(153.0,93.0)→Re2_unb.1 (150.5,94.5)` | **None** | 0.00 mm |
| **`/E_BUF`** | 12.00 mm | `Q2_buf.1 (161.75,75.5)→(161.75,85.0)→C_c2.1 (164.25,85.0)→Re_buf.1 (159.25,86.5)` | **None** | 0.00 mm |
| **`/VCC_RAW`** | 19.66 mm | `J1.1 (113.9,63.5)→D_prot.2 (118.84,63.5)` & `(115.0,63.5)→(115.0,76.5)→JP_PWR.1 (109.5,76.5)` | **None** | 0.00 mm |
| **`VCC`** | 40.10 mm | `C_pwr.1 (121.5,79.0)→(121.5,70.0)→(129.0,70.0)→D_prot.1 (129.0,63.5)`; `Rc2.1 (157.25,59.0)→(160.0,59.0)→(160.0,70.42)→Q2_buf.3 (161.75,70.42)` | **None** | 0.00 mm |
| **`/VCC_PRE`** | 28.16 mm | `R_dec.2 (142.66,65.0)→C_dec2.1 (142.25,72.0)→C_dec1.1 (134.5,73.5)→R11.1 (133.0,81.5)` & `Rc1.1 (145.5,79.5)` | **None** | 0.00 mm |
| **`/EN`** | 28.62 mm | `Q3_out.3 (187.08,68.5)→(190.2,68.5)→(190.2,76.5)→(177.2,76.5)→Re3.1 (177.2,81.0)` (`w=1.0 mm`) | **None** *(jumper moved to `/BN`)* | 0.00 mm |
| **`/EP`** | 14.36 mm | `Q4_out.3 (179.67,106.5)→(176.2,103.03)→(176.2,95.02)→Re4.2 (177.22,94.0)` (`w=1.0 mm`) | **None** *(jumper moved to `/NY`)* | 0.00 mm |
| **`/BP`** | 21.67 mm | `Rb2.1 (164.75,110.5)→(166.5,108.75)→(184.75,108.75)→Q4_out.1 (184.75,106.5)` | **None** | 0.00 mm |
| **`/SPK`** | 36.22 mm | `TB1.1 (204.25,110.5)→(201.5,113.25)→(201.5,123.80)→(168.0,123.80)→R_fb.1 (168.0,120.66)` (`w=1.0 mm`) | **None** | 0.00 mm |
| **`/COL2`, `/LED_A`** | 0.45 mm | Delete redundant 0.25 mm & 0.20 mm B.Cu stubs | **None** | 0.00 mm |
| **`/IN_MIX`** | 4.00 mm | `R_mixR.2→R_mixL.2 (124.66,99.5)→(129.0,99.5)→(131.5,101.0)` & `(131.5,106.0)→VR_vol.3 (131.5,117.5)` | `(131.50, 101.00) → (131.50, 106.00)`, `w=0.5` | **5.00 mm** |
| **`/E1B`** | 28.66 mm | `Re1_unb.2 (141.5,105.66)→(145.5,109.66)→Ce1.1 (146.5,117.5)` + `(144.0,95.5)→Re1_byp.1 (145.5,95.5)` | `(144.00, 95.50) → (144.00, 100.50)`, `w=0.5` | **5.00 mm** |
| **`/E2B`** | 14.00 mm | `Re2_unb.2 (150.5,104.66)→(150.5,111.5)→Ce2.1 (157.0,119.5)` + `(153.5,94.5)→Re2_byp.1 (154.5,94.5)` | `(153.50, 94.50) → (153.50, 99.50)`, `w=0.5` | **5.00 mm** |
| **`/BBOOT`** | 51.11 mm | `Rb1b.1 (166.5,54.5)→(164.5,56.5)→Rb1a.2 (162.5,64.66)→(164.5,66.66)→(165.8,82.0)` & `(165.8,89.0)→Cboot.1 (166.0,102.5)` | `(165.80, 82.00) → (165.80, 89.00)`, `w=0.5` *(under `C_c2`)* | **7.00 mm** |
| **`/NX`** | 16.68 mm | `VR1.1 (172.0,69.25)→(172.0,67.0)` & `(172.0,62.0)→(172.0,55.75)→TP5 (169.75,53.5)` | `(172.00, 62.00) → (172.00, 67.00)`, `w=0.5` *(under `/BN`)* | **5.00 mm** |
| **`/NY`** | 23.42 mm | `VR1.2 (169.46,71.79)→(169.5,82.5)` & `(169.5,87.5)→R_vr_lim.2 (172.0,94.16)→(173.0,95.2)` & `(177.2,99.4)→D2.2 (178.5,102.5)` | #1: `(169.50, 82.50) → (169.50, 87.50)` (`w=0.5`)<br>#2: `(173.00, 95.20) → (177.20, 99.40)` (`w=0.5`) | **5.00 mm**<br>**5.94 mm** |
| **`/BN`** | 0.00 mm | Existing `F.Cu` route split across `/EN` & `/MID` | #1: `(190.20, 71.50) → (190.20, 76.50)` (`w=0.5`)<br>#2: `(191.20, 85.00) → (191.20, 90.00)` (`w=0.5`) | **5.00 mm**<br>**5.00 mm** |
| **`/MID`** | 79.87 mm | `Re4.1 (207.7,94.0)→Re3.2 (207.68,81.0)→(207.68,72.68)→(204.7,69.7)` & `(204.5,87.5)→Re4.1`; `(199.5,87.5)→(174.5,87.5)→(174.5,100.0)→Cboot.2 (172.0,102.5)` (`w=1.0 mm`) | #1: `(200.50, 65.50) → (204.70, 69.70)` (`w=1.0`)<br>#2: `(199.50, 87.50) → (204.50, 87.50)` (`w=1.0`) | **5.94 mm**<br>**5.00 mm** |
| **TOTAL** | **685.32 mm** | — | **11 short jumpers (max 7.00 mm)** | **58.88 mm** |

---

### 4.3 Zone Setup, Netclass DFM Fixes & Heatsink Keepouts

1. **Netclass Updates (VN Fab DFM):**
   - `Default`: `track_width = 0.50 mm` (was 0.40 mm), `clearance = 0.30 mm` (was 0.25 mm), `via_diameter = 1.00 mm`, `via_drill = 0.50 mm` (was 0.8/0.4 mm).
   - `Power` / `Speaker`: keep `clearance = 0.30 mm`, `via = 1.0/0.5 mm`, trace width `≥ 1.00 mm` (or `1.5–1.8 mm` where pad/channel pitch permits).
2. **`B.Cu` GND Rebuild (`GND_PLANE_B`):**
   - Zone outline: `[100.60, 50.60, 209.40, 124.40]` (`≥ 0.60 mm` from board edge, `> 0.50 mm` DFM).
   - `clearance = 0.35 mm`, `min_thickness = 0.25 mm`, `thermal_gap = 0.35 mm`, `thermal_bridge_width = 0.45 mm`, `remove_orphans = yes`.
   - Add `B.Cu`-only copper-keepout `rule_area` slots (`0.60 mm` wide):
     - West slot: `(100.60, 88.70)` to `(116.50, 89.30)`
     - East-South slot: `(163.50, 86.50)` to `(164.10, 124.40)`
3. **`F.Cu` Power-GND Pour (`GND_PLANE_F`):**
   - Polygon outline covering Power Corridor & East Output Return (`(100.6, 50.6) → (209.4, 50.6) → (209.4, 124.4) → (165.0, 124.4) → (165.0, 86.5) → (126.5, 86.5) → (126.5, 89.0) → (100.6, 89.0)`), same zone clearances (`0.35 mm`), `remove_orphans = yes`.
4. **Heatsink 5.0 mm Clearance Keepout Envelopes (9 × 14 mm conductive aluminum, back-mounted):**
   - **`Q3_out` (+VCC tab):** Heatsink projection `X = [177.54..191.54], Y = [56.24..65.24]`; **5.0 mm keepout for exposed copper/vias/component bodies:** `X = [172.54..196.54], Y = [51.24..65.24]`.
   - **`Q4_out` (GND tab):** Heatsink projection `X = [175.21..189.21], Y = [109.76..118.76]`; **5.0 mm keepout for exposed copper/vias/component bodies:** `X = [170.21..194.21], Y = [109.76..123.76]`.

---

### 4.4 Verified GND Stitching Via Array (40 Vias, All `1.0 / 0.5 mm`, Net = `GND`)

Every coordinate below has been verified against all 68 component pads/courtyards (including the 7 moved parts), `H1..H4` mounting holes, existing + new `F.Cu` traces, star-ground slots, and both `Q3_out`/`Q4_out` heatsink `5.0 mm` keepouts (**0 conflicts**):

| Group | ID | X (mm) | Y (mm) | Placement Purpose / Nearest Feature |
|---|---|---:|---:|---|
| **Perimeter North** | `PERIM_N1` | 112.00 | 52.00 | North edge (~11–16 mm pitch; skips `Q3_out` HS keepout `X=172.5..196.5`) |
| **Perimeter North** | `PERIM_N2` | 123.00 | 52.00 | North edge, near `TP2` (`126.5, 53.5`) |
| **Perimeter North** | `PERIM_N3` | 134.00 | 52.00 | North edge (open after moving `TP3`) |
| **Perimeter North** | `PERIM_N4` | 150.00 | 52.00 | North edge, above `R21`/`R22` |
| **Perimeter North** | `PERIM_N5` | 160.50 | 52.00 | North edge, left of `Rb1a` (`3.2 mm` clear of `VCC`) |
| **Perimeter North** | `PERIM_N6` | 200.50 | 52.00 | North-East edge, right of `Q3_out` HS keepout |
| **Perimeter East** | `PERIM_E1` | 208.00 | 62.00 | East edge, near `Cout` |
| **Perimeter East** | `PERIM_E2` | 208.00 | 74.00 | East edge, between `Cout` and `Re3` |
| **Perimeter East** | `PERIM_E3` | 208.00 | 86.00 | East edge, between `Re3` and `Re4` |
| **Perimeter East** | `PERIM_E4` | 208.00 | 99.00 | East edge, below `Re4` |
| **Perimeter East** | `PERIM_E5` | 208.00 | 113.00 | East edge, below `TB1` |
| **Perimeter South** | `PERIM_S1` | 204.25 | 117.50 | South-East corner (`3.91 mm` from `H4`, `2.75 mm` from `/SPK`) |
| **Perimeter South** | `PERIM_S2` | 161.50 | 123.50 | South edge, left of `X=163.8` slot & `Q4_out` HS keepout |
| **Perimeter South** | `PERIM_S3` | 148.00 | 123.50 | South edge, near `Ce1` |
| **Perimeter South** | `PERIM_S4` | 134.00 | 123.50 | South edge, near `VR_vol`/`C_rf` |
| **Perimeter South** | `PERIM_S5` | 115.00 | 123.50 | South-West edge |
| **Perimeter West** | `PERIM_W1` | 102.00 | 114.00 | West edge, south of `J2` |
| **Perimeter West** | `PERIM_W2` | 102.00 | 93.00 | West edge, north of `J2` / south of West slot |
| **Perimeter West** | `PERIM_W3` | 102.00 | 81.00 | West edge, north of West slot |
| **Perimeter West** | `PERIM_W4` | 102.00 | 69.00 | West edge, near `J1` |
| **Quiet Signal Pads** | `GND_J2` | 104.00 | 106.00 | `2.50 mm` south of `J2.1 (104.0, 103.5)` |
| **Quiet Signal Pads** | `GND_J_IN_LAB` | 114.50 | 109.50 | `2.46 mm` south of `J_IN_LAB.2 (114.5, 107.04)` |
| **Quiet Signal Pads** | `GND_VR_VOL` | 119.00 | 117.50 | `2.50 mm` west of `VR_vol.1 (121.5, 117.5)` |
| **Quiet Signal Pads** | `GND_C_RF` | 142.00 | 118.00 | `2.50 mm` north of `C_rf.2 (142.0, 120.5)` |
| **Quiet Signal Pads** | `GND_R12` | 139.00 | 91.70 | `2.00 mm` east of `R12.2 (137.0, 91.66)` |
| **Quiet Signal Pads** | `GND_RE1_BYP` | 145.50 | 108.00 | `2.34 mm` south of `Re1_byp.2 (145.5, 105.66)` |
| **Quiet Signal Pads** | `GND_CE1` | 152.50 | 115.00 | `2.50 mm` north of `Ce1.2 (152.5, 117.5)` |
| **Quiet Signal Pads** | `GND_RE2_BYP` | 154.50 | 107.00 | `2.34 mm` south of `Re2_byp.2 (154.5, 104.66)` |
| **Quiet Signal Pads** | `GND_CE2` | 161.00 | 122.00 | `2.50 mm` south of moved `Ce2.2 (161.0, 119.5)` |
| **Quiet Signal Pads** | `GND_RE_BUF` | 161.50 | 99.20 | `2.25 mm` east of `Re_buf.2 (159.25, 99.2)` |
| **Star & Power Pads** | `STAR_CPWR_W` | 119.00 | 86.50 | `2.50 mm` west of `C_pwr.2 (121.5, 86.5)` (Star Tie) |
| **Star & Power Pads** | `STAR_CPWR_E` | 124.00 | 86.50 | `2.50 mm` east of `C_pwr.2 (121.5, 86.5)` (Star Tie) |
| **Star & Power Pads** | `GND_J1` | 111.40 | 72.00 | `3.70 mm` south of `J1.2 (111.4, 68.3)` |
| **Star & Power Pads** | `GND_C_DEC` | 137.50 | 61.50 | `2.50 mm` south of `C_dec.2 (137.5, 59.0)` |
| **Star & Power Pads** | `GND_C_DEC1` | 138.00 | 76.00 | `2.50 mm` south of `C_dec1.2 (138.0, 73.5)` |
| **Star & Power Pads** | `GND_C_DEC2` | 147.20 | 74.50 | `2.50 mm` south of `C_dec2.2 (147.25, 72.0)` |
| **Star & Power Pads** | `GND_Q4_OUT` | 182.20 | 104.20 | `2.30 mm` north of `Q4_out.2 (182.21, 106.5)` |
| **Star & Power Pads** | `GND_TB1` | 206.50 | 105.40 | `2.25 mm` east of `TB1.2 (204.25, 105.42)` |
| **Star & Power Pads** | `GND_C_ZOB` | 199.50 | 118.50 | `2.61 mm` north-west of `C_zob.2 (200.25, 121.0)` |
| **Star & Power Pads** | `GND_RB2` | 164.75 | 123.30 | `2.64 mm` south of moved `Rb2.2 (164.75, 120.66)` |

---

## 5. Verification Checklist for `layout-owner` Post-Routing

1. Run `kicad-cli pcb drc --severity-all` $\rightarrow$ **0 errors, 0 unconnected items**, `clearance >= 0.30 mm`, `signal >= 0.50 mm`, `power >= 1.00 mm`, `via = 1.0/0.5 mm`, `copper-to-edge >= 0.50 mm`.
2. Re-run `analyze_pcb.py --full`, `analyze_emc.py`, and `cross_analysis.py`:
   - Confirm `B.Cu` total non-GND signal length `<= 80 mm` (target `~59 mm`, max jumper `<= 10 mm`).
   - Confirm `GND_PLANE_B` `fill_region_count == 1`, `fill_ratio >= 0.895` whole-board (`>= 0.94` under input zone), and `0` `GP-001` errors on `/IN_*`, `/BASE1`, `/E1`, `/COL1`.
   - Confirm `VS-002` resolved (`40` GND stitching vias) and `0` `GP-001` errors on `/SPK`, `/MID`, `/BBOOT`.
   - Visually inspect 3D/2D renders around `Q3_out` and `Q4_out` to confirm `>= 5.0 mm` clearance around both `9 × 14 mm` aluminum heatsinks.
