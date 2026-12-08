# PROGRESS

> Cập nhật lần cuối: 2026-12-08 12:36 (nhánh `rev3-topic1`)

## Mục tiêu
- **Rev 3 — Đề tài 1:** Thiết kế, kiểm chứng mô phỏng (`libngspice.so.0`), tính tay đối chiếu theo sách Floyd và hoàn thiện bộ file gia công PCB 2 lớp trên **KiCad 10** (`110 × 75 mm`) cho mạch khuếch đại âm thanh Class-AB OTL đạt **`Pout >= 1.0 W` / tải `8Ω` tại `Vin = 5 mV_rms` (`1 kHz`)**, nguồn **`19V DC`** (adapter laptop `DC5525` + PSU phòng lab `15V–19V` qua `JP_PWR` sau `D_prot`), cấu trúc **PA1 2 tầng CE `2N2222A` + đệm EF `Q2_buf` + hồi tiếp âm AC toàn cục + tầng công suất Class-AB `TIP41C/TIP42C`**, hỗ trợ cả ngõ đo **`J_IN_LAB`** và ngõ nghe nhạc **`J1` (3.5mm)**.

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

- [x] **Thiết kế & Kiểm toán PCB KiCad 10 Rev 3 (`Task 4`, commit `f9570d9`):**
  - Sơ đồ & PCB (`110.0 × 75.0 mm`, 2 lớp, `306` đường mạch, `6` via, GND zone 2 mặt): khớp 1:1 với `amp_classAB_v3_topic1.cir` (**67/67** linh kiện khớp nhau giữa Schematic, PCB và BOM).
  - Kiểm tra độc lập: `kicad-cli sch erc --exit-code-violations` **0 vi phạm**, `kicad-cli pcb drc --exit-code-violations` **0 vi phạm / 0 pad hở**, `verify_footprints.py` **6/6 PASS**, `analyze_gerbers.py` **0 lỗi**.
  - `JP_PWR` (lab PSU 15–19V) và `J1` (`DC5525` 19V) đều nằm sau `D_prot`; `R_LED = 2.7 kΩ` (`107 mW = 42.8% <= 50%`); `J_IN_LAB` nối thẳng `IN_MIX` (chân 3 `VR_vol`, bỏ qua `R_mixL/R_mixR`).
  - BOM [PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv](PCB_KiCad/fab/BOM_MUA_LINH_KIEN_VN.csv): **67 linh kiện** (`29 Mua thêm (Rev 3)`, `27 Đã mua (giữ nguyên)`, `11 Không cần mua` gồm `H1..H4`, `TP1..TP7`). Đã xuất lại Gerber ZIP, bản in 1:1 PDF, CPL CSV.

## Đang làm dở
- (Không còn) — toàn bộ mô phỏng SPICE, tính tay Floyd, biểu đồ, tài liệu báo cáo và file gia công PCB Rev 3 đã hoàn tất và kiểm toán xong.

## Việc tiếp theo
- [ ] In `PCB_KiCad/fab/amp_classab_otl_1to1_print.pdf` A4 ở **100%**, đo khung = `110 × 75 mm`, ướm thử linh kiện mới (`Re_buf 1W`, `J_IN_LAB`, `JP_PWR`, `C_dec1`, `Ce1`, `Ce2`, `C_c2`).
- [ ] Upload `fab/amp_classab_otl_gerbers.zip` (2 lớp, FR-4 1.6mm, 1oz, HASL) và mua **29 linh kiện** nhóm **`Mua thêm (Rev 3)`** theo `fab/BOM_MUA_LINH_KIEN_VN.csv`.
- [ ] Nhận bo → hàn & đo theo `PCB_KiCad/HUONG_DAN_HAN_VA_DO_KIEM.md`, ghi kết quả vào cột `Đo thực tế` của `docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md`.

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
# Chạy lại mô phỏng kiểm chứng Phương án 2 Rev 2
python3 /home/fuchs/Documents/Amplifier_Project/Multisim_Sim/run_ngspice_v2.py

# Vẽ lại ảnh sơ đồ nguyên lý & 4 biểu đồ kiểm chứng
uv run --with matplotlib --with numpy python3 /home/fuchs/Documents/Amplifier_Project/Multisim_Sim/generate_v2_review.py

# Kiểm tra lại PCB (kỳ vọng: 0 vi phạm, 0 pad hở) — chạy từ thư mục Amplifier_Project
kicad-cli sch erc --severity-all --exit-code-violations -o PCB_KiCad/analysis/erc.rpt PCB_KiCad/amp_classab_otl.kicad_sch
kicad-cli pcb drc --severity-all --exit-code-violations -o PCB_KiCad/analysis/drc.rpt PCB_KiCad/amp_classab_otl.kicad_pcb

# Xuất lại Gerber + khoan + ZIP nếu có sửa PCB
kicad-cli pcb export gerbers -o PCB_KiCad/fab/gerbers/ -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts --subtract-soldermask --check-zones PCB_KiCad/amp_classab_otl.kicad_pcb
kicad-cli pcb export drill -o PCB_KiCad/fab/gerbers/ --format excellon --excellon-units mm --excellon-separate-th --generate-map --map-format pdf PCB_KiCad/amp_classab_otl.kicad_pcb
(cd PCB_KiCad/fab/gerbers && zip -q -FS ../amp_classab_otl_gerbers.zip *.gtl *.gbl *.gts *.gbs *.gto *.gbo *.gm1 *.drl *.gbrjob)
python3 /home/fuchs/kicad-happy/skills/kicad/scripts/analyze_gerbers.py PCB_KiCad/fab/gerbers/ --text   # kỳ vọng 0 errors

# Bản in 1:1 để ướm linh kiện
kicad-cli pcb export pdf -o PCB_KiCad/fab/amp_classab_otl_1to1_print.pdf -l F.Cu,F.Silkscreen,F.Fab,Edge.Cuts --mode-single --scale 1 --ibt --black-and-white PCB_KiCad/amp_classab_otl.kicad_pcb
```
