# Hướng Dẫn Vẽ & Mô Phỏng NI Multisim 14.3 — Rev 3.1 (Đề tài 1: `1W / 8Ω`, `Vin = 5 mVrms`, `VCC = 19V & 15V`)

> **Tham chiếu chuẩn Rev 3.1:**
> - Netlist SPICE chuẩn: [amp_classAB_v3_topic1.cir](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/amp_classAB_v3_topic1.cir)
> - Sơ đồ nguyên lý KiCad A3 (6 khối): [amp_classab_otl.kicad_sch](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/amp_classab_otl.kicad_sch) ([amp_classab_otl.svg](file:///home/fuchs/Documents/Amplifier_Project/PCB_KiCad/analysis/amp_classab_otl.svg))
> - Bản đồ bố trí Multisim 6 khối: [SO_DO_BO_TRI_MULTISIM_V3.png](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/SO_DO_BO_TRI_MULTISIM_V3.png)

---

## 1. Môi trường chạy & Cách thực hiện tối ưu

* **Môi trường đã xác nhận:** NI Multisim 14.3 đang chạy trên Ubuntu Linux qua Wine (`WINEPREFIX=/home/fuchs/Documents/Codex/multisim-wine`, mở bằng `/home/fuchs/Documents/Codex/2026-11-14/thu/outputs/mo-multisim.sh`).
* **Lưu ý khi nhập file `.cir`:** Multisim hiện đang mở tab `amp_classAB_v3_topic1 *` nhập từ `.cir`, nhưng file `.cir` không có tọa độ X/Y nên linh kiện bị rải lộn xộn, chèn thêm nguồn `0V` giả (`VITOT`, `VIQ`), biến `RVR1` thành điện trở cố định và tụ hóa không hiện cực tính.
* **Cách làm sạch đẹp tương đương bản KiCad (`Khuyên dùng`):**
  1. Nhấn **`Ctrl + N`** tạo trang vẽ mới sạch sẽ, lưu ngay thành **`Z:\home\fuchs\Documents\Amplifier_Project\Multisim_Sim\amp_classAB_v3_topic1.ms14`** (`Ctrl + S`).
  2. Mở ảnh [SO_DO_BO_TRI_MULTISIM_V3.png](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/SO_DO_BO_TRI_MULTISIM_V3.png) song song và vẽ lần lượt **6 khối từ Trái → Phải**, dùng **`Place > Connectors > On-page connector`** đặt tên **`VCC`** và **`VCC_PRE`** kèm **`GROUND`** cục bộ để không phải kéo dây nguồn/mass cắt ngang màn hình *(KHÔNG dùng `POWER_SOURCES > VCC` vì trong Multisim đó là nguồn cố định `5.0 V`)* .
  3. *(Tùy chọn)* Sau khi lưu `.ms14`, có thể dùng COM API (`MultisimInterface.MultisimApp` trong Wine) để tự động chạy lại mô phỏng hoặc xuất ảnh mạch báo cáo.

> **Quy tắc an toàn:** Luôn nhấn **Stop** (nút vuông đỏ) trước khi thêm, xóa, nối dây hoặc sửa giá trị linh kiện.

---

## 2. Bảng tra linh kiện đầy đủ trên Multisim (`Ctrl + W` / `Place > Component`)

Chọn **Database: `Master Database`**. Nếu tìm cây thư mục chậm, gõ thẳng mã vào ô **Component** (khi đó chọn `Group: All groups`).

### Khối 1: Nguồn & Lọc nguồn tiền khuếch đại
| Ký hiệu | Group | Family | Component | Giá trị & Lưu ý cực tính |
| :--- | :--- | :--- | :--- | :--- |
| **`V1`** | `Sources` | `POWER_SOURCES` | `DC_POWER` | Đặt **`19 V`** (chế độ danh định), sau đó đổi **`15 V`** (nguồn lab) để đo đối chiếu. |
| **`VCC`** | *(Menu `Place > Connectors`)* | — | `On-page connector` | Đặt tên **`VCC`**. **Không dùng `POWER_SOURCES > VCC`** vì biểu tượng đó tự ép áp `5.0 V`! |
| **`VCC_PRE`** | *(Menu `Place > Connectors`)* | — | `On-page connector` | Đặt tên **`VCC_PRE`**, nối sau `R_dec` để cấp cho Khối 3 (`Q1_pre`). |
| **`GND`** | `Sources` | `POWER_SOURCES` | `GROUND` | Đặt cục bộ dưới mỗi nhánh mass (Multisim tự nối chung tất cả `GROUND`). |
| **`C_pwr`** | `Basic` | `CAP_ELECTROLIT` | `2200uF` | **`+` nối `VCC`**, `-` nối `GND`. |
| **`C_dec`** | `Basic` | `CAPACITOR` | `100nF` | Tụ gốm không phân cực, nối `VCC ↔ GND`. |
| **`R_dec`** | `Basic` | `RESISTOR` | `1k` | Nối giữa `VCC` và `VCC_PRE`. |
| **`C_dec1`** | `Basic` | `CAP_ELECTROLIT` | `470uF` | **`+` nối `VCC_PRE`**, `-` nối `GND`. |
| **`C_dec2`** | `Basic` | `CAPACITOR` | `100nF` | Tụ gốm không phân cực, nối `VCC_PRE ↔ GND`. |

### Khối 2: Ngõ vào & Lọc nhiễu RF
| Ký hiệu | Group | Family | Component | Giá trị & Lưu ý cực tính |
| :--- | :--- | :--- | :--- | :--- |
| **`XFG1`** | *(Thanh Instruments)* | — | `Function Generator` | **Sine**, `Freq = 1 kHz`, **`Amplitude = 7.071 mVp`** *(tức `5 mV_rms`)*, `Offset = 0 V`. Chân `+` nối `IN_LAB`, `COM` nối `GND`. |
| **`R_rf`** | `Basic` | `RESISTOR` | `1k` | Nối `IN_LAB` → `IN_RF`. |
| **`C_rf`** | `Basic` | `CAPACITOR` | `330pF` | Nối `IN_RF ↔ GND`. |
| **`Cin`** | `Basic` | `CAP_ELECTROLIT` | `10uF` | **`+` quay về `BASE1`**, `-` quay về `IN_RF` (vì `V(BASE1) = +2.97 V > 0 V`). |

### Khối 3: Tầng 1 — Tiền khuếch đại (`Q1_pre`)
| Ký hiệu | Group | Family | Component | Giá trị & Lưu ý cực tính |
| :--- | :--- | :--- | :--- | :--- |
| **`R11` / `R12`** | `Basic` | `RESISTOR` | `150k` / `33k` | `R11`: `VCC_PRE ↔ BASE1`; `R12`: `BASE1 ↔ GND`. |
| **`Q1_pre`** | `Transistors` | `BJT_NPN` | `2N2222A` | C: `COL1`, B: `BASE1`, E: `E1`. |
| **`Rc1`** | `Basic` | `RESISTOR` | `6.8k` | `VCC_PRE ↔ COL1`. |
| **`Re1_unb` / `Re1_byp`** | `Basic` | `RESISTOR` | `15` / `1.8k` | `Re1_unb`: `E1 ↔ E1B`; `Re1_byp`: `E1B ↔ GND`. |
| **`Ce1`** | `Basic` | `CAP_ELECTROLIT` | `470uF` | **`+` nối `E1B`**, `-` nối `GND`. |
| **`C_c1`** | `Basic` | `CAP_ELECTROLIT` | `10uF` | **`+` nối `COL1`** (`9.00 V`), `-` nối `BASE2` (`3.19 V`). |

### Khối 4: Tầng 2 — Khuếch đại điện áp (`Q2_drv`) & Đệm EF (`Q2_buf`)
| Ký hiệu | Group | Family | Component | Giá trị & Lưu ý cực tính |
| :--- | :--- | :--- | :--- | :--- |
| **`R21` / `R22`** | `Basic` | `RESISTOR` | `47k` / `10k` | `R21`: `VCC ↔ BASE2`; `R22`: `BASE2 ↔ GND`. |
| **`Q2_drv`** | `Transistors` | `BJT_NPN` | `2N2222A` | C: `COL2`, B: `BASE2`, E: `E2`. |
| **`Rc2`** | `Basic` | `RESISTOR` | `2.7k` | `VCC ↔ COL2`. |
| **`C_m`** | `Basic` | `CAPACITOR` | `68pF` | Tụ bù Miller nối `COL2 ↔ BASE2`. |
| **`Re2_unb` / `Re2_byp`** | `Basic` | `RESISTOR` | `10` / `820` | `Re2_unb`: `E2 ↔ E2B`; `Re2_byp`: `E2B ↔ GND`. |
| **`Ce2`** | `Basic` | `CAP_ELECTROLIT` | `470uF` | **`+` nối `E2B`**, `-` nối `GND`. |
| **`Q2_buf`** | `Transistors` | `BJT_NPN` | `2N2222A` | Tầng đệm EF: C nối thẳng `VCC`, B nối `COL2`, E nối `E_BUF`. |
| **`Re_buf`** | `Basic` | `RESISTOR` | `300` | `E_BUF ↔ GND` (thực tế dùng loại `1W`). |
| **`C_c2`** | `Basic` | `CAPACITOR` | **`220uF`** | **Dùng tụ KHÔNG phân cực (`CAPACITOR`)**, nối `E_BUF ↔ NX` (vì `V(E_BUF) ≈ V(NX) ≈ 9.66 V`). |

### Khối 5: Tầng công suất Class-AB Bootstrap (`Q3_out`, `Q4_out`)
| Ký hiệu | Group | Family | Component | Giá trị & Lưu ý cực tính |
| :--- | :--- | :--- | :--- | :--- |
| **`Rb1a` / `Rb1b`** | `Basic` | `RESISTOR` | `620` / `620` | `Rb1a`: `VCC ↔ BBOOT`; `Rb1b`: `BBOOT ↔ BN`. |
| **`Cboot`** | `Basic` | `CAP_ELECTROLIT` | `100uF` | **`+` nối `BBOOT`** (`14.67 V`), `-` nối `MID` (`9.68 V`). |
| **`D1`, `D2`** | `Diodes` | `DIODE` | `1N4148` | Quay thẳng đứng mũi tên chỉ xuống: `D1` (`BN → NX`), `D2` (`NY → BP`). |
| **`VR1`** | `Basic` | `POTENTIOMETER` | `1k` | Nối chân giữa (wiper) với 1 chân bìa. Đặt `Key = A`, `Increment = 0.2%`, **khởi đầu `0.2%` (`2 Ω`)**. |
| **`R_vr_lim`** | `Basic` | `RESISTOR` | `10` | Mắc **song song** với `VR1` giữa `NX` và `NY` (khóa trần `Iq` an toàn). |
| **`C_bias`** | `Basic` | `CAP_ELECTROLIT` | `47uF` | **`+` nối `BN`** (`10.33 V`), `-` nối `BP` (`8.97 V`). |
| **`Rb2`** | `Basic` | `RESISTOR` | `1.3k` | `BP ↔ GND`. |
| **`Q3_out`** | `Transistors` | `BJT_NPN` | `TIP41C` | C nối `VCC` *(qua ampe kế `XMM3`)*, B nối `BN`, E nối `EN`. |
| **`Re3` / `Re4`** | `Basic` | `RESISTOR` | `0.47` / `0.47` | `Re3`: `EN ↔ MID`; `Re4`: `MID ↔ EP`. |
| **`Q4_out`** | `Transistors` | `BJT_PNP` | `TIP42C` | Dùng `Alt + Y` lật dọc sao cho **Emitter (có mũi tên) ở trên nối `EP`**, Collector ở dưới nối `GND`, B nối `BP`. |

### Khối 6: Ngõ ra OTL, Zobel, Tải & Hồi tiếp âm toàn cục (NFB)
| Ký hiệu | Group | Family | Component | Giá trị & Lưu ý cực tính |
| :--- | :--- | :--- | :--- | :--- |
| **`Cout`** | `Basic` | `CAP_ELECTROLIT` | `1000uF` | **`+` nối `MID`** (`9.68 V`), `-` nối `SPK` (`0 V`). |
| **`R_zob` / `C_zob`** | `Basic` | `RESISTOR` / `CAPACITOR` | `10` / `100nF` | Nối tiếp nhau từ `SPK → ZOB → GND`. |
| **`RL`** | `Basic` | `RESISTOR` | `8` | Tải loa chuẩn `8 Ω`, nối `SPK ↔ GND`. |
| **`R_fb`** | `Basic` | `RESISTOR` | `11k` | Nối `SPK → FB_N`. |
| **`C_fb`** | `Basic` | `CAP_ELECTROLIT` | `100uF` | **Cực `+` quay về phía `E1`** (`2.32 V`), **cực `-` nối `FB_N`** (`0 V`). |

---

## 3. Trình tự vẽ & kiểm tra nhanh từng khối (Khuyên làm theo thứ tự)

1. **Đặt tên Net quan trọng (nhấp đúp dây → `Net name`):** `VCC`, `VCC_PRE`, `IN_LAB`, `BASE1`, `E1`, `COL1`, `BASE2`, `COL2`, `E_BUF`, `BBOOT`, `BN`, `NX`, `NY`, `BP`, `MID`, `SPK`, `FB_N`.
2. **Bước 1 (Khối 1):** Vẽ nguồn `V1 = 19V`, tụ lọc và `R_dec` → đặt `VCC`, `VCC_PRE`. Bấm `F5` kiểm tra: `V(VCC) = 19.00 V`, `V(VCC_PRE) ≈ 17.63 V`.
3. **Bước 2 (Khối 2 + 3, chưa gắn `C_fb` và `C_c1`):** Bấm `F5` kiểm tra điểm tĩnh Tầng 1: `V(BASE1) ≈ 2.97 V`, `V(E1) ≈ 2.32 V`, `V(COL1) ≈ 9.00 V`.
4. **Bước 3 (Khối 4, chưa gắn `C_c2`):** Bấm `F5` kiểm tra điểm tĩnh Tầng 2: `V(BASE2) ≈ 3.19 V`, `V(COL2) ≈ 10.41 V`, `V(E_BUF) ≈ 9.67 V`.
5. **Bước 4 (Khối 5 + 6 + `C_c1`, `C_c2`):** Kiểm tra `VR1 = 0.2% (~2 Ω)` → gắn `XMM3` đo dòng nhánh Collector `Q3_out`. Bấm `F5`: kiểm tra `V(MID) ≈ 9.5–9.7 V` và chỉnh nhẹ `VR1` nếu cần để **`Iq ≈ 25–30 mA`** (lưu ý model bán dẫn mặc định của Multisim có thể khác nhẹ model trong `.cir`, nên chỉnh `VR1` theo `XMM3` là chuẩn nhất).
6. **Bước 5 (Nối vòng hồi tiếp `R_fb + C_fb`):** Nhớ **cực `+` của `C_fb` nối vào `E1`**, nối dây từ `SPK` qua `R_fb (11k)` → `C_fb (100uF)` → `E1`.

---

## 4. Thiết lập máy đo & Xuất đồ thị báo cáo (`19V` và `15V`)

### 4.1. Chạy trực quan bằng Instruments (`F5`)
* **`XFG1`:** Sine, `1 kHz`, **`7.071 mVp`** (`= 5 mV_rms`), Offset `0 V`.
* **`XSC1` (4-Channel Oscilloscope):** Timebase `500 µs/div`; ChA (`IN_LAB`, AC, `5 mV/div`), ChB (`COL1`, AC, `50 mV/div`), ChC (`MID`, DC, `5 V/div`), ChD (`SPK`, AC, `2 V/div`).
* **`XMM1`..`XMM4`:** `XMM1` (`MID`, V DC), `XMM2` (`COL1`, V DC), `XMM3` (nối tiếp `VCC → C(Q3_out)`, A DC đo `Iq`), `XMM4` (nối tiếp sau `+V1`, A DC đo `Itot`).
* **`XWM1` (Wattmeter):** Mắc cuộn dòng `I+/I-` nối tiếp vào tải `RL` (giữa `Cout(-)` và `RL`), cuộn áp `V+/V-` song song `SPK ↔ GND` để đọc thẳng **`Pout (W)`**.
* **`XDA1` (Distortion Analyzer):** Nối `SPK ↔ GND`, đặt `Fundamental Freq = 1000 Hz`, chọn **`THD (%)`**.
* **`XBP1` (Bode Plotter):** `IN(+)` nối `IN_LAB`, `OUT(+)` nối `SPK`, chân `-` nối `GND`; chế độ `Magnitude`, trục ngang `Log` `1 Hz – 1 MHz`, trục dọc `-20 dB – +70 dB`.

### 4.2. Xuất đồ thị sắc nét chèn báo cáo (`Simulate > Analyses and Simulation`)
1. **DC Operating Point:** Chọn `V(vcc_pre)`, `V(base1)`, `V(e1)`, `V(col1)`, `V(base2)`, `V(col2)`, `V(e_buf)`, `V(mid)` → **Simulate**.
2. **Transient Analysis:** `Start = 0`, `End = 0.02 s` (`20 ms`), `Maximum time step (TMAX) = 1e-5` (`10 µs`), Output: `V(in_lab)`, `V(spk)` → **Simulate** → zoom vùng `15 ms – 20 ms` rồi **Export/Save Image** từ Grapher.
3. **AC Sweep:** `1 Hz` đến `1 MHz`, `Decade`, `100 points/decade`, Vertical: `Decibel`, Output: `V(spk)` → **Simulate** → dùng con trỏ (`Cursors`) đọc đỉnh gain (dB) và hai điểm `-3 dB` (`fL`, `fH`).
4. **Fourier Analysis:** `Fundamental = 1000 Hz`, `Harmonics = 9`, Output: `V(spk)` → **Simulate** để đọc `THD (%)`.
5. **Lặp lại cho nguồn lab `V1 = 15 V`:** Đổi `V1` từ `19 V` sang `15 V`, giữ nguyên `XFG1 = 7.071 mVp @ 1 kHz` và chạy lại 4 phép đo trên.

---

## 5. Bảng ghi kết quả đối chiếu Multisim 14.3 vs `ngspice` (Rev 3.1)

| Thông số đo | `ngspice` (`19V`) | Multisim (`19V`) | `ngspice` (`15V`) | Multisim (`15V`) | Ghi chú |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `V(VCC_PRE)` (V) | `17.63 V` | `17.624 V` | `13.98 V` | `_____ V` | Khối 1 |
| `V(BASE1) / V(E1) / V(COL1)` (V) | `2.97 / 2.32 / 9.00 V` | `2.96 / 2.33 / 8.93 V` | `2.36 / 1.72 / 7.59 V` | `___ / ___ / ___ V` | Tầng 1 |
| `V(BASE2) / V(COL2) / V(E_BUF)` (V) | `3.19 / 10.41 / 9.67 V` | `___ / ___ / ___ V` | `2.52 / 8.62 / 7.89 V` | `___ / ___ / ___ V` | Tầng 2 + Đệm |
| `V(MID)` (V) | `9.68 V` | `_____ V` | `7.65 V` | `_____ V` | $\approx V_{CC}/2$ |
| Dòng tĩnh `Iq` (mA) | `28.24 mA` | `_____ mA` | `19.46 mA` | `_____ mA` | `XMM3` (khi `Vin=0`; có tải `1.06W`: `179.9 mA`) |
| Tổng dòng `Itot` (mA) | `72.19 mA` | `_____ mA` | `54.67 mA` | `_____ mA` | `XMM1` (khi `Vin=0`; có tải `1.06W`: `223.8 mA`) |
| `Vout_rms` @ `5 mVrms` (V) | `3.060 Vrms` | `~2.91 Vrms` | `2.897 Vrms` | `_____ Vrms` | Tính từ `Pout=1.061W / 8Ω` |
| Công suất ra loa `Pout` (`8 Ω`) | `1.170 W` | **`1.061 W`** | `1.049 W` | `_____ W` | `XWM1` (`>= 1.0 W` PASS) |
| Méo hài tổng `THD` (`1 kHz`) | `0.465 %` | **`0.549 %`** | `1.497 %` | `_____ %` | `XDA1` (`< 3.0 %` PASS) |
| Độ lợi `Av` (`1 kHz`) | `616.1 (55.79 dB)` | `_____ (___ dB)` | `592.8 (55.46 dB)` | `_____ (___ dB)` | `XBP1` / `AC Sweep` |
| Băng thông `-3 dB` (`fL .. fH`) | `22.3 Hz .. 70.7 kHz` | `___ Hz .. ___ kHz` | `22.3 Hz .. 63.0 kHz` | `___ Hz .. ___ kHz` | `XBP1` / `AC Sweep` |
