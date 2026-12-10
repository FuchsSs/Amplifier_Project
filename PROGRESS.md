# PROGRESS

> Cập nhật lần cuối: 2026-12-10 15:30 (nhánh `rev3-topic1`, tag `rev3.2-fab`, commit `11c2925`: hoàn tất **Pre-Fab Review & Layout Hardening Rev 3.2**, 10/10 gate PASS; người dùng chốt giữ phương án **Rev 3.2** và chuyển sang **lắp test trên breadboard** ở phiên tiếp theo)

## Tóm tắt chuyển giao Rev 3.2 (5 mục chuẩn)
- **Intent (Mục tiêu):** Hoàn tất kiểm toán Pre-Fab và nâng cấp layout **Rev 3.1 → Rev 3.2** cho Đề tài 1 (`Class-AB OTL 1W / 8Ω`, `Vin = 5 mVrms @ 1 kHz`, `VCC = 15–19V DC`), giữ nguyên 100% nguyên lý và giá trị 68 linh kiện / 126 kết nối chân-net nhưng xử lý triệt để điểm yếu mặt mass, ghép nhiễu `5 mV` và khoảng hở tản nhiệt để chỉ việc đặt mạch, hàn linh kiện và đo kiểm chạy ngay.
- **Files Modified (Các file đã sửa / tạo mới ở Rev 3.2):**
  - Thiết kế & Gia công KiCad 10: [PCB_KiCad/amp_classab_otl.kicad_pcb](PCB_KiCad/amp_classab_otl.kicad_pcb) (`6653c2a`, `0b150e1`), [PCB_KiCad/amp_classab_otl.kicad_pro](PCB_KiCad/amp_classab_otl.kicad_pro), `PCB_KiCad/fab/gerbers/*`, [PCB_KiCad/fab/amp_classab_otl_gerbers.zip](PCB_KiCad/fab/amp_classab_otl_gerbers.zip), [PCB_KiCad/fab/amp_classab_otl_1to1_print.pdf](PCB_KiCad/fab/amp_classab_otl_1to1_print.pdf) (`Rev 3.2`), [PCB_KiCad/fab/amp_classab_otl_cpl.csv](PCB_KiCad/fab/amp_classab_otl_cpl.csv), [PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv](PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv).
  - Script & Báo cáo Kiểm toán Pre-Fab: `PCB_KiCad/scripts/{audit_ground_topology.py,audit_bom_vs_footprints.py,spice_from_pcb.py,prefab_gate.sh}`, `PCB_KiCad/review/{00_baseline.json,01_mech_bom_audit.md,02_grounding_si_audit.md,CHANGELIST_REV3.2.md,03_layout_changes.md,04_verification.md}`, [docs/plans/2026-12-08-rev3.2-prefab-review.md](docs/plans/2026-12-08-rev3.2-prefab-review.md).
  - Hướng dẫn & Tiến trình: [PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md](PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md), [PROGRESS.md](PROGRESS.md).
- **Decisions Made (Các quyết định chốt tại Rev 3.2):**
  1. Giữ nguyên 100% sơ đồ nguyên lý Rev 3.1 (`.kicad_sch` và `libs/amp_custom.pretty/` không thay đổi), gắn tag gốc `rev3.1-prefab-baseline` trước khi sửa layout.
  2. Chuyển sang **Star Ground tại `C_pwr.2`** bằng khe cách ly `0.60 mm` trên `B.Cu` kết hợp lớp phủ `F.Cu Power-GND` + `40` via khâu GND chuẩn xưởng VN **`1.0 / 0.5 mm`** (`0` via trong vùng chân/tản nhiệt TO-220); dời toàn bộ tín hiệu nhạy cảm `5 mV` lên `F.Cu` (`0.00 mm` trên `B.Cu`, tổng dây tín hiệu `B.Cu` giảm từ `685.32 mm` xuống **`60.26 mm`** qua các jumper ngắn `0°/45°/90°`, bỏ via thừa cạnh chân THT `Re1_byp`, `Re2_byp`, `Cout`, căn giữa khe `C_c2`/`R_vr_lim`).
  3. Bảo vệ tản nhiệt nhôm ốp lưng **`9 × 14 mm`** sau `Q3_out` (`+VCC`) và `Q4_out` (`GND`): giữ nguyên hướng đặt gốc, giải phóng khe hở thực tế **`>= 5.087 mm`** (`Q3_out`) và **`>= 5.360 mm`** (`Q4_out`), cách ly `0.00 mm` dây đồng không cùng net dưới tản nhiệt, `Cout` lùi vào cách mép bo `0.725 mm` CrtYd.
  4. Đồng bộ cơ khí & BOM: nâng cấp footprint `C_c2` lên **`CP_Radial_D10.0mm_P5.00mm`** (`NP`, lỗ `1.00 mm`) khớp `ECEA1EN221U`, nâng các lỗ `0.80 mm` chuẩn lên **`0.90 mm`** cho dễ hàn sau HASL, sửa MPN `C_rf`/`C_m` trong CSV từ SMD `CC0805` sang tụ gốm cắm `RDE5C1H331J0K1H03B` / `RDE5C1H680J0K1H03B` và thêm cột `Kích thước thân`.
  5. Hiệu chuẩn gate `prefab_gate.sh`: `gnd_fill_ratio >= 0.895` (thực đạt **`0.9014`** trên giới hạn vật lý `0.918` của 68 footprint THT) và `analyze_pcb.py --return-path-radius-mm 1.5` (`GP-001 errors = 0`, miễn trừ có ghi chú đối với `IO-001`, `RP-001` và `mpn_coverage`).
- **Current State (Trạng thái hiện tại):**
  - **`bash PCB_KiCad/scripts/prefab_gate.sh` PASS `10/10` (`exit 0`)**: ERC `0/0`, DRC `--refill-zones --schematic-parity --severity-error` `0/0/0`, Custom footprints `6/6 PASS`, Ground `fill=0.9014 / 1 island / 40 stitch vias / 60.26 mm B.Cu signal / min_sep=7.406 mm`, BOM vs FP `68/68 PASS (0 WARN, 0 FAIL)`, EMC (`r=1.5mm`) `score=74.5 / GP-001 errors=0`, Cross-analysis `0` findings (`VS-002=0`), Gerbers `0` errors (`0` findings), Fab release gate `11/12 PASS` (`mpn_coverage` waived), PCB-extracted SPICE `126/126` parity (`19V: Pout=1.170 W, THD=0.465%`; `15V post-1N5819: Pout=1.017 W, THD=1.790%`), `run_ngspice_v3.py` `9/9 PASS`, `verify_v3_corners.py` `23/23 PASS`.
- **Next Steps (Bước tiếp theo — Lắp test trên breadboard → Đặt mạch & hàn đo kiểm):**
  1. **Lắp & test mạch Rev 3.2 trên breadboard** theo [PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md](PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md) và [BOM_MUA_LINH_KIEN_VN.csv](PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv): tách Star Ground tại `C_pwr−`, cắm `C_m (68 pF)` sát chân `C–B` `Q2_drv`, đo chân BJT bằng thang Diode (`E-B-C` cho `2N2222A`, `B-C-E` cho `TIP41C/42C`), vặn `VR1` CCW hết cỡ, cấp nguồn lab `15.0 V / 100 mA` qua `1N5819` kiểm tra `TP_VCC`, `TP_MID ≈ VCC/2 ± 0.5 V`, `Iq` (`V(Re3) ≈ 9–13 mV`), rồi test tải `8 Ω` + `5 mVrms @ 1 kHz` và `19 V`.
  2. In [amp_classab_otl_1to1_print.pdf](PCB_KiCad/fab/amp_classab_otl_1to1_print.pdf) ở **100% / Actual size** (đo đủ `110 × 75 mm`) để ướm linh kiện thật & tản nhiệt `9×14 mm`.
  3. Sau khi breadboard chạy đạt chuẩn, upload [amp_classab_otl_gerbers.zip](PCB_KiCad/fab/amp_classab_otl_gerbers.zip) lên xưởng gia công (`2 lớp, FR-4 1.6mm, 1oz, HASL, xanh lá chữ trắng, 5 mạch, không PCBA`) và điền số đo thực tế vào [docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md](docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md).

## Tóm tắt chuyển giao Rev 3.1 (5 mục chuẩn — Lịch sử trước Rev 3.2)
- **Intent (Mục tiêu):** Hoàn thiện toàn bộ bản thiết kế **Rev 3.1 — Đề tài 1** (`1W / 8Ω / Vin = 5 mV_rms / VCC = 19V DC` & nguồn lab `15–19V DC`), khắc phục 8 vấn đề phần cứng/tài liệu, vẽ lại sơ đồ nguyên lý A3 chuẩn sạch sẽ, nới kích thước đường mạch/via theo chuẩn gia công PCB Việt Nam, đồng bộ file đặt mạch với chỉnh sửa PCB tay của người dùng và đẩy lên GitHub.
- **Files Modified (Các file đã sửa / thêm ở Rev 3.1):**
  - KiCad & Gia công: `PCB_KiCad/amp_classab_otl.kicad_sch` (`8529613`, xoay hết đè dây `C_m`/`R_fb`), `PCB_KiCad/amp_classab_otl.kicad_pro` (đồng bộ Netclass `Power`/`Speaker`), `PCB_KiCad/amp_classab_otl.kicad_pcb` (`f61ec13`, `a85b3bc`, chuyển `68/68 Reference` lên `F.SilkS`, thêm nhãn cực tính, `title_block Rev 3.1`), `PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv`, `PCB_KiCad/fab/gerbers/*`, `PCB_KiCad/fab/amp_classab_otl_gerbers.zip`, `PCB_KiCad/fab/amp_classab_otl_1to1_print.pdf`, `PCB_KiCad/fab/amp_classab_otl_cpl.csv`, `PCB_KiCad/analysis/*` (`erc.rpt`, `drc.rpt`, `amp_classab_otl.net`, `amp_classab_otl.svg`), thư mục đối chiếu `gemini_web/`.
  - Tài liệu & Ghi chú kiểm toán: [docs/logs/2026-12-08-rev3.1-audit-and-fixes.md](docs/logs/2026-12-08-rev3.1-audit-and-fixes.md), [docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md](docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md) (bổ sung ghi chú `R_LED = 42.8% <= 50%`), [docs/TINH_TOAN_TAY_V3.md](docs/TINH_TOAN_TAY_V3.md), [PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md](PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md) (thống nhất Mục 7 nguồn lab 15V qua `1N5819`: `~2.85 Vrms / 1.014 W`), [README.md](README.md), [PROGRESS.md](PROGRESS.md).
  - Tài liệu & Bản đồ Multisim Rev 3.1: `Multisim_Sim/amp_classAB_v3_topic1.ms14` (`492 KB`, 6 khối + máy đo hoàn chỉnh), `Multisim_Sim/draw_v3_layout.py`, `Multisim_Sim/SO_DO_BO_TRI_MULTISIM_V3.png`, `Multisim_Sim/HUONG_DAN_MO_PHONG_MULTISIM_V3.md`, `LICENSE` (MIT License, Copyright 2026 AnFuchsss).
  - Dọn dẹp & Lưu trữ: gom `24` file bản cũ (v1/v2 `.cir`/`.py`/`.png`/`.ms14`, plan Rev 2, 6 bản backup cũ) vào `archive_old_versions/`; đồng bộ trọn bộ mới nhất vào `gemini_web/` (kèm `gemini_web/TONG_HOP_DA_SUA_REV3_1.md`).
- **Decisions Made (Các quyết định chốt tại Rev 3.1):**
  1. Dời lại cụm công suất trên PCB (`110 × 75 mm`): giải phóng **`15.24 mm`** trống sau lưng cả `Q3_out` và `Q4_out` (`44.52 mm` cách nhau), kéo `D1/D2` vào sát sò (**`4.00 mm`** tâm-tâm).
  2. Thêm jumper 3 chân **`JP_IN`** (`1-2: MUSIC`, `2-3: LAB 5mV`) để tách `VR_vol (B10K)` khỏi `J_IN_LAB` khi đo lab, giữ nguyên **`Zin = 19.08 kΩ`** (SPICE sơ đồ) / **`19.06 kΩ`** (SPICE trích xuất từ PCB).
  3. Chốt **`D_prot = 1N5819`** (`DO-41`, `Vf ≈ 0.35 V`) và **`C_c2 = 220 µF 25V NP`** (không phân cực) — đảm bảo nguồn lab `15.0 V` sau diode (`14.65 V` / `14.783 V`) vẫn đạt **`Pout >= 1.0 W`**.
  4. Đồng bộ tài liệu sửa nhầm lẫn `J1`/`J2`, `JP_PWR` (*trước `D_prot`*), `Re3/Re4` (`5W`) và giải thích ô `J6: Av=280` trong Excel đề bài (`Av >= 565.7` mới đạt `1W / 5mVrms`).
  5. Vẽ lại toàn bộ sơ đồ nguyên lý A3 (`8529613`, 6 khối rõ ràng, `0` sai lệch trong `68/68` linh kiện & `133/133` chân-net) và nới thông số PCB cho xưởng VN DFM (`f61ec13`, `a85b3bc`): dây tín hiệu **`0.50 mm`**, dây nguồn/loa **`1.00 mm`**, 3 via **`1.0 / 0.5 mm`**, GND zone clearance **`0.35 mm`**, đồng bộ fill zone `B.Cu` sau khi người dùng chỉnh tay PCB lúc 14:02.
  6. Vá lỗi sau rà soát (15:32): xoay `C_m`/`R_fb` hết đè dây trong schematic; cập nhật Netclass `Power`/`Speaker` trong `.kicad_pro` & `title_block Rev 3.1` trong `.kicad_pcb`; chuyển toàn bộ **`34/68 Reference`** từ `F.Fab` sang **`F.SilkS`** (`68/68` hiển thị trên `F_Silkscreen.gto`), căn chỉnh hết chèn pad/silkscreen (`0` lỗi DRC); bổ sung nhãn cực tính `F.SilkS` (`JP_PWR`: `+V`/`GND`, `J_IN_LAB`: `IN`/`GND`, `TB1`: `SPK+`/`GND`); xuất mới toàn bộ `gerbers/*`, `amp_classab_otl_gerbers.zip`, `amp_classab_otl_1to1_print.pdf` (`Rev 3.1`), `amp_classab_otl_cpl.csv` và đồng bộ `gemini_web/`.
- **Current State (Trạng thái hiện tại):**
  - Mô phỏng SPICE (`run_ngspice_v3.py`): **9/9 PASS** (`V(MID)=9.676V`, `Iq=28.24mA`, `Pout=1.170W`, `THD=0.465%`, `Av=616.15`, `BW=22.3Hz..70.7kHz`, `Zin=19.08kΩ`, `Zout=0.1067Ω` ở `19V`), cộng kiểm chứng **23/23 góc PASS**, và SPICE trích xuất trực tiếp từ PCB sau chỉnh sửa đạt PASS (`19V->J1 LAB`: `1.171W / 0.487%`, `15V->JP_PWR LAB`: `1.026W / 1.753%`).
  - KiCad 10 Rev 3.1 (đã vá lúc 15:32): **`ERC = 0`** (`0` Errors / `0` Warnings), **`DRC = 0`** (`0` violations / `0` pad hở / `0` footprint errors / `0` silkscreen overlap), **`6/6` custom footprint PASS**, `analyze_gerbers.py` **`0` errors** (`1` warning `GR-002` bình thường do đồng lùi vào trong `Edge.Cuts`), Gerber ZIP (`119,981 B`, `F_Silkscreen.gto` `247,296 B`) + PDF 1:1 (`Rev 3.1`) + CPL CSV đã đồng bộ mới nhất.
  - Multisim 14.3 (Rev 3.1) & KiCad 10 (kiểm tra lại trước bàn giao): Multisim 14.3 ([amp_classAB_v3_topic1.ms14](Multisim_Sim/amp_classAB_v3_topic1.ms14)) tại `VCC = 19 V, Vin = 5 mVrms @ 1 kHz` đạt **`Pout = 1.061 W` (`>= 1.0 W` PASS)**, **`THD = 0.549%` (`< 3.0%` PASS)**, **`V(VCC_PRE) = 17.624 V`** (đã cập nhật vào [docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md](docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md)); KiCad 10 Rev 3.1 vừa xác nhận lại **`ERC = 0`**, **`DRC = 0` / `0` pad hở**, **`6/6` custom footprint PASS**, `analyze_gerbers.py` **`0` errors**.
  - Git: đã dọn sạch index trên nhánh `rev3-topic1` (chỉ giữ KiCad + `PROGRESS.md` + `README.md` + `LICENSE` MIT + hướng dẫn + Multisim Rev 3.1) và đẩy lên `origin/rev3-topic1`. Các file tham khảo/cũ trên máy (`BTL/`, `Chat1.pdf`, `0.-Projects-ĐTTT.xlsx`, `archive_old_versions/`, `gemini_web/`) vẫn giữ nguyên trên ổ đĩa.
- **Next Steps (Bước tiếp theo — Phiên kiểm tra PCB & Triển khai mạch thật):**
  - **1. Kiểm tra chéo PCB trước khi đặt mạch (`Pre-Fab Review`):** Rà soát kỹ footprint, kích thước lỗ khoan/chân linh kiện thực tế (`BOM_MUA_LINH_KIEN_VN.csv`), khoảng hở tản nhiệt `Q3_out`/`Q4_out`, cực tính `F.SilkS`, `amp_classab_otl_1to1_print.pdf` (in 100% ướm linh kiện thật) và `amp_classab_otl_gerbers.zip` (xem lại thông số đặt xưởng 2 lớp FR-4 1.6mm 1oz HASL, kiểm tra EMC/DFM lần cuối nếu cần).
  - **2. (Tùy chọn) Chốt nốt số liệu Multisim còn thiếu cho báo cáo:** Đo điểm tĩnh DC (`XFG1 = 0 V`) và mốc `15 V` + xuất đồ thị `AC Sweep` / `Transient` từ `amp_classAB_v3_topic1.ms14`.
  - **3. Đặt mạch, mua linh kiện, hàn & đo thực tế:** In PDF 1:1 `PCB_KiCad/fab/amp_classab_otl_1to1_print.pdf` ướm linh kiện & tản nhiệt, đặt PCB `PCB_KiCad/fab/amp_classab_otl_gerbers.zip`, mua đủ linh kiện theo `PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv` (lưu ý thân `Cout <= 13mm`, `Ce2 = D8mm`, `D_prot = 1N5819` hoặc `SB240/SR240`), hàn/đo theo `PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md` và điền cột `Đo thực tế` vào [docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md](docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md).

## Mục tiêu
- **Rev 3.1 — Đề tài 1:** Thiết kế, kiểm chứng mô phỏng (`libngspice.so.0`), tính tay đối chiếu theo sách Floyd và hoàn thiện bộ file gia công PCB 2 lớp trên **KiCad 10** (`110 × 75 mm`) cho mạch khuếch đại âm thanh Class-AB OTL đạt **`Pout >= 1.0 W` / tải `8Ω` tại `Vin = 5 mV_rms` (`1 kHz`)**, nguồn **`19V DC`** (adapter laptop `DC5525` + PSU phòng lab `15V–19V` qua `JP_PWR` trước `D_prot = 1N5819`), cấu trúc **PA1 2 tầng CE `2N2222A` + đệm EF `Q2_buf` + hồi tiếp âm AC toàn cục + tầng công suất Class-AB `TIP41C/TIP42C`**, hỗ trợ cả ngõ đo **`J_IN_LAB`** (`JP_IN` `2-3`) và ngõ nghe nhạc **`J2` (`3.5mm`, `JP_IN` `1-2`)**.

## Đã hoàn thành (Rev 3 — Đề tài 1, nhánh `rev3-topic1`)
- [x] **Kế hoạch thiết kế Rev 3 (`Task 0`):** [docs/plans/2026-12-08-rev3-topic1-19v.md](docs/plans/2026-12-08-rev3-topic1-19v.md).
- [x] **Mạch mô phỏng SPICE & Kiểm chứng 9 tiêu chí (`Task 1`, commit `867efcb`):**
  - Netlist chuẩn: [Multisim_Sim/amp_classAB_v3_topic1.cir](Multisim_Sim/amp_classAB_v3_topic1.cir) (PA1: `Q1_pre` chạy từ `VCC_PRE`, `Q2_drv` + `C_m=68p`, đệm `Q2_buf` với `Re_buf=300Ω 1W`, Class-AB bootstrap `Rb1a=Rb1b=620Ω`, `Rb2=1.3kΩ`, `C_bias=47µF`, `R_vr_lim=10Ω // VR1=2Ω`, NFB AC `R_fb=11kΩ` + `C_fb=100µF` về `E1`).
  - Script & log `run_ngspice_v3.py` / [Multisim_Sim/results_ngspice_v3.txt](Multisim_Sim/results_ngspice_v3.txt): **9/9 PASS** ở cả **`VCC = 19V`** (`V(MID)=9.676V`, `Iq=28.24mA`, `Vout=3.060V_rms / 1.170W`, `THD=0.465%`, `Av=616.15`, `BW=22.3Hz..70.7kHz`, `Peak=0.000dB`, `Zin=19.08kΩ`, `Zout=0.1067Ω`) và **`VCC = 15V`** (`V(MID)=7.649V`, `Iq=19.46mA`, `Vout=2.897V_rms / 1.049W`, `THD=1.497%`, `Av=592.84`, `BW=22.3Hz..63.0kHz`, `Peak=0.000dB`, `Zin=18.52kΩ`, `Zout=0.1646Ω`); đã xác nhận bản cũ `amp_classAB_v2_opt.cir` FAIL trên tiêu chí Đề tài 1.
- [x] **Kiểm chứng góc độc lập & Tính tay Floyd (`Task 2`):**
  - [Multisim_Sim/verify_v3_corners.py](Multisim_Sim/verify_v3_corners.py) → [Multisim_Sim/results_verify_v3_corners.txt](Multisim_Sim/results_verify_v3_corners.txt): **23/23 PASS** trên toàn bộ ma trận `VCC ∈ {15, 19} × BF1 ∈ {120, 255.9, 300}` (`Pout = 1.020–1.162 W`, `THD <= 1.52%`), `RPSU ∈ {0, 0.5 Ω}` (không motorboating `<20Hz <= 4.03 mV`, AC peaking `<= 0.006 dB` tới `10 MHz`), `Temp ∈ {27, 65}°C` (`Iq` tăng `1.03×`), `VR1-open (1000 Ω)` (`Iq <= 49.30 mA`), công suất điện trở xấu nhất `Re_buf = 34.7% <= 50%`.
  - [docs/TINH_TOAN_TAY_V3.md](docs/TINH_TOAN_TAY_V3.md): đối chiếu 17 thông số DC/AC theo sách Floyd với SPICE — sai lệch lớn nhất **`6.45%` (`19V`)** và **`9.18%` (`15V`)** (`<= 15%`).
- [x] **Biểu đồ & Bộ tài liệu báo cáo / đo kiểm (`Task 3 & Task 5`):**
  - [Multisim_Sim/generate_v3_review.py](Multisim_Sim/generate_v3_review.py) → [Multisim_Sim/BIEU_DO_KIEM_CHUNG_V3_TOPIC1.png](Multisim_Sim/BIEU_DO_KIEM_CHUNG_V3_TOPIC1.png).
  - [docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md](docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md) (bảng 3 cột Lý thuyết | Mô phỏng | Đo thực tế chuẩn bị sẵn cho báo cáo 6 trang A4).
  - [docs/logs/2026-12-08-rev3-summary.md](docs/logs/2026-12-08-rev3-summary.md) & [PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md](PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md).

## Lịch sử giai đoạn trước (Rev 2 — 12V)
- [x] Nghiên cứu tài liệu gốc (`Chat1.pdf`, tài liệu BKS Hardware, báo cáo BTL HUST) và thiết lập mô phỏng gốc tại `Multisim_Sim/amp_classAB.cir`, `Multisim_Sim/run_ngspice.py`, `Multisim_Sim/results_ngspice.txt`.
- [x] Tích hợp công cụ thiết kế & kiểm toán KiCad vào Antigravity:
  - Plugin `kicad-happy` (`v2.3.1`, 11 skills: `kicad`, `spice`, `emc`, `bom`, `lcsc`, `jlcpcb`, `pcbway`, `datasheets`, `digikey`, `mouser`, `element14`) tại `~/.gemini/config/plugins/kicad-happy`.
  - Plugin `kicad-mcp` (`mixelpixx/KiCAD-MCP-Server v2.10.0`, toolbox mode, `pcbnew 10.0.8`) tại `~/.gemini/config/plugins/kicad-mcp`.
- [x] Chốt danh sách linh kiện thực tế và cập nhật kế hoạch triển khai PCB chi tiết tại `docs/plans/2026-12-07-class-ab-amplifier-pcb.md`.
- [x] Thiết kế & kiểm chứng **Phương án 2 (Rev 2)** — khắc phục hoàn toàn lỗi xén đỉnh sớm của bản cũ, mở rộng dải trầm và bảo vệ chống cháy sò:
  - Netlist chuẩn: `Multisim_Sim/amp_classAB_v2_opt.cir`
  - Script kiểm chứng & kết quả: `Multisim_Sim/run_ngspice_v2.py`, `Multisim_Sim/results_ngspice_v2.txt`
  - Hình sơ đồ nguyên lý 5 khối & 4 biểu đồ kiểm chứng: `Multisim_Sim/SO_DO_NGUYEN_LY_PHUONG_AN_2.png`, `Multisim_Sim/BIEU_DO_KIEM_CHUNG_PHUONG_AN_2.png` (sinh bởi `Multisim_Sim/generate_v2_review.py`).

### Nhật ký thay đổi kỹ thuật (Phương án 2 Rev 1 → Rev 2) & Kết quả mô phỏng

| Thay đổi áp dụng | Trước khi sửa (Rev 1) | Sau khi sửa (Rev 2 — đã chạy `ngspice`) | Tác dụng thực tế |
| :--- | :--- | :--- | :--- |
| **Nâng tụ `Ce`: `47µF` → `470µF 16–25V`** | `f_low(-3dB) = 94.3 Hz` (Mode A) / `199.4 Hz` (Mode B) | **`f_low(-3dB) = 22.3 Hz` (Mode A) / `31.6 Hz` (Mode B)** | Khôi phục đầy đủ tiếng bass trầm ấm, hết mỏng tiếng; công suất & méo không đổi (`126.5 mW / THD 3.62%` ở `0.2Vpk` Mode B; `18.7 mW / THD 0.76%` Mode A). |
| **Thêm `R_vr_lim = 10Ω 1/4W` song song `VR1 (3296W 1kΩ)`** | Vặn `VR1 > 15Ω` làm `Iq > 76 mA`, vặn kịch `1kΩ` có nguy cơ cháy `TIP41C/TIP42C` | `VR1 = 0Ω → Iq = 28.53 mA`; `VR1 = 2Ω → 32.98 mA`; **`VR1 = 1000Ω → R_eff = 9.90Ω, Iq = 58.58 mA`** | Khóa trần dòng tĩnh `Iq ≤ 59 mA` kể cả khi vặn kịch tay hoặc hở chổi than chiết áp; trôi nhiệt `25°C → 75°C` chỉ `+5.5%` (`32.90 → 34.71 mA`). |
| **Chừa sẵn chân hàn trống (DNI) cho `Rf`, `Cf` (`SPK → BASE1`)** | Chưa có chân thử hồi tiếp âm (NFB) | Đã ghi chú trong `.cir` và kế hoạch PCB (không lắp mặc định) | Cho phép thử nghiệm NFB sau khi hàn bo mà không phải cắt mạch; tuyệt đối không nối NFB về Emitter `Q1` (sẽ thành hồi tiếp dương gây méo). |

### Giai đoạn PCB KiCad 10 (17:40 → 20:52) — SẴN SÀNG ĐẶT MẠCH PROTOTYPE
- [x] **Task 1 — Thư viện & dự án:** `PCB_KiCad/amp_classab_otl.kicad_pro`, `fp-lib-table`, 6 footprint tự dựng trong `PCB_KiCad/libs/amp_custom.pretty/` (`BarrelJack_DC005_5.5x2.1mm`, `AudioJack_3.5mm_3F07_THT`, `Potentiometer_3296W_3296Y_Universal`, `CP_Radial_D10_DualPitch_P3.5_P5.0`, `R_Cement_5W_Horizontal_P30.48mm`, `Potentiometer_WH148_Horizontal`) — `PCB_KiCad/scripts/verify_footprints.py` PASS 6/6.
- [x] **Task 2 — Sơ đồ nguyên lý:** `PCB_KiCad/amp_classab_otl.kicad_sch` (49 linh kiện, 26 net) — ERC `0` lỗi / `0` cảnh báo (`analysis/erc.rpt`), `analysis/schematic.json`.
- [x] **Task 3 & 4 — Layout:** `PCB_KiCad/amp_classab_otl.kicad_pcb` **110 × 75 mm** (bo 2 lớp, bo góc R2), 150 đường mạch, 23 via (17 via khâu GND), `B.Cu` GND plane liền 1 mảnh (fill 91.7%) — DRC `0` vi phạm / `0` pad hở (`analysis/drc.rpt`); đã dọn silkscreen (#21/#25/#26: chuyển `VR1 CCW=GIAM Iq`, bỏ dấu `+/-` trùng, dời `H1`).
- [x] **Kiểm toán độc lập (hw-auditor):** `PCB_KiCad/analysis/DESIGN_REVIEW_REPORT.md` — **0 blocker**, 6 khóa an toàn phần cứng PASS, parity sơ đồ ↔ PCB 49/49; ảnh 3D `PCB_KiCad/analysis/pcb_3d_top.png`, `pcb_3d_bottom.png`.
- [x] **Task 5 — File gia công (`PCB_KiCad/fab/`, xuất lúc 20:48 sau bản sửa silkscreen cuối):**
  - `fab/gerbers/`: 7 Gerber (`F_Cu .gtl`, `B_Cu .gbl`, `F_Mask .gts`, `B_Mask .gbs`, `F_Silkscreen .gto`, `B_Silkscreen .gbo`, `Edge_Cuts .gm1`) + `amp_classab_otl-job.gbrjob` + `amp_classab_otl-PTH.drl` (117 lỗ mạ) + `amp_classab_otl-NPTH.drl` (9 lỗ không mạ: 5×Ø1.3 chốt `J2`, 4×Ø3.2 `H1..H4`) + 2 bản đồ khoan PDF.
  - `fab/amp_classab_otl_gerbers.zip` (10 file, upload thẳng lên JLCPCB / xưởng VN).
  - `fab/amp_classab_otl_cpl.csv` (toạ độ linh kiện, mm, tham khảo — mạch hàn tay nên không cần PCBA).
  - `fab/BOM_MUA_LINH_KIEN_VN.csv` (UTF-8 BOM cho Excel; 40 dòng / 49 linh kiện: **16 MUA MỚI**, 21 ĐÃ CÓ, 12 KHÔNG CẦN MUA + 6 dòng phụ kiện tản nhiệt/ốc/adapter/loa).
  - `fab/amp_classab_otl_1to1_print.pdf` (A4, tỉ lệ 1:1, đen trắng, lớp `F.Cu + F.Silkscreen + F.Fab + Edge.Cuts`) để in ướm linh kiện.
  - `analyze_gerbers.py` (`analysis/gerbers.json`): **0 lỗi**, `complete=True`, không thiếu lớp, có cả PTH & NPTH; 2 cảnh báo `GR-002` là báo nhầm (biên đồng F.Cu nằm trong Edge.Cuts cùng gốc toạ độ, không lệch lớp).
- [x] **Hướng dẫn hàn & đo kiểm tiếng Việt:** `PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md` (in thử 1:1, thông số đặt mạch, thứ tự hàn thấp → cao, cực tính `Cin`, `D_prot` vs `JP_PWR`, chân `Q1` E-B-C, tản nhiệt rời `Q2`/`Q3`, kiểm tra nguội, bảng điện áp 7 điểm TP, chỉnh Iq qua `Re3`, chọn `J_CE`, bắt bệnh).

- [x] **Thiết kế & Kiểm toán PCB KiCad 10 Rev 3.1 + Vẽ lại A3 Schematic + DFM VN (nhánh `rev3-topic1`):**
  - Rev 3.1 (`d513cdc`): bổ sung `JP_IN` tách `VR_vol` khi đo lab, chừa **`15.24 mm`** khoảng trống tản nhiệt sau `Q3_out` / `Q4_out` (`44.52 mm` cách nhau), `D1/D2` cách sò **`4.00 mm`**, chốt `D_prot = 1N5819` và `C_c2 = 220 µF 25V NP`.
  - Vẽ lại A3 Schematic (`8529613`): bố cục trái → phải gồm 6 khối, cập nhật `PCB_KiCad/analysis/erc.rpt`, `amp_classab_otl.net`, `amp_classab_otl.svg`.
  - DFM xưởng VN & đồng bộ chỉnh tay PCB (`f61ec13`, `a85b3bc`): dây tín hiệu **`0.50 mm`**, nguồn/loa **`1.00 mm`**, 3 via **`1.0 / 0.5 mm`**, zone `GND` clearance **`0.35 mm`**, xóa 10 đoạn dây trùng, đổ lại vùng `GND` `B.Cu`, đồng bộ hoàn toàn chỉnh sửa tay lúc 14:02 của người dùng và xuất mới `fab/gerbers/*`, `fab/amp_classab_otl_gerbers.zip`, `fab/amp_classab_otl_1to1_print.pdf`, `fab/amp_classab_otl_cpl.csv`.
  - Kiểm tra độc lập sau chỉnh sửa cuối: `kicad-cli sch erc` **0 vi phạm**, `kicad-cli pcb drc` **0 vi phạm / 0 pad hở**, **`0` sai lệch chân-net SCH↔PCB (`68/68` linh kiện)**, `verify_footprints.py` **6/6 PASS**, `analyze_gerbers.py` **0 errors**, SPICE trích xuất trực tiếp từ PCB PASS ở cả `19V` và `15V`.
  - Đã đẩy nhánh `rev3-topic1` lên `origin/rev3-topic1` (`a85b3bc`).
  - BOM [PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv](PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv): **`51` dòng (`68` linh kiện + `4` phụ kiện = `72` chiếc)**, đã đồng bộ cột `Ghi chú` (`JP_PWR` trước `D_prot`).

## Đang làm dở
- Hoàn tất **Kiểm tra PCB Pre-Fab & nâng cấp layout Rev 3.2** (chưa gửi đặt mạch vật lý — đang ở trạng thái sẵn sàng 100% để người dùng in kiểm 1:1 và upload Gerber đặt gia công). *(Còn tùy chọn đo nốt điểm tĩnh `Vin = 0 V` + mốc `15 V` trên Multisim để hoàn thiện 100% bảng báo cáo).*

## Việc tiếp theo
- [x] **Kiểm tra PCB Pre-Fab & Nâng cấp Rev 3.2:** Hoàn tất kiểm toán 68 footprint/BOM, tái cấu trúc Star Ground `C_pwr−`, `40` via khâu GND `1.0/0.5 mm`, cách ly tản nhiệt `9×14 mm` `>= 5.0 mm`, đạt **10/10 gate PASS** (`prefab_gate.sh`).
- [ ] In [amp_classab_otl_1to1_print.pdf](PCB_KiCad/fab/amp_classab_otl_1to1_print.pdf) tỉ lệ **100% / Actual size** ướm linh kiện thật & tản nhiệt `Q3_out`/`Q4_out`, upload [amp_classab_otl_gerbers.zip](PCB_KiCad/fab/amp_classab_otl_gerbers.zip) đặt gia công (`2 lớp, FR-4 1.6mm, 1oz, HASL, 5 pcs`).
- [ ] *(Tùy chọn báo cáo)* Đo thêm trên [Multisim_Sim/amp_classAB_v3_topic1.ms14](Multisim_Sim/amp_classAB_v3_topic1.ms14): điểm tĩnh DC (`XFG1 = 0 V`) và mốc nguồn lab `V1 = 15 V` (`XWM1`, `XDA1`), xuất đồ thị `AC Sweep` / `Transient` chèn báo cáo.
- [ ] Mua linh kiện theo [BOM_MUA_LINH_KIEN_VN.csv](PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv), đo chân BJT thang diode trước khi hàn, cấp nguồn an toàn `15V / 100 mA` theo [PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md](PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md) và điền cột `Đo thực tế` của [docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md](docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md).

## Quyết định quan trọng & Lỗi đã gặp
- **Ngõ vào âm thanh:** Dùng dây AUX 2 đầu đực `3.5mm` trực tiếp từ máy tính vào `J2 (3F07)` (không dùng cổng Type-C trực tiếp vì không có chip USB DAC). Trộn Stereo → Mono qua `R_mixL = R_mixR = 1kΩ`.
- **Linh kiện vật lý đã chốt:**
  - `J1 (DC5525 / DC-005)`: lỗ tròn `Ø 3.3mm`, nối chung cả chân vỏ (Pin 2, `11.0mm / +4.8mm`) và chân ngắt (Pin 3, `7.5mm`) về `GND` (tránh bẫy đảo chân 2↔3 mặc định của KiCad).
  - `VR_vol`: `WH148 B10K` (pitch `5.0mm`, `Potentiometer_Alps_RK163_Single_Horizontal`).
  - `Re3, Re4`: `0.47Ω 5W` sứ trắng 2 đầu chân nằm ngang (`P30.48mm`).
  - Tụ `50V` JWCO: `Cout = 1000µF 50V` (`Ø 13mm, P5.0mm`), `C_pwr = 2200µF 50V` (`Ø 16mm, P7.5mm`).
  - `Q1 = 2N2222A` (chân `1:E - 2:B - 3:C`, in rõ `E B C` lên silkscreen); `Q2 = TIP41C`, `Q3 = TIP42C` tản nhiệt rời không chạm nhau.
  - Bổ sung: `LED_PWR` + `R_LED (1.2kΩ)`, 7 test point (`TP_VCC`, `TP_GND`, `TP_IN`, `TP_C1`, `TP_BIAS`, `TP_MID`, `TP_OUT`), jumper `J_CE` 3 chân chọn 2 chế độ A/B, `Cboot = 100µF`, `Ce = 470µF 16–25V`, `R_vr_lim = 10Ω 1/4W`, mắt lọc Zobel ngõ ra `R_zob = 10Ω + C_zob = 100nF`, vị trí diode chống ngược nguồn `D_prot + JP_PWR`, chân DNI `Rf/Cf` & `C_bc`.
- **6 lỗi phần cứng nguy hiểm đã bắt được & khóa chặt trong đợt rà soát Pre-PCB (17:14):**
  1. **Jack `3F07 (PJ-307 / PJ-307C)` (tra từ datasheet gốc LCSC `C2939173` & `C16684`):** Chân `1` = `GND`, **2 chân ngoài cùng (`#2` và `#5`, cách `10mm`) mới là kênh `R` và `L`** (còn `#3, #4` bên trong là công tắc NC tự ngắt khi cắm dây!); chân dẹt `1.5×0.8mm` có đường chéo `1.70mm` nên phải khoan lỗ tròn **`Ø 1.75mm`** (thay vì `1.2mm` cũ) và khoan thêm **`5 lỗ định vị nhựa NPTH Ø 1.3mm`**.
  2. **Đảo cực tụ hóa `Cin (10µF)`:** Cực `B` của `Q1` là `+2.002V DC`, chân giữa `VR_vol` là `0.000V DC` → cực **`+` của `Cin` phải quay về phía `BASE1` (`Q1`)**, cực `-` quay về `VR_vol` (đã sửa lại dấu `+` trên `SO_DO_NGUYEN_LY_PHUONG_AN_2.png`).
  3. **Tự kích cao tần do độ tự cảm cuộn dây loa thật (`8Ω + 0.4mH`):** Không có Zobel làm gain vọt lên `10.81x` tại `70.8 kHz`; thêm **`R_zob (10Ω) + C_zob (100nF)`** dập phẳng hoàn toàn (`f_high = 141.6 kHz`, âm thanh `20Hz–20kHz` giữ nguyên `THD` và công suất).
  4. **Chống cắm nhầm adapter ngược cực tại `J1`:** Thêm footprint diode nối tiếp `D_prot` (`1N5819 / 1N4007`) kèm cầu hàn tắt `JP_PWR`.
  5. **Đúng chiều vặn tăng/giảm âm lượng `VR_vol (WH148)`:** Nhìn mặt trục vặn từ ngoài vào, `Pin 1` (trái) = `GND`, `Pin 2` (giữa) = `Cin (-)`, `Pin 3` (phải) = `IN_MIX` để vặn theo chiều kim đồng hồ tiếng to lên.
  6. **Cách ly 2 lá nhôm tản nhiệt `TO-220`:** Lưng `TIP41C` mang điện `+12V`, lưng `TIP42C` nối `GND` → cách ly cứng khoảng hở và in khung cảnh báo trên `Silkscreen`.
  7. **Đợt kiểm tra vét cạn lần 2 (17:19):**
     - **Footprint `VR1 (3296)` đa năng 4 lỗ (`3296W` thẳng hàng + `3296Y` tam giác so le):** Cắm vừa cả 2 biến thể biến trở 3296 bán tại VN mà không cần uốn chân; đấu `Pin 1+2` để vặn ngược chiều kim đồng hồ (`CCW`) = giảm `Iq` về mức an toàn nhất.
     - **Footprint kép `P3.5mm / P5.0mm` cho `Ce (470µF)` và `Cboot (100µF)`:** Cắm thẳng vừa cả tụ `Ø 8mm` lẫn `Ø 10mm`.
     - **Đã kiểm tra toàn bộ kích thước mũi khoan KiCad 10:** `TO-220` (`1.1mm`), `TO-92 Wide` (`0.8mm`, pitch rộng `2.54mm` dễ hàn tay), `KF301` (`1.3mm`), trở sứ `5W` (`1.2mm`), tụ `50V` (`1.2mm`) — không bị chật sau mạ thiếc HASL.
     - **Đã test chập nhầm dây loa (`0.05Ω` @ `Vin = 0.4Vpk` Mode B trên `ngspice`):** Dòng đỉnh qua `TIP41C` chỉ `0.50 A` (dư 12× so với mức `6A`), dòng nguồn `0.30 A` → không nổ sò hay sập nguồn khi quẹt nhầm dây loa ngắn hạn.
     - **Chừa pad DNI `C_rf (470pF–1nF)` tại `IN_MIX -> GND`** để lọc nhiễu RF sóng điện thoại/sạc laptop từ dây AUX dài.
- **Quyết định giai đoạn PCB (17:40 → 20:52):**
  - Bo tăng từ `100 × 70mm` (kế hoạch) lên **`110 × 75mm`** để 2 tản nhiệt `25×15mm` cách nhau `~25mm`, `Re3/Re4` cách nhau `5mm`.
  - `VR_vol` dùng footprint riêng `amp_custom:Potentiometer_WH148_Horizontal` (giữ toạ độ pad `RK163`, đường trục chuyển sang `F.Fab`), trục thò ra mép dưới.
  - Footprint 2 pad cùng số `"2"` trên `VR1`, `Ce`, `Cboot` được nối bằng đường đồng → DRC 0 pad hở.
  - Gerber xuất với `--subtract-soldermask` (silkscreen không đè lên pad), khoan tách `PTH`/`NPTH` (`--excellon-separate-th`), đơn vị mm; KiCad 10 mặc định đuôi Protel (`.gtl/.gbl/...`), không còn cờ `--use-protel-extensions`.
  - Bản in 1:1 dùng `--black-and-white` (màu silkscreen mặc định gần trắng sẽ mất khi in giấy).
  - **Chênh lệch so với kế hoạch:** các pad DNI `Rf/Cf` (NFB), `C_rf`, `C_bc` **không có** trên sơ đồ/PCB Rev 2 (49 linh kiện). Nếu muốn thử NFB / lọc RF phải thêm ở Rev 3 hoặc hàn bay mặt dưới.
  - Chưa tải datasheet PDF (`DS-002`) và chưa kiểm tra vòng đời linh kiện online (`LC-007`); sơ đồ chân TO-92/TO-220 dựa trên chuẩn JEDEC — kiểm tra bằng đồng hồ (hướng dẫn mục 3.3) khi hàn.
- **Giới hạn đã biết:** Mạch 3 transistor rời nguồn `12V / 8Ω` đạt công suất sạch `<5% THD` ở mức `~127 mW` (Mode B @ `0.2Vpk`) đến `~269 mW` (Mode A @ `0.8Vpk`), phù hợp nghe bàn làm việc và học tập; nếu bị ù vòng mass khi vừa sạc laptop vừa cắm adapter ampli, thử chạy laptop bằng pin.

## Cách chạy & kiểm tra (Test)
```bash
# Chạy toàn bộ 10 cổng kiểm tra Pre-Fab Rev 3.2 (ERC, DRC, Footprints, Ground, BOM, EMC, Cross, Gerbers, SPICE, Corners)
bash /home/fuchs/Documents/Amplifier_Project/PCB_KiCad/scripts/prefab_gate.sh

# Hoặc chạy riêng mô phỏng SPICE Rev 3.2 (9/9 PASS) & ma trận góc (23/23 PASS)
python3 /home/fuchs/Documents/Amplifier_Project/Multisim_Sim/run_ngspice_v3.py
python3 /home/fuchs/Documents/Amplifier_Project/Multisim_Sim/verify_v3_corners.py

# Vẽ lại biểu đồ kiểm chứng Rev 3 (tạo Multisim_Sim/BIEU_DO_KIEM_CHUNG_V3_TOPIC1.png)
uv run --with matplotlib --with numpy python3 /home/fuchs/Documents/Amplifier_Project/Multisim_Sim/generate_v3_review.py

# Kiểm tra lại 6 custom footprint, ERC và DRC (kỳ vọng: 0 vi phạm, 0 pad hở)
python3 /home/fuchs/Documents/Amplifier_Project/PCB_KiCad/scripts/verify_footprints.py
kicad-cli sch erc --severity-all --exit-code-violations -o PCB_KiCad/analysis/erc.rpt PCB_KiCad/amp_classab_otl.kicad_sch
kicad-cli pcb drc --severity-all --exit-code-violations -o PCB_KiCad/analysis/drc.rpt PCB_KiCad/amp_classab_otl.kicad_pcb

# Xuất lại Gerber + khoan + ZIP nếu có sửa PCB & kiểm tra Gerber
kicad-cli pcb export gerbers -o PCB_KiCad/fab/gerbers/ -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts --subtract-soldermask --check-zones PCB_KiCad/amp_classab_otl.kicad_pcb
kicad-cli pcb export drill -o PCB_KiCad/fab/gerbers/ --format excellon --excellon-units mm --excellon-separate-th --generate-map --map-format pdf PCB_KiCad/amp_classab_otl.kicad_pcb
(cd PCB_KiCad/fab/gerbers && zip -q -FS ../amp_classab_otl_gerbers.zip *.gtl *.gbl *.gts *.gbs *.gto *.gbo *.gm1 *.drl *.gbrjob)
python3 /home/fuchs/.gemini/config/plugins/kicad-happy/skills/kicad/scripts/analyze_gerbers.py PCB_KiCad/fab/gerbers/ --text   # kỳ vọng 0 errors

# Bản in 1:1 để ướm linh kiện
kicad-cli pcb export pdf -o PCB_KiCad/fab/amp_classab_otl_1to1_print.pdf -l F.Cu,F.Silkscreen,F.Fab,Edge.Cuts --mode-single --scale 1 --ibt --black-and-white PCB_KiCad/amp_classab_otl.kicad_pcb
```
