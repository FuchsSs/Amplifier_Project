# TÍNH TOÁN TAY THEO SÁCH FLOYD — REV 3 TOPIC 1 (`1W / 8Ω / Vin = 5 mVrms / 19V DC`)

- **Đối tượng kiểm chứng:** [amp_classAB_v3_topic1.cir](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/amp_classAB_v3_topic1.cir) (commit `867efcb`, nhánh `rev3-topic1`)
- **Tài liệu tham chiếu:** Thomas L. Floyd, *Electronic Devices (Conventional Current Version)* — Các chương BJT DC Bias (Voltage-Divider Bias), Common-Emitter Amplifier (`r'e = 25 mV / IE`), Class-AB Push-Pull & Diode Biasing, Negative Feedback & Low-Frequency Bypass (`fL`).
- **Mục tiêu:** Tính tay độc lập toàn bộ điểm làm việc DC, khuếch đại nhỏ tín hiệu (`Av1`, `Av2`, `Av_tot`), trở kháng vào/ra (`Zin`, `Zout`), tần số cắt dưới (`fL`), công suất tiêu tán điện trở (`Pdiss <= 50%` định mức) và đối chiếu với kết quả SPICE (`libngspice.so.0`) đảm bảo **mọi sai lệch `|Δ| <= 15%`**.

---

## 1. Thông số đầu vào & Mô hình linh kiện quy đổi

- Nguồn danh định: $V_{CC} = 19\,\text{V}$ (dải PSU phòng lab: $15\,\text{V} \dots 19\,\text{V}$).
- Thông số quy đổi BJT nhỏ tín hiệu (`Q2N2222`, `Ic = 1..3 mA`, nhiệt độ $T = 27^\circ\text{C}$, $V_T = 25.85\,\text{mV}$):
  - $V_{BE} \approx 0.67\,\text{V}$ (tầng khuếch đại `Q1_pre`, `Q2_drv`), $V_{BE,\text{buf}} \approx 0.72\,\text{V}$ (`Q2_buf` ở $I_E \approx 32\,\text{mA}$).
  - $\beta_{DC} \approx 180$ (hệ số khuếch đại dòng hiệu dụng của `2N2222A` ở $1\text{--}3\,\text{mA}$ do dòng tái hợp vùng nghèo $I_{se} = 14.34\,\text{fA}$, $N_e = 1.307$).
- Diode bù nhiệt `D1N4148` ($N = 1.752$, $I_s = 2.52\,\text{nA}$, $R_s = 0.568\,\Omega$):
  $$V_D(I_D) = N V_T \ln\!\left(\frac{I_D}{I_s}\right) + I_D R_s$$
- Transistor công suất `TIP41C` ($\beta_{3,AC} = 76.83$, $\beta_{3,DC} \approx 45$ ở $20\text{--}30\,\text{mA}$ do $N_e = 2.0$, $I_s = 460.2\,\text{fA}$) và `TIP42C` ($\beta_{4,AC} = 137.6$, $\beta_{4,DC} \approx 95$, $I_s = 66.19\,\text{fA}$):
  $$V_{BE3} = V_T \ln\!\left(\frac{I_q}{I_{s3}}\right), \qquad V_{BE4} = V_T \ln\!\left(\frac{I_q}{I_{s4}}\right)$$

---

## 2. Tính toán điểm làm việc DC (tại $V_{CC} = 19\,\text{V}$, $T = 27^\circ\text{C}$)

### 2.1. Tầng 1 (`Q1_pre`) & Mạch lọc nguồn tiền khuếch đại (`VCC_PRE`)

Thành phần: $R_{\text{dec}} = 1\,\text{k}\Omega$, $R_{11} = 150\,\text{k}\Omega$, $R_{12} = 33\,\text{k}\Omega$, $R_{c1} = 6.8\,\text{k}\Omega$, $R_{e1,\text{dc}} = R_{e1,\text{unb}} + R_{e1,\text{byp}} = 15 + 1800 = 1815\,\Omega$.

Áp dụng cầu phân áp Thevenin (Floyd Ch. 5):
$$R_{th1} = R_{11} \parallel R_{12} = \frac{150\text{k} \times 33\text{k}}{150\text{k} + 33\text{k}} = 27.049\,\text{k}\Omega$$

Lặp 2 bước từ $V_{CC,\text{PRE}} \approx V_{CC} - 1.37\,\text{V} = 17.63\,\text{V}$:
- $V_{th1} = V_{CC,\text{PRE}} \cdot \frac{33\text{k}}{150\text{k} + 33\text{k}} = 17.63 \times 0.18033 = 3.179\,\text{V}$
- $I_{B1} = \frac{V_{th1} - V_{BE}}{R_{th1} + (\beta + 1) R_{e1,\text{dc}}} = \frac{3.179 - 0.67}{27.049\text{k} + 181 \times 1815} = \frac{2.509}{355.56\text{k}} = 7.056\,\mu\text{A}$
- $I_{C1} = \beta I_{B1} = 180 \times 7.056\,\mu\text{A} = \mathbf{1.270\,\text{mA}}$
- $V_{B1} = V_{th1} - I_{B1} R_{th1} = 3.179 - 7.056\mu \times 27.049\text{k} = \mathbf{2.989\,\text{V}}$
- $V_{E1} = V_{B1} - V_{BE} = 2.989 - 0.67 = \mathbf{2.319\,\text{V}}$
- $I_{R11} = \frac{V_{CC,\text{PRE}} - V_{B1}}{R_{11}} = \frac{17.63 - 2.989}{150\text{k}} = 0.098\,\text{mA}$
- Kiểm tra lại $V_{CC,\text{PRE}}$:
  $$V_{CC,\text{PRE}} = V_{CC} - R_{\text{dec}}(I_{C1} + I_{R11}) = 19 - 1\text{k} \times (1.270 + 0.098)\text{mA} = \mathbf{17.63\,\text{V}}$$
- $V_{C1} = V_{CC,\text{PRE}} - I_{C1} R_{c1} = 17.63 - 1.270\text{mA} \times 6.8\text{k} = \mathbf{8.993\,\text{V}}$
- $V_{CE1} = V_{C1} - V_{E1} = 8.993 - 2.319 = 6.67\,\text{V} > 1\,\text{V}$ (vùng tích cực).

### 2.2. Tầng 2 (`Q2_drv`) & Tầng đệm Emitter (`Q2_buf`)

Thành phần: $R_{21} = 47\,\text{k}\Omega$, $R_{22} = 10\,\text{k}\Omega$, $R_{c2} = 2.7\,\text{k}\Omega$, $R_{e2,\text{dc}} = 10 + 820 = 830\,\Omega$, $R_{e,\text{buf}} = 300\,\Omega$.

- $R_{th2} = 47\text{k} \parallel 10\text{k} = 8.246\,\text{k}\Omega$
- $V_{th2} = V_{CC} \cdot \frac{10\text{k}}{47\text{k} + 10\text{k}} = 19 \times 0.17544 = 3.333\,\text{V}$
- $I_{B2} = \frac{3.333 - 0.67}{8.246\text{k} + 181 \times 830} = \frac{2.663}{158.48\text{k}} = 16.81\,\mu\text{A}$
- $I_{C2} = 180 \times 16.81\,\mu\text{A} = \mathbf{3.025\,\text{mA}}$
- $V_{B2} = 3.333 - 16.81\mu \times 8.246\text{k} = \mathbf{3.195\,\text{V}}$
- $V_{E2} = 3.195 - 0.67 = \mathbf{2.525\,\text{V}}$
- Tính đến dòng base đệm $I_{B,\text{buf}} \approx \frac{9.7\,\text{V}}{196 \times 300\,\Omega} \approx 0.165\,\text{mA}$ chảy qua $R_{c2}$:
  $$V_{C2} = V_{CC} - (I_{C2} + I_{B,\text{buf}}) R_{c2} = 19 - (3.025 + 0.165)\text{mA} \times 2.7\text{k} = \mathbf{10.39\,\text{V}}$$
  *(Nếu bỏ qua $I_{B,\text{buf}}$: $V_{C2} = 10.83\,\text{V}$, sai khác $+4.1\%$ so với SPICE $10.41\,\text{V}$.)*
- $V_{E,\text{BUF}} = V_{C2} - V_{BE,\text{buf}} = 10.39 - 0.72 = \mathbf{9.67\,\text{V}}$, $I_{E,\text{buf}} = \frac{9.67}{300} = 32.2\,\text{mA}$.

### 2.3. Tầng công suất Class-AB (`TIP41C / TIP42C`) — $V(\text{MID})$ & $I_q$

Thành phần chuỗi phân cực: $R_{b1a} + R_{b1b} = 620 + 620 = 1240\,\Omega$, $R_{\text{eff,VR1}} = R_{VR1} \parallel R_{\text{vr\_lim}} = 2 \parallel 10 = 1.667\,\Omega$, $R_{b2} = 1300\,\Omega$, $R_{e3} = R_{e4} = 0.47\,\Omega$.

Giải tự nhất quán vòng KVL phân cực (kể cả dòng nền $I_{B3} = I_q/\beta_{3,DC}$, $I_{B4} = I_q/\beta_{4,DC}$):
- Dòng qua chuỗi diode $D_1, D_2$:
  $$I_D = \frac{V_{CC} - 2 V_D - I_{B3}(R_{b1a}+R_{b1b}) - I_{B4} R_{b2}}{R_{b1a} + R_{b1b} + R_{\text{eff,VR1}} + R_{b2}}$$
  Với $I_q \approx 26.4\,\text{mA}$ ($I_{B3} \approx 0.59\,\text{mA}$, $I_{B4} \approx 0.28\,\text{mA}$):
  $I_D = \frac{19 - 2(0.672) - 0.59\text{m}(1240) - 0.28\text{m}(1300)}{2541.7} = 6.52\,\text{mA}$, suy ra $V_D = 1.752(0.02585)\ln(6.52\text{m}/2.52\text{n}) + 0.00652(0.568) = 0.672\,\text{V}$.
- Tổng áp phân cực $V_{BB} = V_{BN} - V_{BP} = 2 V_D + I_D R_{\text{eff,VR1}} = 2(0.672) + 0.00652(1.667) = 1.355\,\text{V}$.
- Điện áp nút $B_P$ và điểm giữa $\text{MID}$:
  $$V_{BP} = (I_D + I_{B4}) R_{b2} = (6.52 + 0.28)\text{mA} \times 1.3\,\text{k} = 8.835\,\text{V}$$
  $$V_{BN} = V_{BP} + V_{BB} = 8.835 + 1.355 = 10.190\,\text{V}$$
  $$V(\text{MID}) \approx \frac{V_{BN} + V_{BP}}{2} = \mathbf{9.512\,\text{V}} \quad (\text{SPICE: } 9.676\,\text{V}, \; \Delta = -1.70\%)$$
- Dòng tĩnh tầng công suất $I_q$:
  $$V_{BE3} + V_{BE4} = 0.02585 \ln\!\left(\frac{0.0264}{460.2\text{f}}\right) + 0.02585 \ln\!\left(\frac{0.0264}{66.19\text{f}}\right) = 0.640 + 0.690 = 1.330\,\text{V}$$
  $$I_q = \frac{V_{BB} - (V_{BE3} + V_{BE4})}{R_{e3} + R_{e4}} = \frac{1.355 - 1.330}{0.47 + 0.47} = \mathbf{26.4\,\text{mA}} \quad (\text{SPICE: } 28.24\,\text{mA}, \; \Delta = -6.45\%)$$

---

## 3. Tính toán tín hiệu nhỏ AC tại $1\,\text{kHz}$ ($V_{CC} = 19\,\text{V}$)

### 3.1. Điện trở nội emitter (Floyd: $r'_e = 25\,\text{mV} / I_E$)
- $r'_{e1} = \frac{25\,\text{mV}}{1.270\,\text{mA}} = 19.69\,\Omega$
- $r'_{e2} = \frac{25\,\text{mV}}{3.025\,\text{mA}} = 8.26\,\Omega$
- $r'_{e,\text{buf}} = \frac{25\,\text{mV}}{32.2\,\text{mA}} = 0.78\,\Omega$
- $r'_{e,\text{out}} = \frac{25\,\text{mV}}{26.4\,\text{mA}} = 0.95\,\Omega$

### 3.2. Độ lợi vòng hở từng tầng ($A_{1,OL}$, $A_{v2}$, $A_{v,\text{buf}}$, $A_{v,AB}$)
- **Tầng 2 (`Q2_drv` + đệm `Q2_buf`):**
  Ở trạng thái tĩnh Class-AB, cả `TIP41C` và `TIP42C` đều dẫn dòng nhỏ tín hiệu song song qua $C_{\text{bias}} = 47\,\mu\text{F}$:
  - $R_{\text{in,Q3}} = \beta_{3,AC}(r'_{e,\text{out}} + R_{e3} + R_L) = 76.83 \times (0.95 + 0.47 + 8) = 724\,\Omega$
  - $R_{\text{in,Q4}} = \beta_{4,AC}(r'_{e,\text{out}} + R_{e4} + R_L) = 137.6 \times (0.95 + 0.47 + 8) = 1296\,\Omega$
  - $R_{\text{in,AB}} = R_{\text{in,Q3}} \parallel R_{\text{in,Q4}} = 464\,\Omega$
  - Nhờ `Cboot` ($100\,\mu\text{F}$), trở kháng AC nhìn lên $R_{b1b}$ được bootstrap rất lớn ($\gg R_{b2}$); tải tại nút `NX` là $R_{NX} \approx R_{b2} \parallel R_{\text{in,AB}} = 1300 \parallel 464 = 342\,\Omega$.
  - Trở kháng vào tầng đệm:
    $$R_{\text{in,buf}} = \beta_{\text{ac}}\!\left[r'_{e,\text{buf}} + (R_{e,\text{buf}} \parallel R_{NX})\right] = 180 \times [0.78 + (300 \parallel 342)] = 28.9\,\text{k}\Omega$$
  - Tải cực thu `Q2_drv`: $R_{c2,\text{eff}} = R_{c2} \parallel R_{\text{in,buf}} = 2.7\text{k} \parallel 28.9\text{k} = 2.469\,\text{k}\Omega$.
  - **Độ lợi Tầng 2:**
    $$A_{v2} = \frac{R_{c2,\text{eff}}}{r'_{e2} + R_{e2,\text{unb}}} = \frac{2469}{8.26 + 10} = \mathbf{135.2} \quad (\text{SPICE: } 127.5, \; \Delta = +6.0\%)$$
  - Độ lợi tầng đệm: $A_{v,\text{buf}} = \frac{159.9}{0.78 + 159.9} = 0.995$.
  - Độ lợi tầng công suất Class-AB: $A_{v,AB} = \frac{R_L}{R_L + (R_{e3} \parallel R_{e4}) + r'_{e,\text{out}}/2} = \frac{8}{8 + 0.235 + 0.474} = 0.919$.

- **Tầng 1 (`Q1_pre`) vòng hở:**
  - $R_{\text{in,B2}} = \beta_{\text{ac}}(r'_{e2} + R_{e2,\text{unb}}) = 180 \times (8.26 + 10) = 3.287\,\text{k}\Omega$.
  - $R_{c1,\text{eff}} = R_{c1} \parallel R_{21} \parallel R_{22} \parallel R_{\text{in,B2}} = 6.8\text{k} \parallel 47\text{k} \parallel 10\text{k} \parallel 3.287\text{k} = 1.747\,\text{k}\Omega$.
  - $A_{1,OL} = \frac{R_{c1,\text{eff}}}{r'_{e1} + R_{e1,\text{unb}}} = \frac{1747}{19.69 + 15} = 50.36$.

### 3.3. Hồi tiếp âm toàn cục ($R_{fb} = 11\,\text{k}\Omega$ về `E1`) — $A_{v1}$, $A_{v,\text{tot}}$, $Z_{\text{in}}$

- Độ lợi vòng hở từ `BASE1` ra `SPK`:
  $$A_{OL} = A_{1,OL} \cdot A_{v2} \cdot A_{v,\text{buf}} \cdot A_{v,AB} = 50.36 \times 135.2 \times 0.995 \times 0.919 = 6226$$
- Hệ số hồi tiếp:
  $$B = \frac{R_{e1,\text{unb}}}{R_{fb} + R_{e1,\text{unb}}} = \frac{15}{11000 + 15} = 0.0013618$$
- Độ lợi vòng kín từ `BASE1` ra `SPK`:
  $$A_{v,CL(B1)} = \frac{A_{OL}}{1 + A_{OL} B} = \frac{6226}{1 + 6226 \times 0.0013618} = \frac{6226}{9.479} = 656.8$$
- **Độ lợi Tầng 1 trong vòng kín (`|V(COL1)/V(BASE1)|`):**
  $$A_{v1} = \frac{A_{v,CL(B1)}}{A_{v2} \cdot A_{v,\text{buf}} \cdot A_{v,AB}} = \frac{656.8}{135.2 \times 0.995 \times 0.919} = \mathbf{5.31} \quad (\text{SPICE: } 5.63, \; \Delta = -5.7\%)$$
- **Trở kháng vào `Zin` tại `IN_LAB`:**
  Dòng cực gốc $Q_1$: $i_{b1} = \frac{i_{c1}}{\beta_{\text{ac}}} = \frac{A_{v1} \cdot v_{b1}}{\beta_{\text{ac}} R_{c1,\text{eff}}}$, nên:
  $$Z_{\text{in,B1}} = \frac{\beta_{\text{ac}} R_{c1,\text{eff}}}{A_{v1}} = \frac{180 \times 1747}{5.313} = 59.19\,\text{k}\Omega$$
  $$Z_{\text{in}} = R_{rf} + (R_{11} \parallel R_{12} \parallel Z_{\text{in,B1}}) = 1\,\text{k} + (150\text{k} \parallel 33\text{k} \parallel 59.19\text{k}) = 1\,\text{k} + 18.56\,\text{k} = \mathbf{19.56\,\text{k}\Omega} \quad (\text{SPICE: } 19.08\,\text{k}\Omega, \; \Delta = +2.6\%)$$
- **Độ lợi tổng `Av_tot = |V(SPK)/V(IN_LAB)|`:**
  $$A_{v,\text{tot}} = A_{v,CL(B1)} \cdot \frac{Z_{\text{in}} - R_{rf}}{Z_{\text{in}}} = 656.8 \times \frac{18.56\text{k}}{19.56\text{k}} = \mathbf{623.3} \quad (\text{SPICE: } 616.1, \; \Delta = +1.2\%)$$

### 3.4. Trở kháng ra `Zout` tại `SPK` ($1\,\text{kHz}$)

- Trở kháng tầng driver tại `NX`: $Z_{\text{drv}} = \left(r'_{e,\text{buf}} + \frac{R_{c2}}{\beta_{\text{ac}}}\right) \parallel R_{e,\text{buf}} = (0.78 + 15.0) \parallel 300 = 15.0\,\Omega$.
- Trở kháng nhìn vào `Q3_out || Q4_out` (cộng $r_d \approx 6.7\,\Omega$ của diode phân cực):
  $Z_{Q3,OL} = r'_{e,\text{out}} + R_{e3} + \frac{Z_{\text{drv}} + r_d}{\beta_{3,AC}} = 0.95 + 0.47 + \frac{21.7}{76.83} = 1.70\,\Omega$
  $Z_{Q4,OL} = 0.95 + 0.47 + \frac{21.7 + 1.67}{137.6} = 1.59\,\Omega$
  $Z_{\text{mid},OL} = 1.70 \parallel 1.59 = 0.822\,\Omega$ (SPICE mở vòng đo trực tiếp `0.907 Ω` bao gồm thêm `Rb` nội tại).
- Tính cả dung kháng $C_{\text{out}} = 1000\,\mu\text{F}$ tại $1\,\text{kHz}$ ($X_{C,\text{out}} = \frac{1}{2\pi \cdot 1000 \cdot 10^{-3}} = 0.159\,\Omega$):
  $$Z_{\text{out},OL} = \sqrt{Z_{\text{mid},OL}^2 + X_{C,\text{out}}^2} = \sqrt{0.822^2 + 0.159^2} = 0.837\,\Omega$$
- Khi test $Z_{\text{out}}$ (`IN_LAB` nối mass AC), cực gốc `Q1` thấy trở kháng nguồn $R_{b,\text{src}} = R_{rf} \parallel R_{11} \parallel R_{12} = 964\,\Omega$, tạo hệ số suy giảm tại `BASE1`:
  $$\alpha_{B1} = \frac{r_{\pi1}}{r_{\pi1} + R_{b,\text{src}}} = \frac{180 \times 19.69}{3544 + 964} = 0.786$$
- Độ lợi vòng không tải (`Av_AB_nl = 1.0`): $T_{nl} = (A_{1,OL} A_{v2} A_{v,\text{buf}}) \cdot B \cdot \alpha_{B1} = 6774 \times 0.0013618 \times 0.786 = 7.25$.
- **Trở kháng ra vòng kín:**
  $$Z_{\text{out}} = \frac{Z_{\text{out},OL}}{1 + T_{nl}} = \frac{0.837}{1 + 7.25} = \mathbf{0.101\,\Omega} \quad (\text{SPICE: } 0.1073\,\Omega, \; \Delta = -5.7\%)$$

### 3.5. Tần số cắt dưới `fL` (-3 dB)

- Do `C_fb` ($0.14\,\text{Hz}$), `Cin` ($0.81\,\text{Hz}$), `C_c1` ($1.7\,\text{Hz}$) có cực rất thấp và `Cout` nằm **bên trong** vòng hồi tiếp âm $R_{fb}$, cực quyết định `fL` là tụ bypass **`Ce1 = 470 µF`** nối tiếp với `Re1_unb = 15 Ω` ở nhánh hồi tiếp âm `E1`:
  - Độ lợi vòng kín bắt đầu giảm $-3\,\text{dB}$ khi dung kháng $|X_{Ce1}|$ đạt ngưỡng $R_{e1,\text{eff}} = R_{e1,\text{unb}} + \frac{R_{fb}}{A_{OL}} = 15 + \frac{11000}{6226} = 16.77\,\Omega$.
  $$f_L = \frac{1}{2\pi \cdot R_{e1,\text{eff}} \cdot C_{e1}} = \frac{1}{2\pi \times 16.77 \times 470\,\mu\text{F}} = \mathbf{20.2\,\text{Hz}} \quad (\text{SPICE: } 21.57\,\text{Hz}, \; \Delta = -6.4\%)$$

---

## 4. Bảng tổng hợp đối chiếu Tính tay Floyd vs. SPICE ($V_{CC} = 19\,\text{V}$ và $15\,\text{V}$)

| Thông số | Tính tay $19\,\text{V}$ | SPICE $19\,\text{V}$ | Sai lệch $\Delta_{19\text{V}}$ | Tính tay $15\,\text{V}$ | SPICE $15\,\text{V}$ | Sai lệch $\Delta_{15\text{V}}$ | Đạt ($\le 15\%$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `VCC_PRE` (V) | `17.63` | `17.63` | `-0.01%` | `13.99` | `13.98` | `+0.02%` | PASS |
| `VB1` (V) | `2.989` | `2.968` | `+0.69%` | `2.381` | `2.359` | `+0.94%` | PASS |
| `VE1` (V) | `2.319` | `2.318` | `+0.03%` | `1.711` | `1.716` | `-0.31%` | PASS |
| `IC1` (mA) | `1.270` | `1.269` | `+0.09%` | `0.938` | `0.940` | `-0.22%` | PASS |
| `VC1` (V) | `8.993` | `9.002` | `-0.10%` | `7.610` | `7.594` | `+0.22%` | PASS |
| `VB2` (V) | `3.195` | `3.193` | `+0.07%` | `2.530` | `2.524` | `+0.22%` | PASS |
| `VE2` (V) | `2.525` | `2.520` | `+0.18%` | `1.860` | `1.859` | `+0.02%` | PASS |
| `IC2` (mA) | `3.025` | `3.019` | `+0.19%` | `2.228` | `2.227` | `+0.05%` | PASS |
| `VC2` (V) | `10.39` | `10.41` | `-0.19%` | `8.600` | `8.619` | `-0.22%` | PASS |
| `V(MID)` (V) | `9.512` | `9.676` | `-1.70%` | `7.526` | `7.649` | `-1.61%` | PASS |
| `Iq` (mA) | `26.42` | `28.24` | `-6.45%` | `18.29` | `19.46` | `-6.01%` | PASS |
| `Av1` | `5.31` | `5.63` | `-5.68%` | `6.11` | `6.45` | `-5.21%` | PASS |
| `Av2` | `135.2` | `127.5` | `+6.02%` | `116.5` | `110.3` | `+5.66%` | PASS |
| `Av_tot` | `623.3` | `616.1` | `+1.16%` | `602.1` | `592.8` | `+1.56%` | PASS |
| `Zin` (k$\Omega$) | `19.56` | `19.08` | `+2.55%` | `19.19` | `18.52` | `+3.62%` | PASS |
| `Zout` ($\Omega$) | `0.101` | `0.107` | `-5.69%` | `0.152` | `0.165` | `-8.16%` | PASS |
| `fL` (Hz) | `20.2` | `21.6` | `-6.36%` | `19.5` | `21.5` | `-9.18%` | PASS |

> **Sai lệch lớn nhất (Max $|\Delta|$):** **`6.45%`** tại $V_{CC} = 19\,\text{V}$ và **`9.18%`** tại $V_{CC} = 15\,\text{V}$ — toàn bộ 17 chỉ tiêu đều nằm sâu trong ngưỡng `<= 15%`.

---

## 5. Công suất tiêu tán điện trở (`Pdiss <= 50%` định mức, $V_{CC} = 19\,\text{V}$)

Tính theo $P_{DC} = \frac{\Delta V_{DC}^2}{R}$ và trường hợp xấu nhất khi chạy tải $1\,\text{kHz}$ ($V_{\text{in}} = 5\,\text{mV}_{\text{rms}} \Rightarrow P_{\text{out}} \approx 1.16\,\text{W}$, $V_{\text{spk,rms}} \approx 3.04\,\text{V}$):

| Điện trở | Giá trị | Định mức | $P_{DC}$ tính tay | $P_{DC}$ SPICE | $P_{RMS,\text{tải}}$ SPICE | Tỉ lệ $P / P_{\text{định mức}}$ | Đạt ($\le 50\%$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Re_buf` | `300 Ω` | `1.0 W` | `311.6 mW` | `311.6 mW` | `346.7 mW` | **`34.7%`** | PASS |
| `Rb2` | `1.3 kΩ` | `0.25 W` | `61.5 mW` | `61.9 mW` | `67.6 mW` | `27.0%` | PASS |
| `Rb1a` | `620 Ω` | `0.25 W` | `30.7 mW` | `30.3 mW` | `47.3 mW` | `18.9%` | PASS |
| `Rb1b` | `620 Ω` | `0.25 W` | `30.7 mW` | `30.3 mW` | `32.3 mW` | `12.9%` | PASS |
| `Rc2` | `2.7 kΩ` | `0.25 W` | `27.5 mW` | `27.4 mW` | `31.9 mW` | `12.8%` | PASS |
| `Rc1` | `6.8 kΩ` | `0.25 W` | `11.0 mW` | `11.0 mW` | `11.0 mW` | `4.4%` | PASS |
| `Re3`, `Re4` | `0.47 Ω` | `>= 1.0 W` *(lắp `5 W`)* | `0.33 mW` | `0.38 mW` | `35.0 mW` | `3.5%` *(theo 1W)* | PASS |
| `Re2_byp` | `820 Ω` | `0.25 W` | `7.6 mW` | `7.6 mW` | `7.6 mW` | `3.0%` | PASS |
| `R21` | `47 kΩ` | `0.25 W` | `5.3 mW` | `5.3 mW` | `5.3 mW` | `2.1%` | PASS |
| `Re1_byp` | `1.8 kΩ` | `0.25 W` | `2.9 mW` | `2.9 mW` | `2.9 mW` | `1.2%` | PASS |
| `R_dec` | `1.0 kΩ` | `0.25 W` | `1.9 mW` | `1.9 mW` | `1.9 mW` | `0.8%` | PASS |

*Ghi chú thiết kế thực tế:* Trên PCB Rev 3, `Re_buf = 300 Ω` bắt buộc dùng điện trở **`1 W`** (`34.7% <= 50%`); toàn bộ các điện trở khác đạt `<= 27.0%` với loại `0.25 W` (hoặc `3.5%` với `Re3/Re4` loại `1 W` / `5 W`).

---

## 6. Tóm tắt kết quả kiểm chứng góc đầy đủ (`verify_v3_corners.py`)

Chạy độc lập bằng [verify_v3_corners.py](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/verify_v3_corners.py) trên toàn bộ 23 tổ hợp góc (kết quả lưu tại [results_verify_v3_corners.txt](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/results_verify_v3_corners.txt)):
- **`VCC ∈ {15V, 19V}` × `BF1 ∈ {120, 255.9, 300}`** (trạng thái xác lập `180–200 ms`): `Pout = 1.020 W .. 1.162 W` (`>= 1.0 W`), `THD = 0.46% .. 1.52%` (`< 3.0%`).
- **`RPSU ∈ {0, 0.5 Ω}` (motorboating & ổn định AC tới `10 MHz`)**: Biên độ dao động dưới `20 Hz` trên `MID/VCC_PRE/SPK <= 4.03 mV` (có tín hiệu) và `<= 7.99 mVpp` (khởi động `uic` sau xác lập); AC peaking `<= 0.006 dB` (`< 1.0 dB`), `fL = 20.9 .. 21.6 Hz`, `fH = 63.7 .. 74.1 kHz`.
- **Nhiệt độ `Temp ∈ {27°C, 65°C}`**: `V(MID)` dịch chuyển `<= 13 mV`, `Iq(65°C) / Iq(27°C) = 1.03×` (`28.24 -> 29.19 mA` @ `19V`, `19.46 -> 20.09 mA` @ `15V`) — không trôi nhiệt.
- **Lỗi hở biến trở `VR1-open` (`RVR1 = 1000 Ω`, bảo vệ bởi `R_vr_lim = 10 Ω`)**: `Iq <= 49.30 mA` (`< 80 mA`), công suất tĩnh sò `<= 0.477 W`.
- **Tổng kết:** **23/23 kiểm tra PASS**.
