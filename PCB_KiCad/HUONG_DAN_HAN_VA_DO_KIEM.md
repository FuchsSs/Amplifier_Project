# HƯỚNG DẪN HÀN LẮP & ĐO KIỂM — Ampli Class-AB OTL 12V / loa 8Ω (Phương án 2 Rev 2)

> Bo mạch: `amp_classab_otl.kicad_pcb` — 2 lớp, **110 × 75 mm**, dày 1.6 mm, 49 linh kiện, toàn bộ hàn xuyên lỗ (THT).
> File gia công: [fab/amp_classab_otl_gerbers.zip](fab/amp_classab_otl_gerbers.zip) · Danh sách mua: [fab/BOM_MUA_LINH_KIEN_VN.csv](fab/BOM_MUA_LINH_KIEN_VN.csv) · Bản in 1:1: [fab/amp_classab_otl_1to1_print.pdf](fab/amp_classab_otl_1to1_print.pdf)
> Điện áp chuẩn lấy từ mô phỏng `ngspice` ([results_ngspice_v2.txt](../Multisim_Sim/results_ngspice_v2.txt) + điểm làm việc DC của [amp_classAB_v2_opt.cir](../Multisim_Sim/amp_classAB_v2_opt.cir)).

**Quy ước hướng nhìn trong tài liệu này:** đặt bo **mặt chữ trắng (mặt trên) hướng lên**, jack nguồn `J1` ở **góc trên bên trái**, jack âm thanh `J2` ở **bên trái**, cầu đấu loa `TB1` ở **bên phải**, chiết áp `VR_vol` thò ra **mép dưới**. Hàng 7 lỗ đo `TP1…TP7` nằm dọc **mép trên**.

---

## 0. Trước khi đặt mạch: in thử tỉ lệ 1:1 để ướm linh kiện

1. Mở `fab/amp_classab_otl_1to1_print.pdf`, in khổ **A4 ngang**, chọn **"Actual size / Kích thước thực / 100%"**. **KHÔNG** chọn "Fit to page".
2. Lấy thước đo khung viền bo trên giấy: phải đúng **110 mm × 75 mm**. Sai lệch > 1 mm thì chỉnh lại máy in.
3. Dán giấy lên bìa cứng hoặc tấm xốp, dùng kim chọc lỗ rồi cắm thử chân các linh kiện "khó":
   - `J1` (DC-005), `J2` (3F07/PJ-307: 5 chân + 5 chốt nhựa), `VR_vol` (WH148), `VR1` (3296W hoặc 3296Y),
   - `C_pwr` 2200µF 50V (Ø16, chân 7.5 mm), `Cout` 1000µF 50V (Ø13, chân 5 mm), `Ce`/`Cboot` (Ø8–10, chân 3.5 hoặc 5 mm),
   - 2 trở sứ 5W `Re3`, `Re4` (khoảng chân 30.48 mm), `TIP41C`/`TIP42C` **kèm tản nhiệt** (tản phải nằm gọn trong khung `HS Q2` / `HS Q3`), `TB1`.
4. Thứ gì không vừa thì báo lại để sửa footprint **trước khi** đặt mạch.

## 1. Đặt gia công mạch in

Tải lên file `fab/amp_classab_otl_gerbers.zip` (JLCPCB hoặc xưởng mạch in nhanh trong nước). Thông số:

| Mục | Giá trị chọn |
| :--- | :--- |
| Số lớp | 2 |
| Kích thước | 110 × 75 mm (xưởng tự đọc từ file) |
| Vật liệu / độ dày | FR-4, 1.6 mm |
| Độ dày đồng | 1 oz (35 µm) |
| Bề mặt | HASL (có chì hoặc không chì đều được) |
| Màu phủ / chữ | Xanh lá / chữ trắng |
| Đường mạch nhỏ nhất / khe hở nhỏ nhất | 0.40 mm / 0.25 mm |
| Lỗ nhỏ nhất | 0.40 mm (via) |

> [!NOTE]
> File zip đã gồm 7 lớp Gerber (`F_Cu, B_Cu, F_Mask, B_Mask, F_Silkscreen, B_Silkscreen, Edge_Cuts`) + 2 file khoan: `PTH.drl` (117 lỗ mạ) và `NPTH.drl` (9 lỗ **không mạ**: 5 lỗ Ø1.3 mm cho chốt nhựa `J2` và 4 lỗ Ø3.2 mm bắt vít M3). Mạch hàn tay hoàn toàn nên **không cần** đặt lắp ráp (PCBA) hay stencil.

---

## 2. Chuẩn bị

- Mỏ hàn 40–60W (hoặc trạm hàn ~330–350 °C), thiếc 0.8 mm có nhựa thông, kìm cắt chân, đồng hồ vạn năng (có thang Ω, kêu thông mạch, đo diode, DCV 200 mV / 20 V, đo dòng 200 mA).
- Mua đủ linh kiện theo cột **"Trạng thái" = MUA MỚI (Phương án 2)** trong `BOM_MUA_LINH_KIEN_VN.csv` (3.3k, 15k, 470, 330×2, 68, 33, 15, 10×2, 1.2k, `Ce 470µF 25V`, `Cboot 100µF 50V`, LED đỏ 3mm, hàng rào 1×3 + nắp jumper, `1N5819` hoặc `1N4007`).
- Đo lại từng điện trở bằng đồng hồ trước khi hàn — vòng màu dễ nhìn nhầm.

## 3. Thứ tự hàn: từ THẤP đến CAO

Hàn linh kiện thấp trước để khi lật bo, linh kiện không bị rơi và bo nằm phẳng.

| Bước | Linh kiện | Lưu ý quan trọng |
| :---: | :--- | :--- |
| **1** | Điện trở 1/4W: `R1 15k`, `R2 3.3k`, `Rc 470`, `Re_min 15`, `Re1 33`, `Re2 68`, `Rb1a`/`Rb1b 330`, `Rb2 680`, `R_vr_lim 10`, `R_zob 10`, `R_LED 1.2k`, `R_mixL`/`R_mixR 1k` | Không phân cực. Đo lại giá trị trước khi hàn. |
| **2** | Diode `D1`, `D2` (1N4148), `D_prot` (1N5819/1N4007) | **Vạch đen (K) trùng vạch K in trên bo.** `D1`, `D2`: vạch K quay sang **phải**. `D_prot`: vạch K quay sang **phải** (xa jack `J1`). Xem mục 3.2 về `D_prot` và `JP_PWR`. |
| **3** | `Q1` (2N2222A / PN2222A, TO-92) | Chân `1-2-3` = **E-B-C**, khớp chữ `1E 2B 3C` in cạnh `Q1`. Xem mục 3.3. |
| **4** | Tụ nhỏ & linh kiện thấp: `C_dec`, `C_zob` (100nF), `Cin` 10µF, `C_c` 47µF, `LED_PWR`, hàng rào `J_CE`, biến trở `VR1` (3296) | **`Cin`: cực (+) quay về phía `Q1`** (xem 3.1). `C_c`: (+) về chân Collector `Q1`. LED: chân ngắn / mặt vát (K) vào **lỗ vuông**. `VR1` vừa cả loại 3296W (3 chân thẳng hàng) lẫn 3296Y (3 chân tam giác). |
| **5** | Tụ to & trở công suất: `Ce` 470µF 25V, `Cboot` 100µF 50V, `C_pwr` 2200µF 50V, `Cout` 1000µF 50V, trở sứ `Re3`, `Re4` 0.47Ω 5W | Tụ hóa: chân dài = (+), vạch trắng trên thân = (−) → khớp dấu `+` / ô tô đậm trên bo. `Ce`, `Cboot` có 3 lỗ: chân (−) cắm lỗ 3.5 mm **hoặc** 5.0 mm tùy tụ (2 lỗ (−) đã nối sẵn). Trở sứ nên kê cách mặt bo 1–2 mm. |
| **6** | `Q2` TIP41C, `Q3` TIP42C **kèm tản nhiệt riêng** | Bắt sò vào tản (ốc M3 + keo tản nhiệt) **trước**, rồi mới cắm cả cụm vào bo và hàn. Xem mục 3.4. |
| **7** | Đầu nối: `J1` (DC-005), `J2` (3F07), `VR_vol` (WH148), `TB1` (KF301) | `J2`: 5 chốt nhựa phải lọt vào 5 lỗ không mạ thì thân jack mới nằm phẳng. `VR_vol`: trục quay ra ngoài mép dưới. Chân to của `J1` cần nhiều nhiệt: giữ mỏ hàn lâu hơn, cho thiếc lấp đầy lỗ Ø3.3 mm. |
| **8** | (Tùy chọn) hàn chân rào đực hoặc khoen dây vào 7 lỗ `TP1…TP7` | Để kẹp que đo cho tiện. |

### 3.1. ⚠️ Cực tính tụ `Cin` — (+) QUAY VỀ `Q1`

- Chân Base của `Q1` có **+2.0 V DC**, còn chân giữa chiết áp `VR_vol` là **0 V DC**.
- Vì vậy **cực (+) của `Cin` nối về `BASE1` (phía `Q1`)**, cực (−) nối về `VR_vol`. Trên bo: dấu `+` của `Cin` nằm ở phía **phải** (phía `Q1`).
- Cắm ngược → tụ bị phân cực ngược, rò điện, méo tiếng, lâu ngày phồng tụ.

### 3.2. `D_prot` hay cầu hàn `JP_PWR` — chọn **1 trong 2**

`D_prot` và `JP_PWR` mắc **song song** trên đường `J1 → +12V`.

| Cách | Làm gì | Kết quả |
| :--- | :--- | :--- |
| **A — Khuyên dùng** | Hàn `D_prot` (1N5819 hoặc 1N4007), **để hở** chấm hàn `JP_PWR` | Cắm nhầm adapter ngược cực thì mạch **không cháy**. Đổi lại sụt áp: 1N5819 ~0.3–0.45 V, 1N4007 ~0.7 V. |
| **B** | **Không** hàn `D_prot`, chấm thiếc nối tắt 2 nửa của `JP_PWR` | Được trọn 12.0 V nhưng **mất bảo vệ ngược cực**. |

> [!CAUTION]
> Nếu **vừa** hàn `D_prot` **vừa** nối tắt `JP_PWR` thì diode bị chập vô dụng (mất bảo vệ). Nếu **không làm cả hai** thì mạch **không có điện** (đèn `LED_PWR` không sáng).

### 3.3. Chân `Q1` — 2N2222A loại E-B-C

- Bo được vẽ cho **PN2222A / 2N2222A loại nhựa TO-92 chân E-B-C**: cầm transistor **mặt phẳng có chữ hướng về phía mình, chân chúc xuống** → trái sang phải là **E – B – C**.
- Trên bo: chân `1 = E` (lỗ dưới cùng), `2 = B` (giữa), `3 = C` (trên cùng, phía `Rc`). Chữ `1E 2B 3C` in ngay cạnh.
- ⚠️ Có loại **P2N2222A** (chữ P đứng trước) chân **ngược lại C-B-E**. Nếu mua phải loại này → **xoay transistor 180°** khi cắm.
- Kiểm tra bằng đồng hồ (thang đo diode): que **đỏ** vào **B**, que đen lần lượt vào 2 chân còn lại → đều báo **0.6–0.7 V**; chân báo **cao hơn một chút** là **E**.

### 3.4. ⚠️ `TIP41C` / `TIP42C` — tản nhiệt RỜI, KHÔNG được chạm nhau

- Chân `TIP41C`/`TIP42C` (nhìn mặt có chữ, chân chúc xuống): **B – C – E**. Trên bo đã in `B C E` (cạnh `Q2`) và `E C B` (cạnh `Q3`, vì `Q3` xoay ngược 180°).
- **Lưng kim loại của sò nối với chân C:**
  - Lưng `Q2` (TIP41C) = **+12V**,
  - Lưng `Q3` (TIP42C) = **GND**.
  - → Hai tản nhiệt mà **chạm nhau là chập nguồn** 12V xuống GND!
- Lắp sao cho **lưng kim loại quay ra phía khung tản nhiệt in trên bo**: tản `Q2` nằm trong khung `HS Q2(+12V) 25x15` (phía trên `Q2`), tản `Q3` nằm trong khung `HS Q3(GND) 25x15` (phía dưới `Q3`). Hai mặt chữ của sò quay vào nhau.
- Tản nhiệt không được chạm điện trở, tụ hay chân linh kiện khác. Nếu tản có thể chạm vỏ hộp kim loại → lót **miếng mica + ống cách điện** cho từng sò.
- Dòng tĩnh chỉ ~30 mA nên mỗi sò tỏa ~0.2 W lúc nghỉ — tản 25×15 mm là dư.

---

## 4. Kiểm tra NGUỘI (chưa cắm điện) — BẮT BUỘC

Làm đủ các bước dưới đây trước khi cắm adapter.

1. **Soi mắt mặt dưới bo** (dùng kính lúp / camera điện thoại): không có cầu thiếc dính giữa 2 chân, không có mối hàn "sùi" chưa ăn thiếc. Cắt hết chân thừa.
2. **Kiểm tra lại chiều** của: `Cin`, `C_c`, `Ce`, `Cboot`, `Cout`, `C_pwr`, `D1`, `D2`, `D_prot`, `LED_PWR`, `Q1`, `Q2`, `Q3`.
3. **Đo chập nguồn** — đồng hồ thang Ω, que đỏ `TP1 (TP_VCC)`, que đen `TP2 (TP_GND)`:
   - Đúng: số đo **ban đầu nhỏ rồi tăng dần** lên hàng trăm Ω → kΩ (do tụ 2200µF đang nạp từ pin đồng hồ).
   - **Sai:** đứng yên ở **< 10 Ω** hoặc kêu "tít" liên tục → **có chập**. Kiểm tra tản nhiệt `Q2`/`Q3` có chạm nhau không, cầu thiếc quanh `C_pwr`, `C_dec`, `Q2`.
4. **Đo lưng `Q2` với lưng `Q3`**: **không được** kêu thông mạch.
5. **`TP6 (TP_MID)` với `TP2 (GND)`** và **`TP1 (VCC)` với `TP6 (MID)`**: không được ~0 Ω.
6. **⚠️ Vặn `VR1` NGƯỢC chiều kim đồng hồ (CCW) cho đến hết** (3296 là biến trở đa vòng: vặn ~25 vòng hoặc đến khi nghe "tạch tạch" nhẹ). Đây là vị trí **0 Ω = dòng tĩnh nhỏ nhất, an toàn nhất**. Chữ `CCW` và `VR1 CCW=GIAM Iq` in trên bo nhắc điều này.
   - Kiểm tra: đo Ω giữa **2 chân của `R_vr_lim`** → phải gần **0 Ω** (tối đa ~9.9 Ω khi vặn hết chiều CW, vì đã có `R_vr_lim 10Ω` song song bảo vệ).
7. **Cắm jumper `J_CE` vào chân 1-2 (Mode A — "A:SACH")** cho lần chạy đầu.
8. Vặn `VR_vol` về **nhỏ nhất** (ngược chiều kim đồng hồ hết cỡ).

## 5. Cấp điện lần đầu

1. Đấu **loa 8Ω** vào `TB1`: dây (+) loa vào cực **`SPK+`**, dây (−) loa vào cực **`GND-`**. Chưa cắm dây AUX.
2. (Khuyên dùng) Mắc **đồng hồ thang 200 mA nối tiếp** giữa adapter và `J1`. Nếu không tiện, chuẩn bị tay rút adapter.
3. Cắm adapter **12V DC, jack 5.5×2.5 mm, tâm dương**. Đèn `LED_PWR` phải sáng.
4. Dòng tổng mong đợi: **~55–60 mA** (≈ 48 mA mạch khuếch đại + ≈ 8 mA đèn LED).
   - **> 150 mA hoặc tản nóng nhanh → RÚT ĐIỆN NGAY**, quay lại mục 4.
5. Sau 1–2 phút sờ thử `Q2`, `Q3`, `Re3`, `Re4`: chỉ hơi ấm hoặc mát là đúng.

## 6. Bảng điện áp chuẩn tại 7 điểm đo

Que **đen** cắm `TP2 (TP_GND)`, que **đỏ** lần lượt vào từng điểm, thang **DCV 20 V**. Chưa cắm dây AUX, `VR1` đang ở 0 Ω.

| Điểm đo | Lỗ trên bo | Nối vào | Điện áp chuẩn (mô phỏng) | Khoảng chấp nhận | Nếu sai thì nghi ngờ |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **TP_VCC** | `TP1` | `+12V` (sau `D_prot`) | **12.0 V** | 11.2 – 12.3 V | Có `D_prot`: thấp hơn 0.3–0.7 V là **bình thường**. ≈ 0 V: `D_prot` cắm ngược / quên cả `D_prot` lẫn `JP_PWR`. |
| **TP_GND** | `TP2` | `GND` | **0 V** | — | Điểm đặt que đen. |
| **TP_IN** | `TP3` | Chân giữa `VR_vol` (`VIN_AC`) | **0.00 V DC** | < 0.05 V | Có điện áp DC: `Cin` cắm **ngược** hoặc rò. (Khi phát nhạc, tại đây có tín hiệu AC.) |
| **TP_C1** | `TP4` | Collector `Q1` (`COL1`) | **≈ 6.78 V** | 6.0 – 7.5 V | ≈ 12 V: `Q1` không dẫn (sai chân E-B-C, `R2`/`R1` sai). Thấp bất thường (< 3 V): `Q1` bão hòa (`R1`/`R2` đổi chỗ). |
| **TP_BIAS** | `TP5` | Katốt `D1` / đầu `VR1` (`NX`) | **≈ 6.05 V** | 5.6 – 6.5 V | Lệch xa: kiểm tra chiều `D1`/`D2`, `Rb1a`/`Rb1b 330`, `Rb2 680`. |
| **TP_MID** | `TP6` | Điểm giữa công suất (`MID`) | **≈ 6.07 V** (≈ ½ VCC) | 5.5 – 6.6 V | Lệch về 0 V hoặc 12 V: một sò `Q2`/`Q3` hỏng / sai chân, tản nhiệt chạm nhau. |
| **TP_OUT** | `TP7` | Ra loa (`SPK_OUT`, sau `Cout`) | **0 V DC!** | < 0.05 V | Có vài vôn DC: **`Cout` cắm ngược hoặc chập** → rút điện ngay, kẻo hỏng loa. |

Các điểm phụ (đo thẳng vào chân linh kiện, không có lỗ TP):

| Điểm | Điện áp chuẩn |
| :--- | :---: |
| Base `Q1` (cực + của `Cin`) | ≈ 2.00 V |
| Emitter `Q1` | ≈ 1.29 V |
| Cực (+) `Cboot` (`BBOOT`) | ≈ 9.36 V |
| Base `Q2` (`BN`) / Base `Q3` (`BP`) | ≈ 6.73 V / ≈ 5.37 V |

> [!NOTE]
> Các số trên là mô phỏng ở VCC = 12.0 V, 27 °C. Transistor thật có hệ số khuếch đại khác nhau nên lệch **±10%** là bình thường. Nếu lắp `D_prot`, mọi điện áp giảm theo tỉ lệ (VCC ≈ 11.3–11.7 V → `TP_MID` ≈ 5.7–5.9 V).

## 7. Chỉnh dòng tĩnh `Iq` bằng `VR1`

Dòng tĩnh `Iq` quá nhỏ gây méo "rè" ở âm lượng nhỏ (méo giao điểm); quá lớn làm sò nóng. Đo **gián tiếp** qua điện trở sứ `Re3` (0.47 Ω) — không cần cắt mạch:

1. Đồng hồ thang **DC 200 mV**, đặt 2 que vào **2 chân của `Re3`**.
2. `Iq (mA) = điện áp đo được (mV) ÷ 0.47`.

| Vị trí `VR1` | Điện áp trên `Re3` | `Iq` |
| :--- | :---: | :---: |
| 0 Ω (CCW hết cỡ) | ≈ 13.4 mV | ≈ 28.5 mA |
| ≈ 2 Ω | ≈ 15.5 mV | ≈ 33 mA |
| ≈ 5 Ω | ≈ 17.7 mV | ≈ 37.7 mA |
| Hết cỡ CW (bị `R_vr_lim` khóa trần) | ≈ 27.5 mV | ≈ 58.6 mA (tối đa) |

- **Mục tiêu:** **14 – 18 mV** (Iq ≈ 30 – 38 mA). Để nguyên ở 0 Ω cũng nghe tốt.
- Vặn `VR1` **theo chiều kim đồng hồ (CW)** từng **nửa vòng** để tăng, chờ **2–3 phút** cho sò ấm rồi đo lại.
- Sau **15 phút** chạy liên tục, đo lại lần cuối. Mô phỏng: từ 25 °C lên 75 °C, Iq chỉ tăng ~5.5% (32.9 → 34.7 mA) nhờ `D1`/`D2` bù nhiệt.

## 8. Chọn chế độ khuếch đại bằng jumper `J_CE`

**Rút điện trước khi đổi jumper** (tránh tiếng "bụp" ra loa). Luôn phải có jumper — **không cắm** thì tiếng sẽ nhỏ hơn hẳn.

| Jumper | Chữ trên bo | Hệ số khuếch đại | Công suất sạch tiêu biểu | Dải trầm (−3 dB) | Dùng khi |
| :--- | :---: | :---: | :--- | :---: | :--- |
| **Chân 1-2 — Mode A** | `A:SACH` | **2.75× (8.8 dB)** | 18.7 mW @ THD 0.76% (vào 0.2 Vpk); tới 269 mW @ THD 4.7% (vào 0.8 Vpk) | **22 Hz** | **Đo kiểm sạch**, nghe nhỏ–vừa, bass sâu nhất. Bật âm lượng máy tính cao. |
| **Chân 2-3 — Mode B** | `B:TO` | **7.36× (17.3 dB)** | 126 mW @ THD 3.6% (vào 0.2 Vpk); tối đa ~370–460 mW nhưng méo nhiều | 32 Hz | **Nghe loa to** khi nguồn tín hiệu yếu. Nếu tiếng rè ở âm lượng lớn → **giảm âm lượng trên máy tính**. |

Trên bo: chân 1 ở **bên phải** (phía chữ `A`), chân 3 ở **bên trái** (phía chữ `B`).

## 9. Nghe thử

1. Cắm dây AUX 3.5 mm từ máy tính vào `J2`, để âm lượng máy tính ~50%.
2. Vặn `VR_vol` từ từ **theo chiều kim đồng hồ** → tiếng to dần (đã thiết kế: chân 1 = GND, chân 3 = tín hiệu vào).
3. Hai kênh L+R được trộn thành 1 kênh Mono qua `R_mixL`/`R_mixR` 1 kΩ.

## 10. Bắt bệnh nhanh

| Hiện tượng | Nguyên nhân hay gặp |
| :--- | :--- |
| LED không sáng, không có điện | `D_prot` cắm ngược; quên cả `D_prot` lẫn `JP_PWR`; adapter tâm âm; LED cắm ngược. |
| Dòng nghỉ > 150 mA, sò nóng nhanh | Tản `Q2`/`Q3` chạm nhau; `VR1` không ở CCW; `D1`/`D2` cắm ngược/hở; sai chân TIP41C/42C. |
| `TP_MID` lệch xa 6 V | Sai chân `Q2`/`Q3`; `Rb1a`/`Rb1b`/`Rb2` sai giá trị; `Cboot` ngược cực. |
| `TP_C1` ≈ 12 V hoặc < 3 V | `Q1` sai chân (loại C-B-E), `R1`/`R2` đổi chỗ, thiếu `Re_min`/`Re1`/`Re2`. |
| Có DC ở `TP_OUT` | `Cout` ngược cực hoặc hỏng — rút điện ngay. |
| Ù 50 Hz khi vừa sạc laptop vừa cắm ampli | Vòng lặp mass — cho laptop chạy pin khi nghe. |
| Rè ở âm lượng nhỏ | Iq thấp — tăng `VR1` lên 15–18 mV trên `Re3` (mục 7). |
| Rè/xén đỉnh ở âm lượng lớn | Đang Mode B và tín hiệu quá mạnh — giảm âm lượng máy tính hoặc chuyển Mode A. |
| Chỉ nghe 1 kênh của bài nhạc | Mối hàn chân `2` (R) hoặc `5` (L) của `J2`, hoặc `R_mixL`/`R_mixR`. |

---

**Giới hạn đã biết:** mạch 3 transistor rời, nguồn 12V / loa 8Ω cho công suất sạch (< 5% THD) khoảng **127 mW** (Mode B) đến **269 mW** (Mode A) — hợp nghe bàn làm việc / học tập, không dành cho phòng lớn.
