# TÍNH TOÁN VÀ SO SÁNH THIẾT KẾ — ĐỀ TÀI 1: MẠCH KHUẾCH ĐẠI CÔNG SUẤT ÂM THANH CLASS-AB OTL `1W / 8Ω` (`Vin = 5 mVrms`, `VCC = 19V DC`)

> Tài liệu tổng hợp phục vụ báo cáo A4 (6 trang), đối chiếu trực tiếp giữa **Lý thuyết (sách Floyd)**, **Mô phỏng SPICE (`libngspice.so.0`)** và **Đo thực tế trên mạch thật**.
> Chi tiết phép tính từng bước xem [TINH_TOAN_TAY_V3.md](file:///home/fuchs/Documents/Amplifier_Project/docs/TINH_TOAN_TAY_V3.md); biểu đồ kiểm chứng xem [BIEU_DO_KIEM_CHUNG_V3_TOPIC1.png](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/BIEU_DO_KIEM_CHUNG_V3_TOPIC1.png).

---

## 1. Yêu cầu đề bài & Tham chiếu Datasheet linh kiện chính

- **Chỉ tiêu Đề tài 1:** Công suất ra loa `RL = 8 Ω` đạt `Pout >= 1.0 W` (`Vout_rms >= 2.83 V`) tại ngõ vào `Vin = 5 mV_rms` (`1 kHz`), méo hài `THD < 3%`, dải thông `-3 dB` tối thiểu `30 Hz – 20 kHz`, `Zin >= 8 kΩ`, `Zout <= 1.0 Ω`, hoạt động ổn định với nguồn `19V DC` (adapter laptop `DC5525`) và `15–19V DC` (nguồn lab `JP_PWR`). *(Ghi chú đối chiếu file đề bài: ô `J6` trong `0.-Projects-ĐTTT.xlsx` ghi gợi ý `Av = 280`, tuy nhiên với `Pout = 1 W / 8 Ω` $\Rightarrow V_{\text{out,rms}} = \sqrt{1 \times 8} = 2.828\,\text{V}_{\text{rms}}$ tại `Vin = 5 mV_rms`, hệ số khuếch đại toàn mạch bắt buộc tối thiểu là $A_{v,\min} = 2.828 / 0.005 = 565.7$; mạch thiết kế đạt $A_v = 616.15$ ở `19V` và `592.84` ở `15V` để đảm bảo đạt `>= 1.0 W`.)*
- **Thông số Datasheet linh kiện bán dẫn chính:**

| Linh kiện | Vỏ / Hãng tham chiếu | Thông số giới hạn (Datasheet) | Thông số mô hình SPICE (`27°C`) | Vai trò trong mạch Rev 3 |
| :--- | :--- | :--- | :--- | :--- |
| **`2N2222A` / `PN2222A`** | TO-92 (ON Semi / Fairchild) | $V_{CEO} = 40\,\text{V}$, $I_{C,\max} = 600\,\text{mA}$, $P_D = 625\,\text{mW}$ (`25°C`), $h_{FE} = 100\text{--}300$ (`10 mA`) | $B_f = 255.9$ (kiểm tra góc `120..300`), $V_{AF} = 74.03\,\text{V}$ | `Q1_pre` (tiền khuếch đại), `Q2_drv` (driver), `Q2_buf` (đệm EF) |
| **`TIP41C`** | TO-220 NPN (ST / ON Semi) | $V_{CEO} = 100\,\text{V}$, $I_{C,\max} = 6\,\text{A}$, $P_D = 65\,\text{W}$ (`Tc=25°C`), $h_{FE} = 15\text{--}75$ | $B_f = 76.83$, $I_s = 460.2\,\text{fA}$ | `Q3_out` bán kỳ dương Class-AB |
| **`TIP42C`** | TO-220 PNP (ST / ON Semi) | $V_{CEO} = -100\,\text{V}$, $I_{C,\max} = -6\,\text{A}$, $P_D = 65\,\text{W}$ (`Tc=25°C`), $h_{FE} = 15\text{--}75$ | $B_f = 137.6$, $I_s = 66.19\,\text{fA}$ | `Q4_out` bán kỳ âm Class-AB |
| **`1N4148`** | DO-35 (Vishay) | $V_{RRM} = 75\,\text{V}$, $I_F = 150\,\text{mA}$ | $N = 1.752$, $I_s = 2.52\,\text{nA}$, $R_s = 0.568\,\Omega$ | `D1, D2` bù nhiệt gắn sát tản nhiệt sò |
| **`1N5819`** | DO-41 (Vishay / ON Semi) | $V_{RRM} = 40\,\text{V}$, $I_{F(\text{AV})} = 1\,\text{A}$, $V_F \approx 0.35\,\text{V}$ | Diode Schottky sụt áp thấp | `D_prot` bảo vệ ngược cực chung cho cả `DC5525` & `JP_PWR` (để `15V` lab sau diode còn `14.65V` vẫn đạt `1.014W`) |

---

## 2. Kiến trúc mạch PA1 & Công thức tính toán cốt lõi (Floyd)

1. **Khối lọc nguồn & Lọc nhiễu RF đầu vào:**
   - Nguồn `VCC` lọc qua `C_pwr = 2200 µF` + `C_dec = 100 nF`; nhánh tiền khuếch đại `VCC_PRE` tách riêng qua `R_dec = 1 kΩ`, `C_dec1 = 470 µF`, `C_dec2 = 100 nF` ($f_c \approx 0.34\,\text{Hz}$) chống tự kích tần số thấp (motorboating).
   - Cổng đo `J_IN_LAB` đi qua jumper chọn ngõ **`JP_IN` (`2–3: LAB`)** để **tách hoàn toàn chiết áp `VR_vol (B10K)`** khỏi đường đo, rồi đi thẳng vào lọc RF (`R_rf = 1 kΩ`, `C_rf = 330 pF`, $f_c = 482\,\text{kHz}$) $\rightarrow$ `Cin = 10 µF` $\rightarrow$ `BASE1` (bỏ qua `R_mixL/R_mixR`, giữ nguyên **`Zin = 19.08 kΩ`** và không suy giảm `5 mVrms`). Khi nghe nhạc qua `J2 (3.5mm)`, gạt `JP_IN` sang `1–2: MUSIC`.
2. **Tầng 1 (`Q1_pre`, phân áp `150 kΩ / 33 kΩ`, `Rc1 = 6.8 kΩ`, `Re1 = 15 Ω + 1.8 kΩ || 470 µF`):**
   $$R_{th1} = R_{11}\parallel R_{12},\quad I_{B1} = \frac{V_{th1}-V_{BE}}{R_{th1}+(\beta+1)R_{e1,\text{dc}}},\quad r'_{e1} = \frac{25\,\text{mV}}{I_{E1}}$$
3. **Tầng 2 (`Q2_drv`, phân áp `47 kΩ / 10 kΩ`, `Rc2 = 2.7 kΩ`, `Re2 = 10 Ω + 820 Ω || 470 µF`, `C_m = 68 pF`) + Đệm `Q2_buf` (`Re_buf = 300 Ω / 1W`):**
   - `C_m = 68 pF` tạo cực trội Miller triệt tiêu nhọn đáp ứng cao tần (`Peak = 0.000 dB` tới `10 MHz`).
   - `Q2_buf` cách ly tải Class-AB khỏi `COL2`, giữ độ lợi $A_{v2} = \frac{R_{c2} \parallel R_{\text{in,buf}}}{r'_{e2} + R_{e2,\text{unb}}} \approx 135$.
4. **Tầng công suất Class-AB Bootstrap (`Rb1a=Rb1b=620 Ω`, `Cboot=100 µF`, `VR1=2 Ω // R_vr_lim=10 Ω`, `C_bias=47 µF`, `Rb2=1.3 kΩ`, `Re3=Re4=0.47 Ω (>= 1W, lắp 5W)`, `Cout=1000 µF`, Zobel `10 Ω + 100 nF`) + Hồi tiếp âm toàn cục (`R_fb = 11 kΩ`, `C_fb = 100 µF` về `E1`):**
   - Dòng tĩnh: $I_q = \frac{2V_D + I_D R_{\text{eff,VR1}} - (V_{BE3}+V_{BE4})}{R_{e3}+R_{e4}}$.
   - Độ lợi vòng kín: $A_{v,CL} = \frac{A_{OL}}{1 + A_{OL} B} \cdot \frac{Z_{\text{in}}-R_{rf}}{Z_{\text{in}}}$ với $B = \frac{R_{e1,\text{unb}}}{R_{fb}+R_{e1,\text{unb}}} \approx \frac{15}{11015}$.
   - Tần số cắt dưới quyết định bởi nhánh hồi tiếp `Ce1`: $f_L = \frac{1}{2\pi (R_{e1,\text{unb}} + R_{fb}/A_{OL}) C_{e1}}$.

---

## 3. Bảng so sánh 4 cột: Lý thuyết (Floyd) — Mô phỏng (`ngspice`) — Multisim 14.3 — Đo thực tế

### 3.1. Chế độ danh định `VCC = 19.0 V` (`Vin = 5.0 mVrms @ 1 kHz`, `RL = 8 Ω`)

| Đại lượng | Lý thuyết (Floyd) | `ngspice` | Sai lệch ($\Delta_{\text{LT-ng}}$) | Multisim 14.3 | Đo thực tế |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `VCC_PRE` (V) | `17.63 V` | `17.63 V` | `-0.01%` | **`17.624 V`** | `[ ]` |
| `VB1` / `VE1` / `VC1` (V) | `2.99 / 2.32 / 8.99 V` | `2.97 / 2.32 / 9.00 V` | `<= +0.69%` | **`2.96 / 2.33 / 8.93 V`** | `[ ] / [ ] / [ ]` |
| `IC1` (mA) | `1.27 mA` | `1.27 mA` | `+0.09%` | `[Chưa đo riêng]` | `[ ]` |
| `VB2` / `VE2` / `VC2` (V) | `3.20 / 2.53 / 10.39 V` | `3.19 / 2.52 / 10.41 V` | `<= -0.19%` | `[Chờ đo DC tĩnh]` | `[ ] / [ ] / [ ]` |
| `IC2` (mA) | `3.03 mA` | `3.02 mA` | `+0.19%` | `[Chưa đo riêng]` | `[ ]` |
| `V(MID)` (V) | `9.51 V` | `9.68 V` | `-1.70%` | `[Chờ đo DC tĩnh]` | `[ ]` |
| Dòng tĩnh `Iq` (mA) | `26.4 mA` | `28.24 mA` | `-6.45%` | `[Chờ đo Vin=0]` *(có tải: `179.9 mA`)* | `[ ]` |
| Độ lợi tầng 1 `Av1` (V/V) | `5.31` | `5.63` | `-5.68%` | `[Chưa tách đo riêng]` | `[ ]` |
| Độ lợi tầng 2 `Av2` (V/V) | `135.2` | `127.5` | `+6.02%` | `[Chưa tách đo riêng]` | `[ ]` |
| Độ lợi tổng `Av_tot` (V/V) | `623.3` | `616.1` | `+1.16%` | `~582.7` *(suy từ `Pout`, `XBP1 ~55 dB`)* | `[ ]` |
| Điện áp ra `Vout_rms` @ `5 mVrms` | `3.12 Vrms` *(từ Av)* | `3.060 Vrms` | `+1.96%` | **`~2.913 Vrms`** *(từ `Pout = 1.061 W`)* | `[ ]` |
| Công suất ra loa `Pout` (`8 Ω`) | `1.22 W` *(từ Av)* | `1.170 W` | `+4.27%` | **`1.061 W`** (`XWM1`, `PF=1.0`) | `[ ]` |
| Méo hài tổng `THD` (`1 kHz`) | `< 1.0%` *(có NFB)* | `0.465%` | — | **`0.549%`** (`XDA1`) | `[ ]` |
| Tần số cắt dưới `fL (-3dB)` | `20.2 Hz` | `21.6 Hz` | `-6.36%` | `[Chờ chạy AC Sweep]` | `[ ]` |
| Tần số cắt trên `fH (-3dB)` | `> 20 kHz` | `74.1 kHz` | — | `[Chờ chạy AC Sweep]` | `[ ]` |
| Trở kháng vào `Zin` (`1 kHz`) | `19.56 kΩ` | `19.08 kΩ` | `+2.55%` | `[Chưa đo riêng]` | `[ ]` |
| Trở kháng ra `Zout` (`1 kHz`) | `0.101 Ω` | `0.107 Ω` | `-5.69%` | `[Chưa đo riêng]` | `[ ]` |

### 3.2. Chế độ nguồn lab tối thiểu `VCC = 15.0 V` (`Vin = 5.0 mVrms @ 1 kHz`, `RL = 8 Ω`)

| Đại lượng | Lý thuyết (Floyd) | `ngspice` | Sai lệch ($\Delta_{\text{LT-ng}}$) | Multisim 14.3 | Đo thực tế |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `VCC_PRE` / `V(MID)` (V) | `13.99 V / 7.53 V` | `13.98 V / 7.65 V` | `-1.61%` | `[Chờ đo 15V]` | `[ ] / [ ]` |
| Dòng tĩnh `Iq` (mA) | `18.3 mA` | `19.46 mA` | `-6.01%` | `[Chờ đo 15V]` | `[ ]` |
| `Av_tot` (V/V) | `602.1` | `592.8` | `+1.56%` | `[Chờ đo 15V]` | `[ ]` |
| `Vout_rms` / `Pout` (`8 Ω`) | `3.01 V / 1.13 W` *(từ Av)* | `2.897 V / 1.049 W` | `+3.9% / +7.7%` | `[Chờ đo 15V]` | `[ ] / [ ]` |
| `THD` (`1 kHz`) | `< 3.0%` | `1.497%` | — | `[Chờ đo 15V]` | `[ ]` |
| `fL` / `fH (-3dB)` | `19.5 Hz / > 20 kHz` | `21.5 Hz / 63.9 kHz` | `-9.18%` (`fL`) | `[Chờ đo 15V]` | `[ ] / [ ]` |
| `Zin` / `Zout` (`1 kHz`) | `19.19 kΩ / 0.152 Ω` | `18.52 kΩ / 0.165 Ω` | `+3.62% / -8.16%` | `[Chờ đo 15V]` | `[ ] / [ ]` |

---

## 4. Tóm tắt kiểm chứng góc & Độ tin cậy (`23/23` góc PASS)

- **Biến thiên $\beta_{F1} \in \{120, 255.9, 300\}$:** Mọi góc đều đạt $P_{\text{out}} \ge 1.020\,\text{W}$ và $\text{THD} \le 1.52\%$ (`1.121–1.162 W / <=0.50%` tại `19V`; `1.020–1.055 W / <=1.52%` tại `15V`).
- **Nội trở nguồn $R_{\text{PSU}} \in \{0, 0.5\,\Omega\}$:** Biên độ dao động dưới `20 Hz` trên `MID/VCC_PRE/SPK <= 4.03 mV`; peaking cao tần tới `10 MHz` đạt `<= 0.006 dB` (không tự kích, không motorboating).
- **Ổn định nhiệt (`27°C -> 65°C`):** Tỉ lệ $I_q(65^\circ\text{C}) / I_q(27^\circ\text{C}) = 1.03\times$ ở cả `19V` và `15V`; `V(MID)` dịch chuyển `<= 13 mV`.
- **An toàn hở biến trở (`RVR1 = 1000 Ω`):** `R_vr_lim = 10 Ω` khóa trần $I_q \le 49.30\,\text{mA}$ (`19V, 65°C`), công suất tĩnh sò `<= 0.477 W`.
- **Công suất điện trở:** Lớn nhất là `Re_buf = 300 Ω (1 W)` đạt `346.8 mW = 34.7% <= 50%`; toàn bộ điện trở `0.25 W` còn lại `<= 27.0%` *(trong lõi khuếch đại; `R_LED = 42.8% <= 50%`)*.
