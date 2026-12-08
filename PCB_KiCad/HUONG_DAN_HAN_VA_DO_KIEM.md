# HƯỚNG DẪN HÀN LẮP & ĐO KIỂM — Ampli Class-AB OTL `19V` / `1W–8Ω` (Rev 3 — Đề tài 1)

> Bo mạch: `amp_classab_otl.kicad_pcb` — 2 lớp, **110 × 75 mm**, dày 1.6 mm, **67 footprint** (100% hàn xuyên lỗ THT; `ERC 0 / DRC 0`).
> File gia công: [fab/amp_classab_otl_gerbers.zip](fab/amp_classab_otl_gerbers.zip) · Danh sách mua: [fab/BOM_MUA_LINH_KIEN_VN.csv](fab/BOM_MUA_LINH_KIEN_VN.csv) (`29 Mua thêm`, `27 Đã mua`, `11 Không cần mua`) · Bản in 1:1: [fab/amp_classab_otl_1to1_print.pdf](fab/amp_classab_otl_1to1_print.pdf)
> Thông số chuẩn lấy từ mô phỏng `ngspice` ([results_ngspice_v3.txt](../Multisim_Sim/results_ngspice_v3.txt), [results_verify_v3_corners.txt](../Multisim_Sim/results_verify_v3_corners.txt)) và tính tay Floyd ([TINH_TOAN_TAY_V3.md](../docs/TINH_TOAN_TAY_V3.md)).

**Quy ước hướng nhìn:** đặt bo **mặt chữ trắng (F.Silkscreen) hướng lên**, jack nguồn `J1` (`DC5525`) & đầu nối lab `JP_PWR` ở vùng nguồn, ngõ vào `J_IN_LAB` & jack `J2` (`3.5mm`) ở vùng tín hiệu nhỏ tách xa hai sò `TIP41C` / `TIP42C`, cầu đấu loa `TB1` ở bên phải, chiết áp `VR_vol` thò ra mép dưới. Hàng 7 điểm đo `TP1..TP7` gồm `TP_VCC`, `TP_GND`, `TP_IN`, `TP_C1`, `TP_BIAS`, `TP_MID`, `TP_OUT`.

---

## 0. Trước khi đặt mạch: in thử tỉ lệ 1:1 để ướm linh kiện

1. Mở `fab/amp_classab_otl_1to1_print.pdf`, in khổ **A4 ngang**, chọn **"Actual size / Kích thước thực / 100%"** (KHÔNG chọn "Fit to page").
2. Đo khung viền bo trên giấy: phải đúng **110 mm × 75 mm**.
3. Cắm thử chân các linh kiện kích thước đặc biệt:
   - Jack nguồn `DC5525`, cọc nguồn lab `JP_PWR`, jack `3.5mm` (5 chân + 5 chốt nhựa), `J_IN_LAB` (2 pin 2.54 mm), `VR_vol` (`WH148`), `VR1` (`3296W`/`3296Y`),
   - `C_pwr` 2200µF 25–50V, `Cout` 1000µF 25–50V, `C_dec1`/`Ce1`/`Ce2` 470µF, `Cboot`/`C_fb` 100µF, `C_c2` 220µF, `C_bias` 47µF,
   - 2 trở sứ `Re3`, `Re4` (0.47Ω 1W/5W), trở `Re_buf` (**300Ω 1W** — thân lớn hơn loại 1/4W), `TIP41C` / `TIP42C` **kèm tản nhiệt rời**, `TB1`.

## 1. Đặt gia công mạch in

Upload `fab/amp_classab_otl_gerbers.zip` lên JLCPCB hoặc xưởng mạch trong nước (FR-4 2 lớp, dày 1.6 mm, đồng 1 oz, phủ thiếc HASL, xanh lá chữ trắng, hàn tay không cần PCBA/stencil).

---

## 2. Chuẩn bị & Danh sách linh kiện mới thêm / đổi ở Rev 3 (so với Rev 2)

> Dùng cột **Trạng thái** trong [fab/BOM_MUA_LINH_KIEN_VN.csv](fab/BOM_MUA_LINH_KIEN_VN.csv) để phân biệt **`Đã mua (giữ nguyên)`** và **`Mua thêm (Rev 3)`**. Luôn đo lại từng điện trở bằng đồng hồ trước khi hàn.

- **Khối nguồn 19V & lọc tiền khuếch đại (`VCC -> VCC_PRE`):**
  - `D_prot`: `1N5404` hoặc `SS34` (**bắt buộc dùng**, đặt **trước** điểm nối chung của cả `DC5525` lẫn `JP_PWR` để bảo vệ ngược cực cho cả adapter laptop 19V lẫn PSU phòng lab 15–19V).
  - `R_dec` = `1 kΩ` (1/4W), `C_dec1` = `470 µF` (≥25V), `C_dec2` = `100 nF`.
  - `R_LED`: **`2.7 kΩ`** 1/4W (nâng cấp cho nguồn `19V`, $P_{\text{diss}} = 107\,\text{mW} = 42.8\% \le 50\%$ của $0.25\,\text{W}$).
- **Khối ngõ vào lab & lọc RF:**
  - `J_IN_LAB`: header 2 chân (`IN_5mV`, `GND`) nối **trực tiếp** vào đầu trên chiết áp `VR_vol` (`IN_MIX`, chân 3 — bỏ qua `R_mixL/R_mixR` để tín hiệu `5 mVrms` không bị chia đôi). **Khi đo với `J_IN_LAB`, vặn `VR_vol` hết cỡ CW (lớn nhất)** để tín hiệu đi thẳng vào mạch lọc RF (`R_rf = 1 kΩ`, `C_rf = 330 pF`) $\rightarrow$ `Cin` $\rightarrow$ `BASE1`.
  - `R_rf` = `1 kΩ`, `C_rf` = `330 pF`.
- **Tầng 1 tiền khuếch đại (`Q1_pre`, 2N2222A, chạy từ `VCC_PRE`):**
  - `R11` = `150 kΩ`, `R12` = `33 kΩ`, `Rc1` = `6.8 kΩ`, `Re1_unb` = `15 Ω`, `Re1_byp` = `1.8 kΩ`, `Ce1` = `470 µF`, `C_c1` = `10 µF`.
- **Tầng 2 khuếch đại áp (`Q2_drv`, 2N2222A) + Đệm Emitter (`Q2_buf`, 2N2222A):**
  - `R21` = `47 kΩ`, `R22` = `10 kΩ`, `Rc2` = `2.7 kΩ`, `Re2_unb` = `10 Ω`, `Re2_byp` = `820 Ω`, `Ce2` = `470 µF`, tụ bù Miller `C_m` = `68 pF` (nối giữa C và B của `Q2_drv`).
  - `Q2_buf` (`2N2222A`), **`Re_buf` = `300 Ω / 1W`** (bắt buộc loại `1W` vì $P_{RMS} = 346.8\,\text{mW} = 34.7\%$ của $1\,\text{W}$, không dùng loại 1/4W hay 0.5W), tụ liên lạc `C_c2` = `220 µF`.
- **Tầng công suất Class-AB & Hồi tiếp âm toàn cục (NFB):**
  - Cập nhật phân cực: `Rb1a` = `620 Ω`, `Rb1b` = `620 Ω`, `Rb2` = `1.3 kΩ`, `C_bias` = `47 µF` (nối giữa `BN` và `BP`), `R_vr_lim` = `10 Ω` (1/4W song song `VR1`).
  - Nhánh hồi tiếp âm AC (`SPK -> E1`): `R_fb` = `11 kΩ`, `C_fb` = `100 µF`.

---

## 3. Thứ tự hàn & Lưu ý sống còn

Hàn từ linh kiện **thấp đến cao**: điện trở 1/4W → diode (`D1`, `D2`, `D_prot`) → tụ gốm/film (`330p`, `68p`, `100n`) → transistor TO-92 (`Q1_pre`, `Q2_drv`, `Q2_buf`) → biến trở `VR1` & LED & header (`J_IN_LAB`, `JP_PWR`) → tụ hóa (`Cin`, `C_c1`, `C_bias`, `Cboot`, `C_fb`, `C_c2`, `Ce1`, `Ce2`, `C_dec1`, `Cout`, `C_pwr`) → `Re_buf` (`300Ω 1W`) & trở sứ `Re3/Re4` (`0.47Ω`) → cụm `TIP41C` / `TIP42C` kèm tản nhiệt → jack/đầu nối (`DC5525`, `J1` 3.5mm, `VR_vol`, `TB1`).

### 3.1. Nguồn kép `DC5525` (`19V` adapter laptop) & `JP_PWR` (`15–19V` PSU phòng lab)
- Cả **adapter laptop 19V DC** (jack `DC5525`, 5.5×2.5 mm **tâm dương**) và **nguồn phòng lab 15–19V DC** (cắm qua `JP_PWR`) đều đi qua chung diode bảo vệ ngược cực **`D_prot`** (`1N5404` / `SS34`) trước khi vào tụ lọc `C_pwr`.
- **Không** cắm đồng thời cả hai nguồn cùng lúc. Nếu dùng adapter `19.0 V` qua `D_prot`: điện áp thực tế tại `VCC` sau diode sẽ khoảng `18.3–18.6 V` (với `1N5404`) hoặc `~18.6 V` (với `SS34`) — hoàn toàn nằm trong dải hoạt động thiết kế `15–19 V`.

### 3.2. Ngõ vào đo kiểm phòng lab (`J_IN_LAB`) & Ngõ vào nghe nhạc (`J2` 3.5mm)
- **`J_IN_LAB` (`IN_5mV`, `GND`):** Dành cho máy phát hàm/máy hiện sóng ở phòng lab. Tín hiệu đi thẳng vào chân 3 của `VR_vol` (`IN_MIX`), bỏ qua mạch trộn `R_mixL/R_mixR` để mức **`5 mV_rms`** không bị chia đôi. Khi đo bằng `J_IN_LAB`, **vặn `VR_vol` hết cỡ theo chiều kim đồng hồ (CW — tối đa)** để cấp đủ `5 mV_rms` vào `R_rf/C_rf` $\rightarrow$ `Cin` $\rightarrow$ `BASE1`, và **không** cắm đồng thời dây AUX vào `J2`.
- **`J2` (jack 3.5mm `3F07`):** Dành cho nghe nhạc từ điện thoại/laptop qua `R_mixL/R_mixR` (`1 kΩ`) và chiết áp âm lượng `VR_vol` (`B10K`).

### 3.3. Cực tính tụ hóa & Chân transistor
- **`Cin` (`10 µF`):** Cực **`(+)` quay về phía `BASE1` (`Q1_pre`)** (`+2.97 V DC`), cực `(−)` quay về phía ngõ vào/RF (`0 V DC`).
- **`C_fb` (`100 µF`):** Cực **`(+)` quay về phía `E1` (`Q1_pre`)** (`+2.32 V DC`), cực `(−)` quay về phía `SPK` (`0 V DC`).
- **`C_c1` (`10 µF`):** Cực `(−)` về phía có điện áp thấp hơn (`BASE2` `+3.19 V`), cực `(+)` về `COL1` (`+9.00 V`).
- **`C_c2` (`220 µF`):** Cực `(+)` về phía `E_BUF` / `NX` tùy chênh lệch áp nhỏ (xem ký hiệu `+` trên silkscreen; chênh lệch DC chỉ ~0.01 V), **`Cout` (`1000 µF`)** cực `(+)` về `MID` (`+9.68 V`), `(−)` về `SPK` (`0 V`).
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

## 5. Cấp điện lần đầu & Bảng điện áp chuẩn DC (`19V` và `15V`)

1. Mắc tải giả **`8 Ω` (≥ 2W)** hoặc loa `8 Ω` vào `TB1`. Chưa cấp tín hiệu vào `J_IN_LAB` / `J1`.
2. (Khuyên dùng) đặt nguồn lab ở **`15.0 V`**, giới hạn dòng **`200 mA`**, hoặc mắc nối tiếp ampe-kế với adapter `19V`.
3. Cấp điện: `LED_PWR` sáng, dòng tổng không tải khoảng `~55 mA @ 15V` / `~72 mA @ 19V` (cộng thêm dòng LED). Nếu `> 150 mA` hoặc sò nóng nhanh → ngắt điện ngay.
4. Đo DC (que đen ở `GND`, các giá trị mô phỏng dưới đây tính ở `VCC` trực tiếp tại bo sau `D_prot`; nếu `VCC` đo được là `18.3 V` do sụt áp `D_prot`, mọi điện áp sẽ giảm tỉ lệ `~3.7%`):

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

1. Tại `VR1 = 0 Ω` (vặn hết CCW): `Iq` khoảng `~24 mA @ 19V` (`~11.3 mV` trên `Re3`).
2. Vặn `VR1` từ từ theo chiều kim đồng hồ (CW) từng nửa vòng tới giá trị thiết kế **`VR1 ≈ 2 Ω`**:
   - Ở `VCC = 19V`: mục tiêu **`V(Re3) ≈ 13.3 mV`** ($\Rightarrow I_q \approx \mathbf{28.2\,\text{mA}}$).
   - Ở `VCC = 15V`: mục tiêu **`V(Re3) ≈ 9.1 mV`** ($\Rightarrow I_q \approx \mathbf{19.5\,\text{mA}}$).
3. Chạy không tín hiệu 10–15 phút cho tản nhiệt ổn định rồi đo lại. Nhờ `D1`/`D2` và `R_vr_lim = 10 Ω`, dù `VR1` bị hở hoặc vặn kịch `1000 Ω`, dòng tĩnh vẫn bị khóa an toàn ở mức **`<= 49.3 mA`** (`~23.2 mV` trên `Re3` @ `19V, 65°C`).

---

## 7. Quy trình đo kiểm Đề tài 1 bằng máy phát hàm (`5 mV_rms`, `1 kHz`, tải `8 Ω`)

1. Nối tải giả **`8 Ω`** vào `TB1` và kẹp đầu đo dao động ký / vôn-kế AC RMS song song với tải `8 Ω` tại `SPK`.
2. Nối máy phát hàm vào **`J_IN_LAB`** (`IN_5mV`, `GND`). Đặt sóng sin **`1 kHz`**, biên độ **`5.0 mV_rms`** (`14.1 mV_pp` hoặc `7.07 mV_pk` — nếu máy phát không chỉnh xuống 5 mV trực tiếp, dùng bộ suy hao `20 dB` / `40 dB` và đo kiểm lại biên độ thực tại `J_IN_LAB`).
3. Kiểm tra ngõ ra tại `SPK` trên tải `8 Ω`:
   - **Nguồn `19V` (`DC5525` / PSU):** $V_{\text{out,rms}} \approx \mathbf{3.06\,\text{V}_{\text{rms}}}$ ($P_{\text{out}} \approx \mathbf{1.17\,\text{W}} \ge 1.0\,\text{W}$), sóng sin sạch không xén đỉnh ($\text{THD} \approx 0.47\%$).
   - **Nguồn `15V` (PSU phòng lab):** $V_{\text{out,rms}} \approx \mathbf{2.90\,\text{V}_{\text{rms}}}$ ($P_{\text{out}} \approx \mathbf{1.05\,\text{W}} \ge 1.0\,\text{W}$), $\text{THD} \approx 1.50\%$.
4. Kiểm tra dải thông `-3 dB`: quét tần số từ `20 Hz` tới `20 kHz` giữ nguyên mức vào `5 mV_rms` (hoặc nhỏ hơn để tránh xén đỉnh), xác nhận suy hao tại `30 Hz` và `20 kHz` nhỏ hơn `3 dB` (mô phỏng đạt `fL ≈ 21.6 Hz`, `fH ≈ 63.9–74.1 kHz`).
5. Ghi toàn bộ số đo thực tế vào cột **`Đo thực tế`** của [docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md](../docs/TINH_TOAN_VA_SO_SANH_DE_TAI_1.md).
