# Rev 3 Topic 1 Engineering Summary (2026-12-08)

## 1. Intent
Upgrade the Class-AB OTL audio power amplifier from Rev 2 (`12V`, `Av ~ 2.75 / 7.36`) to meet **Topic 1** requirements (`Pout >= 1.0 W` into `8 Ohm`, `Vin = 5 mV_rms @ 1 kHz`, `THD < 3.0%`, `Av in [566, 680]`, `fL <= 30 Hz`, `fH >= 20 kHz`, `Zin >= 8 kOhm`, `Zout <= 1.0 Ohm`) with dual power input (`19V DC` laptop adapter via `DC5525` and `15V–19V` lab PSU via `JP_PWR` behind reverse-polarity diode `D_prot`), PA1 2-stage CE `2N2222A` topology with local emitter degeneration, and dual audio input (`J_IN_LAB` direct lab input + `J1` 3.5 mm stereo-to-mono music input).

## 2. Files Modified
- [2026-12-08-rev3-topic1-19v.md](file:///home/fuchs/Documents/Amplifier_Project/docs/plans/2026-12-08-rev3-topic1-19v.md) — Rev 3 architecture & verification plan
- [amp_classAB_v3_topic1.cir](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/amp_classAB_v3_topic1.cir) — Rev 3 Topic 1 SPICE netlist (commit `867efcb` on `rev3-topic1`)
- [run_ngspice_v3.py](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/run_ngspice_v3.py) & [results_ngspice_v3.txt](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/results_ngspice_v3.txt) — 9-point designer check suite & logs
- [verify_v3_corners.py](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/verify_v3_corners.py) & [results_verify_v3_corners.txt](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/results_verify_v3_corners.txt) — Independent 23-corner verifier & logs
- [generate_v3_review.py](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/generate_v3_review.py) & [BIEU_DO_KIEM_CHUNG_V3_TOPIC1.png](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/BIEU_DO_KIEM_CHUNG_V3_TOPIC1.png) — 4-panel verification chart
- [TINH_TOAN_TAY_V3.md](file:///home/fuchs/Documents/Amplifier_Project/docs/TINH_TOAN_TAY_V3.md) — Independent Floyd hand calculations vs. SPICE
- [TINH_TOAN_VA_SO_SANH_DE_TAI_1.md](file:///home/fuchs/Documents/Amplifier_Project/docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md) — A4 report-ready theory / SPICE / bench comparison
- [HUONG_DAN_HAN_VA_DO_KIEM.md](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md) — Rev 3 assembly & bench calibration guide
- [PROGRESS.md](file:///home/fuchs/Documents/Amplifier_Project/PROGRESS.md) — Project progress log

## 3. Decisions Made
1. **Kept Option A (`Q2_buf` + global AC NFB `R_fb/C_fb`):** Retained the `2N2222A` emitter-follower driver buffer (`Q2_buf`, `Re_buf = 300 Ohm 1W`), Miller capacitor `C_m = 68 pF`, bias bypass `C_bias = 47 uF`, and AC-coupled global negative feedback (`R_fb = 11 kOhm`, `C_fb = 100 uF` from `SPK` to `E1`). Without `Q2_buf` and global NFB, Class-AB base loading reduces `Av2`, drives `THD > 3%` at `1W`, and leaves `Zout > 1 Ohm`. With Option A: `THD = 0.465%` (`19V`) / `1.497%` (`15V`), `Zout = 0.107 Ohm` (`19V`) / `0.165 Ohm` (`15V`), `Zin = 19.08 kOhm` (`19V`) / `18.52 kOhm` (`15V`), and `0.000 dB` AC peaking up to `10 MHz`.
2. **Closed 2 independent corner-verification findings (`c3ce481` -> `867efcb`):**
   - Raised `Re_buf` from `270 Ohm 0.5W` (which hit `68.5%` DC / `76.7%` RMS of `0.5W`) to `300 Ohm 1.0W` (worst-case transient RMS `346.8 mW = 34.7% <= 50%`).
   - Tuned `Rb1a = Rb1b = 620 Ohm` to center `V(MID)` (`7.649V @ 15V`, `9.676V @ 19V`) so settled `180–200 ms` steady-state output power reaches `1.020 W` (`THD = 1.52%`) even at `VCC = 15V, BF1 = 120`.
3. **Dual input & protected dual supply:** Added `J_IN_LAB` (`IN_5mV`, `GND`) directly feeding `R_rf = 1k / C_rf = 330p -> Cin -> BASE1` (bypassing `R_mixL/R_mixR` so `5 mV_rms` is not halved), while keeping `J1` (3.5 mm stereo-to-mono) and placing `JP_PWR` (`15–19V` lab PSU) behind `D_prot` alongside `DC5525`.

## 4. Current State
- `run_ngspice_v3.py`: **9/9 PASS** at both `VCC = 19V` and `VCC = 15V`; legacy `amp_classAB_v2_opt.cir` confirmed **FAIL** on Topic 1 specs.
- `verify_v3_corners.py`: **23/23 PASS** (`VCC in {15,19} x BF1 in {120,255.9,300}`, `RPSU in {0,0.5}` motorboating & AC to `10 MHz`, `Temp in {27,65}C` ratio `1.03x`, `VR1=1000` `Iq <= 49.30 mA`, all resistors `<= 34.7%` rated wattage).
- Floyd hand calculations (`docs/TINH_TOAN_TAY_V3.md`): all 17 DC + AC metrics match SPICE within **`<= 6.45%` (`19V`)** and **`<= 9.18%` (`15V`)** (requirement `<= 15%`).
- KiCad 10 PCB & Fab (`commit f9570d9`): `110.0 x 75.0 mm`, **67/67** Schematic-PCB-BOM parity (`29 Mua thêm`, `27 Đã mua`, `11 Không cần mua`), `ERC = 0`, `DRC = 0 / 0 unconnected`, `verify_footprints.py = 6/6 PASS`, `analyze_gerbers.py = 0 errors`.

## 5. Next Steps
- Fabricate Rev 3 PCB from `PCB_KiCad/fab/amp_classab_otl_gerbers.zip`, purchase the 29 `Mua thêm (Rev 3)` items from `PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv`, assemble per `PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md`, and populate the blank `[ ]` bench measurement column in `docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md`.
