# HƯỚNG DẪN HÀN LẮP & ĐO KIỂM — Ampli Class-AB OTL `19V` / `1W–8Ω` (Rev 3.2 — Đề tài 1)

> Bo mạch: `amp_classab_otl.kicad_pcb` (**Rev 3.2**) — 2 lớp, **110 × 75 mm**, dày 1.6 mm, **68 footprint** (100% hàn xuyên lỗ THT; `ERC 0 / DRC 0`, Star Ground tại `C_pwr−`, `B.Cu GND fill = 0.8996`, `40` via khâu GND `1.0/0.5 mm`, toàn bộ đường nhạy cảm `5 mV` đi trên `F.Cu`, `C_c2` nâng cấp sang `D10.0mm_P5.00mm NP`, lỗ chân chuẩn `0.90 mm`, vùng tản nhiệt `9 × 14 mm` sau `Q3_out`/`Q4_out` cách ly `>= 5.0 mm`).
> File gia công: [fab/amp_classab_otl_gerbers.zip](fab/amp_classab_otl_gerbers.zip) · Danh sách mua: [fab/BOM_MUA_LINH_KIEN_VN.csv](fab/BOM_MUA_LINH_KIEN_VN.csv) · Bản in 1:1: [fab/amp_classab_otl_1to1_print.pdf](fab/amp_classab_otl_1to1_print.pdf) · Kiểm toán Pre-Fab: [review/04_verification.md](review/04_verification.md).
> Thông số chuẩn lấy từ `ngspice` ([results_ngspice_v3.txt](../Multisim_Sim/results_ngspice_v3.txt), [results_verify_v3_corners.txt](../Multisim_Sim/results_verify_v3_corners.txt)) và tính tay Floyd ([TINH_TOAN_TAY_V3.md](../docs/TINH_TOAN_TAY_V3.md)).

**Quy ước hướng nhìn:** đặt bo **mặt chữ trắng (F.Silkscreen) hướng lên**, jack nguồn `J1` (`DC5525`) & đầu nối lab `JP_PWR` ở vùng nguồn, ngõ vào `J_IN_LAB` & jack `J2` (`3.5mm`) ở vùng tín hiệu nhỏ tách xa hai sò `TIP41C` / `TIP42C`, cầu đấu loa `TB1` ở bên phải, chiết áp `VR_vol` thò ra mép dưới. Hàng 7 điểm đo `TP1..TP7` gồm `TP_VCC`, `TP_GND`, `TP_IN`, `TP_C1`, `TP_BIAS`, `TP_MID`, `TP_OUT`.

---

## 0. Trước khi đặt mạch: in thử tỉ lệ 1:1 để ướm linh kiện & đo chân BJT

1. Mở `fab/amp_classab_otl_1to1_print.pdf`, in khổ **A4 ngang**, chọn **"Actual size / Kích thước thực / 100%"** (KHÔNG chọn "Fit to page").
2. Đo khung viền bo trên giấy: phải đúng **110 mm × 75 mm**.
3. Đặt thật các linh kiện lên bản in 1:1 để xác nhận vừa khít trước khi gửi xưởng:
   - Jack nguồn `DC5525` (`J1`), cọc nguồn lab `JP_PWR`, jack `3.5mm` (`J2`), `J_IN_LAB`, `VR_vol` (`WH148`), `VR1` (`3296W`/`3296Y`),
   - `C_pwr` (`Ø16 mm`), `Cout` (`Ø12.5–13 mm`), `C_c2` (`Ø10 mm P=5.0 mm` loại **NP**), `C_dec1`/`Ce1` (`Ø8–10 mm`), `Ce2` (**bắt buộc `Ø8 mm`**), `Cboot`/`C_fb`/`C_bias`,
   - 2 trở sứ `Re3`, `Re4` (`0.47Ω 5W`), `Re_buf` (`300Ω 1W`), cặp `TIP41C`/`TIP42C` kèm **2 tản nhiệt nhôm ốp lưng `9 × 14 mm` (`0.9 × 1.4 cm`)** đảm bảo khoảng cách quanh mỗi tản nhiệt `>= 5.0 mm`, và cầu đấu loa `TB1`.
4. **Đo xác nhận chân BJT bằng thang Diode đồng hồ vạn năng trước khi hàn:**
   - 3 con `2N2222A` (`Q1_pre`, `Q2_drv`, `Q2_buf`): mặt chữ `F.SilkS` đã in sẵn **`EBC`**. Kiểm bằng đồng hồ chắc chắn đúng chuẩn **`E-B-C`** (`PN2222ABU`); nếu mua nhầm loại `P2N2222A`/`BC547`/`C1815` (`C-B-E`) phải xoay ngược 180° (hoặc mua đúng `PN2222ABU`).
   - `TIP41C` (`Q3_out`) & `TIP42C` (`Q4_out`): chuẩn `1=B, 2=C(tab), 3=E`.

## 1. Đặt gia công mạch in (Thông số chốt xưởng VN)

Upload [fab/amp_classab_otl_gerbers.zip](fab/amp_classab_otl_gerbers.zip) lên xưởng gia công PCB tại Việt Nam hoặc JLCPCB với thông số chốt:
- **Số lớp / Vật liệu:** 2 lớp, **FR-4**, dày **1.6 mm**, kích thước **110 × 75 mm**.
- **Độ dày đồng / Bề mặt:** **1 oz** (`35 µm`), mạ **HASL** (ưu tiên Lead-Free HASL nếu xưởng có).
- **Màu sơn / Chữ in:** Phủ sơn **xanh lá** (Green Soldermask), chữ **trắng** (White Silkscreen).
- **Số lượng / Dịch vụ:** **5 mạch**, **KHÔNG PCBA / KHÔNG Stencil** (tất cả đều là linh kiện THT hàn tay; lỗ chuẩn nhỏ nhất đã nâng lên `0.90 mm`, via chuẩn `1.0 / 0.5 mm`).

---

## 2. Chuẩn bị & Danh sách linh kiện mới thêm / đổi ở Rev 3 (so với Rev 2)

> Dùng cột **Trạng thái** trong [fab/BOM_MUA_LINH_KIEN_VN.csv](fab/BOM_MUA_LINH_KIEN_VN.csv) để phân biệt **`Đã mua (giữ nguyên)`**, **`Mua thêm (Rev 3)`**, và **`Mua thêm (Rev 3.1)`**. Luôn đo lại từng điện trở bằng đồng hồ trước khi hàn.

- **Khối nguồn 19V & lọc tiền khuếch đại (`VCC -> VCC_PRE`):**
  - `D_prot`: **Chốt dùng `1N5819`** (`DO-41`, Schottky `1A / 40V`, `Vf ≈ 0.35 V` — đặt giữa `VCC_RAW` và `VCC` để bảo vệ ngược cực chung cho cả adapter `DC5525` lẫn PSU phòng lab `JP_PWR`, đồng thời giữ nguồn lab `15.0 V` sau diode còn `14.65 V` vẫn đạt `Pout = 1.014 W >= 1 W`). *Không dùng `1N4007` (sụt `~0.8 V` làm `15V` tụt dưới `1W`) hay `1N5404` (chân quá to với lỗ `1.1 mm`).*
  - `R_dec` = `1 kΩ` (1/4W), `C_dec1` = `470 µF` (≥25V), `C_dec2` = `100 nF`.
  - `R_LED`: **`2.7 kΩ`** 1/4W (nâng cấp cho nguồn `19V`, $P_{\text{diss}} = 107\,\text{mW} = 42.8\% \le 50\%$ của $0.25\,\text{W}$).
- **Khối ngõ vào lab (`JP_IN`) & lọc RF:**
  - `J_IN_LAB`: header 2 chân (`IN_5mV`, `GND`) đi tới chân 3 của jumper chọn ngõ **`JP_IN`** (`1-2: MUSIC / 2-3: LAB`). Khi gạt shunt vào **`2–3 (LAB)`**, tín hiệu `5 mVrms` đi thẳng vào `R_rf/C_rf` và **tách hoàn toàn chiết áp `VR_vol (B10K)`** để giữ đúng **`Zin = 19.08 kΩ`**.
  - `R_rf` = `1 kΩ`, `C_rf` = `330 pF`.
- **Tầng 1 tiền khuếch đại (`Q1_pre`, 2N2222A, chạy từ `VCC_PRE`):**
  - `R11` = `150 kΩ`, `R12` = `33 kΩ`, `Rc1` = `6.8 kΩ`, `Re1_unb` = `15 Ω`, `Re1_byp` = `1.8 kΩ`, `Ce1` = `470 µF`, `C_c1` = `10 µF`.
- **Tầng 2 khuếch đại áp (`Q2_drv`, 2N2222A) + Đệm Emitter (`Q2_buf`, 2N2222A):**
  - `R21` = `47 kΩ`, `R22` = `10 kΩ`, `Rc2` = `2.7 kΩ`, `Re2_unb` = `10 Ω`, `Re2_byp` = `820 Ω`, `Ce2` = `470 µF`, tụ bù Miller `C_m` = `68 pF` (nối giữa C và B của `Q2_drv`).
  - `Q2_buf` (`2N2222A`, $P_{D,\max} = 625\,\text{mW}$ — **tuyệt đối không thay bằng BJT công suất thấp hơn như `C1815` (400 mW) hay `BC547` (500 mW)** vì `Q2_buf` tiêu tán tĩnh `~301 mW`, vỏ nóng `65–75°C`), **`Re_buf` = `300 Ω / 1W`** (bắt buộc loại `1W` vì $P_{RMS} = 346.8\,\text{mW} = 34.7\%$ của $1\,\text{W}$, không dùng loại 1/4W hay 0.5W), tụ liên lạc **`C_c2` = `220 µF 25V` không phân cực (NP/BP)** *(tránh đảo cực DC `~±2V` khi điện trở sai số `±5%`)*.
- **Tầng công suất Class-AB & Hồi tiếp âm toàn cục (NFB):**
  - Cập nhật phân cực: `Rb1a` = `620 Ω`, `Rb1b` = `620 Ω`, `Rb2` = `1.3 kΩ`, `C_bias` = `47 µF` (nối giữa `BN` và `BP`), `R_vr_lim` = `10 Ω` (1/4W song song `VR1`).
  - Nhánh hồi tiếp âm AC (`SPK -> E1`): `R_fb` = `11 kΩ`, `C_fb` = `100 µF`.

---

## 3. Thứ tự hàn & Lưu ý sống còn

Hàn từ linh kiện **thấp đến cao**: điện trở 1/4W → diode (`D1`, `D2`, `D_prot = 1N5819` — chừa chân `D1/D2` hơi dài để áp lưng vào tản nhiệt `Q3_out/Q4_out` và bọc gen cách điện chân đồng) → tụ gốm/film (`330p`, `68p`, `100n`) → transistor TO-92 (`Q1_pre`, `Q2_drv`, `Q2_buf`) → biến trở `VR1` & LED & header (`J_IN_LAB`, `JP_IN`, `JP_PWR`) → tụ hóa (`Cin`, `C_c1`, `C_bias`, `Cboot`, `C_fb`, `C_c2 NP`, `Ce1`, `Ce2`, `C_dec1`, `Cout`, `C_pwr`) → `Re_buf` (`300Ω 1W`) & trở sứ `Re3/Re4` (`0.47Ω`) → cụm `TIP41C` / `TIP42C` kèm tản nhiệt rời (`15.24 mm` khoảng trống sau lưng mỗi sò) → jack/đầu nối (`J1` DC5525, `J2` 3.5mm, `VR_vol`, `TB1`).

### 3.1. Nguồn kép `J1` (`DC5525` `19V` adapter laptop) & `JP_PWR` (`15–19V` PSU phòng lab)
- Cả **adapter laptop 19V DC** (jack `J1 = DC5525`, 5.5×2.5 mm **tâm dương**) và **nguồn phòng lab 15–19V DC** (cắm qua `JP_PWR` trên net `VCC_RAW`) đều nối **trước** diode bảo vệ ngược cực **`D_prot = 1N5819`** trước khi vào tụ lọc `C_pwr` (`VCC`).
- **Không** cắm đồng thời cả hai nguồn cùng lúc. Qua `1N5819` (`Vf ≈ 0.35 V`): adapter `19.0 V` cho `VCC ≈ 18.65 V` (`Pout ≈ 1.168 W`); nguồn lab `15.0 V` cho `VCC ≈ 14.65 V` (**`Pout = 1.014 W >= 1.0 W`**, vẫn đạt chuẩn Đề tài 1 — ở `15V`, bán kỳ âm qua `Re_buf = 300 Ω` chạy sát ngưỡng kéo đáy nên `THD ≈ 1.50%`, bắt buộc dùng đúng `1N5819`, **tuyệt đối không thay bằng `1N4007`** vì sụt áp lớn làm tụt dưới `1.0 W`).

### 3.2. Chọn chế độ ngõ vào `JP_IN`: Đo kiểm phòng lab (`J_IN_LAB`) & Nghe nhạc (`J2` 3.5mm)
- **Đo kiểm phòng lab (`JP_IN` nối chân `2–3`):** Tín hiệu từ `J_IN_LAB` (`IN_5mV`, `GND`) đi thẳng qua `JP_IN` tới `R_rf/C_rf`, **tách hoàn toàn `VR_vol` (`B10K`) và `J2`** khỏi đường đo $\Rightarrow$ giữ nguyên **`Zin = 19.08 kΩ`** và `5.0 mV_rms` nguyên vẹn. Khi cắm jumper `2–3`, núm `VR_vol` không có tác dụng, tránh vặn nhầm làm sai số đo.
- **Nghe nhạc từ điện thoại/laptop (`JP_IN` nối chân `1–2`):** Tín hiệu từ `J2` (`3.5mm`) đi qua `R_mixL/R_mixR` (`1 kΩ`) và chiết áp âm lượng `VR_vol` (`B10K`) tới `R_rf`.

### 3.3. Cực tính tụ hóa & Chân transistor
- **`Cin` (`10 µF`):** Cực **`(+)` quay về phía `BASE1` (`Q1_pre`)** (`+2.97 V DC`), cực `(−)` quay về phía ngõ vào/RF (`0 V DC`).
- **`C_fb` (`100 µF`):** Cực **`(+)` quay về phía `E1` (`Q1_pre`)** (`+2.32 V DC`), cực `(−)` quay về phía `SPK` (`0 V DC`).
- **`C_c1` (`10 µF`):** Cực `(−)` về phía có điện áp thấp hơn (`BASE2` `+3.19 V`), cực `(+)` về `COL1` (`+9.00 V`).
- **`C_c2` (`220 µF 25V NP`):** Dùng **tụ hóa không phân cực (NP/BP)** nên cắm chiều nào cũng an toàn (triệt tiêu đảo cực khi sai số điện trở làm chênh áp `E_BUF–NX` dao động `±2 V`). **`Cout` (`1000 µF`)** cực `(+)` về `MID` (`+9.68 V`), `(−)` về `SPK` (`0 V`).
- **Chân `Q1_pre`, `Q2_drv`, `Q2_buf` (`2N2222A` TO-92):** kiểm tra chuẩn `E-B-C` (với loại `P2N2222A` chân `C-B-E` phải xoay ngược 180° — đo bằng thang diode trước khi hàn).
- **⚠️ `TIP41C` / `TIP42C` — Tản nhiệt RỜI, KHÔNG chạm nhau:** Lưng `TIP41C` mang điện **`+VCC` (`+19V`)**, lưng `TIP42C` nối **`GND` (`0V`)**. Nếu chạm nhau sẽ chập thẳng nguồn!

---

## 4. Kiểm tra NGUỘI (BẮT BUỘC trước khi cấp điện)

1. Soi mạch dưới đèn/kính: không cầu thiếc, cắt sạch chân thừa, kiểm tra lại chiều `D1`, `D2`, `D_prot`, `LED_PWR`, toàn bộ tụ hóa, và 5 transistor.
2. Đo thang $\Omega$ giữa `VCC` và `GND`: điện trở tăng dần lên hàng kΩ khi `C_pwr` nạp (không được `< 10 Ω`).
3. Đo thông mạch giữa **lưng `TIP41C`** và **lưng `TIP42C`**: tuyệt đối **không** thông mạch.
4. Đo `MID` với `GND` và `MID` với `VCC`: không chập `0 Ω`.
5. **⚠️ Vặn `VR1` NGƯỢC chiều kim đồng hồ (CCW) hết cỡ (~25 vòng)** về vị trí `0 Ω` trước khi bật nguồn lần đầu. Kiểm tra hai đầu `R_vr_lim` (`10 Ω`) đang đo được `~0 Ω`.

---

## 5. Cấp điện an toàn lần đầu (15V / 100 mA giới hạn dòng) & Bảng điện áp chuẩn (`19V` và `15V`)

1. **Chưa gắn loa / chưa cấp tín hiệu** (để hở `TB1` trong bước kiểm tra nguội có điện đầu tiên, hoặc dùng sau khi đã qua mốc kiểm tra dòng tĩnh). **Vặn `VR1` ngược chiều kim đồng hồ (CCW) hết cỡ về `~0 Ω`**.
2. Nối **nguồn lab `15.0 V` giới hạn dòng `100 mA`** vào **`JP_PWR`** (chú ý cực `+V`/`GND`, qua `D_prot = 1N5819`). *Tuyệt đối KHÔNG cắm adapter 19V trước khi bo vượt qua bước `15V / 100 mA`!*
3. Bật nguồn: `LED_PWR` sáng, nguồn lab không bị sập về chế độ `CC` (`Itot` không tải `~55 mA < 100 mA`). Đo kiểm ngay 3 test point chính:
   - **`TP1` (`TP_VCC`):** `~14.6–14.7 V DC` (sụt `~0.35 V` qua `1N5819`).
   - **`TP6` (`TP_MID`):** **`VCC / 2 ± 0.5 V`** (`~7.5–7.8 V DC` ở `15 V`).
   - **`TP5` (`TP_BIAS`):** `~7.5–7.8 V DC`. Lưu ý `Q2_buf` tiêu tán `~301 mW` nên hơi ấm (`65–75°C` ở `19 V`) là bình thường. Nếu `CC 100 mA` báo chập hoặc sò nóng gắt → tắt nguồn ngay.
4. Nới nhẹ giới hạn dòng lên `200 mA`, vặn `VR1` theo chiều kim đồng hồ (**CW**) thật chậm, đo sụt áp trên `Re3` (`0.47 Ω`) để chỉnh dòng tĩnh **`Iq` lên `25–30 mA`** (`V(Re3) = 11.8–14.1 mV`; mục tiêu `~9.1 mV` tại `15V`, `~13.3 mV` tại `19V` ở bước 6).
5. Sau khi `V(MID)` và `Iq` ổn định không trôi, mắc tải giả **`8 Ω` (≥ 2W)** vào `TB1`, cấp sin `5 mVrms @ 1 kHz` qua `J_IN_LAB` (`JP_IN` `2–3`), đo dạng sóng tại **`TP7` (`TP_OUT`)** bằng oscilloscope, rồi mới chuyển sang nguồn **`19 V`**.
6. Bảng điện áp DC tham chiếu tại net `VCC` (`19.00 V` và `15.00 V`):

| Điểm đo | Vai trò | Chuẩn `VCC = 19.0 V` | Chuẩn `VCC = 15.0 V` | Ghi chú kiểm tra |
| :--- | :--- | :---: | :---: | :--- |
| **`VCC`** | Nguồn chính (sau `D_prot`) | `19.00 V` | `15.00 V` | Nếu dùng adapter 19V qua `D_prot`: ~18.3–18.6 V |
| **`VCC_PRE`** | Nguồn lọc tiền khuếch đại | **`17.63 V`** | **`13.98 V`** | Sụt ~1.0–1.4 V qua `R_dec 1k` |
| **`BASE1`** | Cực B `Q1_pre` | `2.97 V` | `2.36 V` | Lệch ±10% chấp nhận được |
| **`E1`** | Cực E `Q1_pre` | `2.32 V` | `1.72 V` | $V_{B1} - V_{E1} \approx 0.65\,\text{V}$ |
| **`COL1`** | Cực C `Q1_pre` | **`9.00 V`** | **`7.59 V`** | Vùng tích cực (`Vce1 ~ 6.7V @ 19V`) |
| **`BASE2`** | Cực B `Q2_drv` | `3.19 V` | `2.52 V` | — |
| **`E2`** | Cực E `Q2_drv` | `2.52 V` | `1.86 V` | $V_{B2} - V_{E2} \approx 0.67\,\text{V}$ |
| **`COL2`** | Cực C `Q2_drv` | **`10.41 V`** | **`8.62 V`** | — |
| **`E_BUF`** | Cực E đệm `Q2_buf` | **`9.67 V`** | **`7.89 V`** | Sụt ~0.73 V dưới `COL2` |
| **`NX`** | Nút phân cực AC vào Class-AB | `9.66 V` | `7.63 V` | — |
| **`MID`** | Điểm giữa ngõ ra (trước `Cout`) | **`9.68 V`** | **`7.65 V`** | Phải nằm trong `VCC/2 ± 0.5 V` |
| **`SPK`** | Ngõ ra loa (sau `Cout`) | **`0.00 V DC`** | **`0.00 V DC`** | `< 0.05 V`; nếu có DC vài vôn → kiểm `Cout` |

---

## 6. Quy trình cân chỉnh dòng tĩnh `Iq` qua `Re3` (`0.47 Ω`) bằng `VR1`

Đo gián tiếp bằng đồng hồ thang **DC 200 mV** kẹp hai đầu điện trở **`Re3` (`0.47 Ω`)**:
$$I_q\,(\text{mA}) = \frac{V_{Re3}\,(\text{mV})}{0.47}$$

1. Tại `VR1 = 0 Ω` (vặn hết CCW): `Iq` khoảng `~24.7 mA @ 19V` (`~11.6 mV` trên `Re3`).
2. Vặn `VR1` **từ từ theo chiều kim đồng hồ (CW) từng `1/10` – `1/4` vòng** tới giá trị thiết kế **`VR1 ≈ 2 Ω`** *(lưu ý: `VR1 = 1 kΩ` 25 vòng có độ nhạy `~40 Ω/vòng`, nên điểm `2 Ω` nằm trong **`< 1/10` vòng đầu tiên**; nhờ có `R_vr_lim = 10 Ω` song song nên mạch an toàn tuyệt đối không cháy sò, nhưng nếu muốn vặn chỉnh mượt hơn ở khoảng `28 mA`, có thể thay `VR1` sang loại **`50 Ω` hoặc `100 Ω`** cùng vỏ `3296W/Y` và vẫn giữ `R_vr_lim = 10 Ω`)*:
   - Ở `VCC = 19V`: mục tiêu **`V(Re3) ≈ 13.3 mV`** ($\Rightarrow I_q \approx \mathbf{28.2\,\text{mA}}$).
   - Ở `VCC = 15V`: mục tiêu **`V(Re3) ≈ 9.1 mV`** ($\Rightarrow I_q \approx \mathbf{19.5\,\text{mA}}$).
3. Chạy không tín hiệu 10–15 phút cho tản nhiệt ổn định rồi đo lại. Nhờ `D1`/`D2` và `R_vr_lim = 10 Ω`, dù `VR1` bị hở hoặc vặn kịch `1000 Ω`, dòng tĩnh vẫn bị khóa an toàn ở mức **`<= 49.3 mA`** (`~23.2 mV` trên `Re3` @ `19V, 65°C`).

---

## 7. Quy trình đo kiểm Đề tài 1 bằng máy phát hàm (`5 mV_rms`, `1 kHz`, tải `8 Ω`)

1. Nối tải giả **`8 Ω`** vào `TB1` và kẹp đầu đo dao động ký / vôn-kế AC RMS song song với tải `8 Ω` tại `SPK`.
2. **Gạt jumper `JP_IN` sang chân `2–3` (`LAB`)**, rồi nối máy phát hàm vào **`J_IN_LAB`** (`IN_5mV`, `GND`). Đặt sóng sin **`1 kHz`**, biên độ **`5.0 mV_rms`** (`14.1 mV_pp` hoặc `7.07 mV_pk` — nếu máy phát không chỉnh xuống 5 mV trực tiếp, dùng bộ suy hao `20 dB` / `40 dB` và đo kiểm lại biên độ thực tại `J_IN_LAB`).
3. Kiểm tra ngõ ra tại `SPK` trên tải `8 Ω`:
   - **Nguồn `19V` (`DC5525` / PSU):** $V_{\text{out,rms}} \approx \mathbf{3.06\,\text{V}_{\text{rms}}}$ ($P_{\text{out}} \approx \mathbf{1.17\,\text{W}} \ge 1.0\,\text{W}$), sóng sin sạch không xén đỉnh ($\text{THD} \approx 0.47\%$).
   - **Nguồn `15V` (PSU phòng lab qua `JP_PWR` + `D_prot = 1N5819`):** sau diode còn `~14.65 V`, đạt $V_{\text{out,rms}} \approx \mathbf{2.85\,\text{V}_{\text{rms}}}$ ($P_{\text{out}} \approx \mathbf{1.014\,\text{W}} \ge 1.0\,\text{W}$, còn `2.90 Vrms / 1.05 W` là mức chuẩn nếu cấp `15.00 V` trực tiếp sau diode).
4. Kiểm tra dải thông `-3 dB`: quét tần số từ `20 Hz` tới `20 kHz` giữ nguyên mức vào `5 mV_rms` (hoặc nhỏ hơn để tránh xén đỉnh), xác nhận suy hao tại `30 Hz` và `20 kHz` nhỏ hơn `3 dB` (mô phỏng đạt `fL ≈ 21.6 Hz`, `fH ≈ 63.9–74.1 kHz`).
5. Ghi toàn bộ số đo thực tế vào cột **`Đo thực tế`** của [docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md](../docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md).
