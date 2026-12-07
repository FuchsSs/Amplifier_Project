# Hướng Dẫn Thực Hành Mô Phỏng Multisim 14.3: Mạch Khuếch Đại Âm Thanh Class-AB OTL (12V – 8Ω)

> **Tài liệu dành cho người mới bắt đầu** — Bám sát 100% sơ đồ nguyên lý 5 khối và bộ linh kiện bạn đã chốt trong [Chat1.pdf](file:///home/fuchs/Documents/Amplifier_Project/Chat1.pdf) (trang 20–21). Toàn bộ các thông số kỳ vọng trong bài hướng dẫn này đã được chạy kiểm chứng trước bằng nhân mô phỏng SPICE (`ngspice`) trên netlist [amp_classAB.cir](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/amp_classAB.cir).

---

## 1. Chuẩn bị trước khi vẽ mạch trên Multisim 14.3

1. **Mở Multisim 14.3** (trên máy Ubuntu của bạn đang chạy qua Wine).
2. **Lưu file ngay từ đầu** (`File > Save As`) theo đường dẫn trong cửa sổ Wine:
   `Z:\home\fuchs\Documents\Amplifier_Project\Multisim_Sim\Amplifier_ClassAB.ms14`
3. **Quy tắc an toàn số 1:** Trong Multisim, **luôn nhấn nút Stop (hình vuông đỏ)** trước khi thêm, xóa, nối dây hoặc sửa giá trị linh kiện. Khi đang ở trạng thái *Run* (nút tam giác xanh), bạn chỉ được phép bấm phím vặn biến trở hoặc xem màn hình máy đo.

---

## 1B. Bản đồ sắp xếp sơ đồ gọn gàng (Khắc phục lỗi rối dây khi mở file `.cir`)

> [!IMPORTANT]
> **Tại sao khi bạn mở trực tiếp file `amp_classAB.cir` trên Multisim lại bị rối tung?**
> File `.cir` là netlist văn bản dùng cho bộ giải dòng lệnh `ngspice`, **không chứa tọa độ X/Y hay góc xoay**. Khi nhập vào Multisim (`File > Open > amp_classAB.cir`), Multisim tự rải linh kiện ngẫu nhiên (`Cout` và `RL` bị ném sang mép trái, `Q1` lên góc phải, `Q2` nằm ngang, chèn thêm 2 nguồn pin `0 V` giả lập `VITOT`/`VIQ`, biến trở `VR1`/`VR_vol` bị biến thành điện trở cố định và tụ hóa mất cực `+`/`-`).

Xem ảnh sơ đồ bố trí chuẩn 5 khối tại: [SO_DO_BO_TRI_MULTISIM.png](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/SO_DO_BO_TRI_MULTISIM.png)

Bạn có **2 cách xử lý** ngay bây giờ:
- **Cách 1 (Khuyên dùng — Sạch đẹp 100%, dễ nhất):** Đóng tab `amp_classAB.cir`, nhấn `Ctrl + N` mở trang mới (`Amplifier_ClassAB.ms14`), rồi đặt linh kiện từ trái sang phải đúng theo ảnh [SO_DO_BO_TRI_MULTISIM.png](file:///home/fuchs/Documents/Amplifier_Project/Multisim_Sim/SO_DO_BO_TRI_MULTISIM.png). Cách này giúp bạn có đủ `POTENTIOMETER` vặn chỉnh được, `CAP_ELECTROLIT` đúng cực `+`, bỏ 2 nguồn `0 V` thừa và cắm sẵn máy đo.
- **Cách 2 (Dọn trực tiếp trên tab `amp_classAB` đang mở):**
  1. **Xóa linh kiện giả của `ngspice`:** Chọn `VITOT (0V)` và `VIQ (0V)` $\rightarrow$ nhấn `Delete`, nối thẳng dây lại (hoặc gắn Ampe kế `XMM4` / `XMM3` vào đúng chỗ đó).
  2. **Cắt bỏ dây nguồn/mass chạy vòng vèo:** Xóa bớt các dây đỏ nối dài `VCC` và dây `GND` chạy cắt ngang màn hình; thay bằng đặt cục bộ biểu tượng **`VCC`** (`Sources > POWER_SOURCES > VCC`) ở đỉnh mỗi cột và **`GROUND`** ở đáy mỗi cột (trong Multisim các biểu tượng cùng tên tự động nối điện với nhau!).
  3. **Sắp xếp lại theo 5 cột từ Trái $\rightarrow$ Phải:** Kéo cụm `V1, C_pwr, C_dec` sang **mép trái**; đặt `XFG1` (thay `VGEN`) + `VR_vol` + `Cin` ở cột 2; gom cụm `R1, R2, Q1, Rc, Re1, Re2, Ce, C_c` vào cột 3 ở giữa; xếp thẳng hàng dọc `R_b1 -> D1 -> VR1 -> D2 -> R_b2` ở cột 4 và đứng thẳng đối xứng `Q2 (TIP41C)` phía trên `Re3/Re4` phía trên `Q3 (TIP42C)` ở cột 5; kéo `Cout` và `RL` sang **mép phải**.
  4. **Phím tắt xoay & lật cho thẳng hàng:** Chọn linh kiện $\rightarrow$ nhấn `Ctrl + R` (xoay 90°), `Alt + X` (lật ngang), `Alt + Y` (lật dọc). Dùng `Ctrl + R` xoay thẳng đứng `Q2`, quay `Q3` sao cho cực **Emitter có mũi tên chỉ vào nằm ở trên**, và xoay nằm ngang `Cin`, `C_c`, `Cout`.
  5. **Thay `RVR1`, `RVR_VOL`, `VGEN`:** Xóa `RVR1 (50Ω)` thay bằng `POTENTIOMETER 1k` (`Key=A`, `Increment=0.5%`, khởi đầu `0%`); xóa `RVR_VOL` + `VGEN` thay bằng `POTENTIOMETER 10k` + máy phát sóng `XFG1`.

---

## 2. Bảng tra linh kiện trong Multisim (`Place > Component`)

Vào menu `Place > Component` (phím tắt `Ctrl + W`), chọn Database là **`Master Database`**. Nếu tìm theo nhóm cây thư mục không thấy ngay, bạn bấm thẳng vào ô **Component** để gõ tên mã linh kiện tìm kiếm cho nhanh.

| Ký hiệu trên sơ đồ | Linh kiện thực tế bạn đã chốt | Group (Nhóm) trong Multisim | Family (Họ) | Tên Component cần chọn | Ghi chú & Thiết lập thông số quan trọng |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **`V1`** | Adapter nguồn đơn `12V DC` | `Sources` | `POWER_SOURCES` | `DC_POWER` | Nhấp đúp đổi Voltage thành **`12 V`**. |
| **`GND`** | Mass chung của mạch | `Sources` | `POWER_SOURCES` | `GROUND` | Bắt buộc phải có ít nhất 1 biểu tượng đất `0 V` trên mạch, nếu thiếu SPICE sẽ báo lỗi không chạy được. |
| **`Q1`** | Transistor NPN `2N2222` | `Transistors` | `BJT_NPN` | `2N2222A` *(hoặc `2N2222`)* | Tầng tiền khuếch đại điện áp (CE). |
| **`Q2`** | Transistor công suất NPN `TIP41C` | `Transistors` | `BJT_NPN` | `TIP41C` | Nửa chu kỳ dương tầng Push-Pull. |
| **`Q3`** | Transistor công suất PNP `TIP42C` | `Transistors` | `BJT_PNP` | `TIP42C` | Nửa chu kỳ âm tầng Push-Pull. Lưu ý quay đúng chiều Emitter lên trên (về phía `Re4`), Collector xuống dưới (về `GND`). |
| **`D1`, `D2`** | Diode bù nhiệt `1N4148` | `Diodes` | `DIODE` | `1N4148` | Đặt theo chiều thuận từ trên xuống dưới (Anode ở trên về phía `VCC`, Cathode có vạch ở dưới về phía `GND`). |
| **`R1`..`Rb2`** | Điện trở tín hiệu `1/4W` | `Basic` | `RESISTOR` | Chọn trị số gần nhất rồi nhấp đúp sửa | Nhập đúng: `R1 = 100k`, `R2 = 15k`, `Rc = 5.6k`, `Re1 = 330`, `Re2 = 680`, `R_b1 = 1k`, `R_b2 = 1k`. |
| **`Re3`, `Re4`** | Trở sứ Emitter công suất `0.47Ω` | `Basic` | `RESISTOR` | `1` rồi sửa lại Value | Nhấp đúp sửa Value thành **`0.47`** (đơn vị Ohm). |
| **`VR_vol`** | Biến trở xoay chỉnh âm lượng `B10K` | `Basic` | `POTENTIOMETER` | `10k` | Đặt phím điều khiển `Key = B`, `Increment = 5%`, khởi đầu ở **`100%`** (hoặc `50%`) khi đo. |
| **`VR1`** | Biến trở vi chỉnh `3296W 1kΩ` | `Basic` | `POTENTIOMETER` | `1k` | **Rất quan trọng:** Đặt `Key = A`, `Increment = 0.5%` (hoặc `1%`), khởi đầu ở **`0%`** (`0 Ω`)! Nối chân giữa (wiper) chập với 1 chân bìa để dùng như biến trở 2 chân mắc nối tiếp giữa `D1` và `D2`. |
| **`C_pwr`, `Cin`, `Ce`, `C_c`, `Cout`** | Tụ hóa phân cực (`≥ 25V/35V`) | `Basic` | `CAP_ELECTROLIT` | Chọn rồi sửa Value | **Cực tính cực kỳ quan trọng:**<br>• `C_pwr (2200uF)`: `+` nối `VCC`, `-` nối `GND`.<br>• `Cin (10uF)`: `+` nối `BASE1`, `-` nối về `VR_vol` (vì `BASE1 ≈ +1.49V`).<br>• `Ce (47uF)`: `+` nối `E1B` (hoặc `E1`), `-` nối `GND`.<br>• `C_c (10uF)`: `+` nối `COL1` (`7.29V`), `-` nối về `NX` (`~5.97V`).<br>• `Cout (1000uF)`: `+` nối `MID` (`~6V`), `-` nối về `SPK` (`0V`). |
| **`C_dec`** | Tụ gốm lọc nhiễu `100nF` | `Basic` | `CAPACITOR` | `100nF` | Tụ không phân cực, nối sát chân `VCC` xuống `GND`. |
| **`RL`** *(Thay cho loa)* | Loa toàn dải `8Ω` (`20W`) | `Basic` | `RESISTOR` | `8` (gõ `8` Ohm) | **Giải thích cho người mới:** Multisim không có mô hình loa điện-cơ phát nhạc thực tế. Ta dùng điện trở tải `8 Ω` đặt tên `RL` làm mô hình tải chuẩn của loa để đo điện áp, công suất, méo hài (THD) và đáp ứng tần số (Bode). |

> [!NOTE]
> **Lưu ý về sai lệch mô hình SPICE:** Mô hình bán dẫn `2N2222A`, `TIP41C`, `TIP42C`, `1N4148` tích hợp sẵn trong thư viện của Multisim có thể khác nhẹ bộ tham số nội bộ so với mô hình trong `ngspice` (sai lệch thông thường khoảng $\pm 10\%$). Đặc biệt ở `VR1`, bạn **hãy vặn theo đồng hồ đo dòng `XMM3` trên Multisim** để đạt $I_q = 20\text{--}30\text{ mA}$ thay vì chép cứng số Ohm.

---

## 3. Đặt tên các nút dây (Net Labeling) cho dễ đo và đọc đồ thị

Nếu để mặc định, Multisim sẽ tự đặt tên dây là `1`, `2`, `3`... rất khó theo dõi khi xem bảng `DC Operating Point` hay chọn biến vẽ đồ thị. Bạn nên đặt tên rõ ràng như sau:
- **Cách làm:** Nhấp đúp chuột trái vào đoạn dây cần đặt tên $\rightarrow$ trong tab **Net**, gõ tên vào ô **Net name** $\rightarrow$ tick chọn **Show net name** nếu muốn hiện tên lên sơ đồ $\rightarrow$ bấm **OK**.

Danh sách các Net cần đặt:
1. `VCC`: đường nguồn `+12V` phía trên cùng.
2. `IN`: chân giữa (wiper) của biến trở `VR_vol` (tín hiệu âm thanh đi vào tụ `Cin`).
3. `BASE1`: cực Base của `Q1` (điểm nối giữa `Cin`, `R1`, `R2`).
4. `E1`: cực Emitter của `Q1` (đầu trên của `Re1`).
5. `E1B`: điểm nối giữa `Re1 (330Ω)` và `Re2 (680Ω)`.
6. `COL1`: cực Collector của `Q1` (điểm nối `Rc` và cực `+` của `C_c`).
7. `BN`: cực Base của `Q2 (TIP41C)` (giữa `R_b1` và Anode `D1`).
8. `NX`: điểm nối giữa Cathode `D1`, tụ `C_c` và đầu trên biến trở `VR1`.
9. `NY`: đầu dưới biến trở `VR1` nối vào Anode `D2`.
10. `BP`: cực Base của `Q3 (TIP42C)` (giữa Cathode `D2` và `R_b2`).
11. `MID`: điểm giữa tầng công suất (giữa `Re3` và `Re4`, nối vào cực `+` của `Cout`).
12. `SPK`: đầu ra sau tụ `Cout` nối vào điện trở tải loa `RL`.

---

## 4. Trình tự lắp & kiểm tra từng khối (Dành cho người mới)

Đừng vẽ hết cả mạch một lúc rồi mới bấm chạy — nếu có lỗi sẽ rất khó tìm. Hãy lắp theo đúng **4 bước** sau, xong bước nào bấm **Run** kiểm tra bước đó:

1. **Bước 1 — Lắp Khối Nguồn (`V1`, `C_pwr`, `C_dec`, `GND`):**
   - Nối `V1 = 12V`, `C_pwr = 2200µF`, `C_dec = 100nF` về `GND`. Đặt tên net `VCC`.
   - Kiểm tra nhanh bằng đồng hồ `XMM` hoặc Probe: `V(VCC) = +12.00 V`.
2. **Bước 2 — Lắp Tầng 1 Tiền khuếch đại (`R1`, `R2`, `Q1`, `Rc`, `Re1`, `Re2`, `Ce`, `Cin`):**
   - Tạm thời **chưa nối `C_c` sang tầng 2**. Tạm nối đầu vào `IN` qua tụ `Cin` (hoặc để hở `IN`).
   - Bấm **Run** và kiểm tra các mức áp tĩnh tại Tầng 1:
     - `V(BASE1) ≈ 1.49 V` | `V(E1) ≈ 0.86 V` | `V(E1B) ≈ 0.58 V` | `V(COL1) ≈ 7.29 V`.
   - Nếu `V(COL1)` lệch quá xa khoảng `6.5 V – 7.8 V`, hãy kiểm tra lại giá trị `R1 (100k)`, `R2 (15k)`, `Rc (5.6k)` hoặc xem có cắm nhầm chân `Q1` không.
3. **Bước 3 — Lắp Tầng 2 Phân cực & Công suất (`R_b1`, `D1`, `VR1`, `D2`, `R_b2`, `Q2`, `Q3`, `Re3`, `Re4`) + `Cout` + `RL`:**
   - **Trước khi bấm Run:** Kiểm tra lại `VR1` đang ở mức **`0%` (`0 Ω`)**!
   - Cắm ampe kế `XMM3` nối tiếp từ `VCC` vào cực Collector của `Q2` để canh dòng tĩnh $I_q$, và vôn kế `XMM1` tại `MID`.
   - Bấm **Run**: kiểm tra `V(MID) ≈ 6.00 V` ($\approx V_{CC}/2$). Nếu `VR1` ở `0%` mà $I_q$ khoảng `15–20 mA`, bạn nhấn phím tăng `VR1` cực nhẹ (mỗi lần `0.5%`) để chỉnh $I_q$ lên khoảng **`25 mA`** (`20–30 mA`).
4. **Bước 4 — Ghép toàn mạch & Cắm bộ máy đo:**
   - Bấm **Stop**. Nối tụ liên lạc `C_c (10µF)` giữa `COL1` và `NX`.
   - Lắp thêm `VR_vol (10k)` ở ngõ vào `IN` và cắm đầy đủ các máy đo ở Mục 5.

---

## 5. Bảng "Máy đo cắm sẵn" trên sơ đồ Multisim

Trong thanh công cụ **Instruments** (cột dọc mép phải màn hình Multisim), bạn lấy các thiết bị đo dưới đây và đấu sẵn vào mạch để quan sát mọi thông số chỉ với 1 cú bấm **Run**:

| Thiết bị (Mã trên thanh Instruments) | Vị trí đấu dây trong mạch | Cách cài đặt thông số máy đo | Giá trị kỳ vọng (Đã kiểm chứng bằng `ngspice` ở `VR1` chỉnh $I_q \approx 25\text{ mA}$) |
| :--- | :--- | :--- | :--- |
| **`XFG1`**<br>*(Function Generator)* | • Cực `+` nối vào đầu trên `VR_vol`<br>• Cực `COM` nối `GND`<br>*(Đặt `VR_vol` ở `100%`)* | • Dạng sóng: **Sine**<br>• Frequency: **`1 kHz`**<br>• Amplitude: khởi đầu **`100 mVp`** *(hoặc `50 mVp`)*<br>• Offset: **`0 V`** | Tạo sóng sin chuẩn $1\text{ kHz}$ đầu vào (`V(IN) = 100 mVp` khi `VR_vol = 100%`). |
| **`XSC1`**<br>*(4-Channel Oscilloscope)* | • **Kênh A:** nối net `IN`<br>• **Kênh B:** nối net `COL1`<br>• **Kênh C:** nối net `MID`<br>• **Kênh D:** nối net `SPK`<br>• Chân `G` (nếu có): nối `GND` | • Timebase: **`500 µs/div`** *(hiển thị 5 chu kỳ)*<br>• **Kênh A:** `100 mV/div`, chế độ **AC**<br>• **Kênh B:** `500 mV/div`, chế độ **AC**<br>• **Kênh C:** `2 V/div`, chế độ **DC** *(để nhìn mức nền `~6 V`)*<br>• **Kênh D:** `200 mV/div` (Cấu hình B) hoặc `50 mV/div` (Cấu hình A), chế độ **AC** | • **Cấu hình A** (`Vin = 100 mVp`): `V(COL1) ≈ 82 mVp`, `V(SPK) ≈ 73 mVp`.<br>• **Cấu hình B** (`Vin = 100 mVp`): `V(COL1) ≈ 646 mVp`, `V(SPK) ≈ 571 mVp` (lúc này sóng bắt đầu méo xén 1 nửa chu kỳ — hạ xuống `20 mVp` sóng sẽ sạch hơn).<br>• **Kênh C (DC):** dao động quanh **`5.99 V`**. |
| **`XMM1`**<br>*(Multimeter)* | • Đỏ `+` nối net `MID`<br>• Đen `-` nối `GND` | Chọn chế độ **`V` (DC)** | **`5.98 V – 6.00 V`** ($\approx V_{CC}/2$). |
| **`XMM2`**<br>*(Multimeter)* | • Đỏ `+` nối net `COL1`<br>• Đen `-` nối `GND` | Chọn chế độ **`V` (DC)** | **`7.29 V`** (khớp tính tay `7.39 V`). |
| **`XMM3`**<br>*(Multimeter)* | Mắc **nối tiếp** giữa đường `VCC` và chân Collector của `Q2 (TIP41C)` *(đỏ ở `VCC`, đen vào chân C của `Q2`)* | Chọn chế độ **`A` (DC)** | Đo dòng tĩnh $I_q$: **`16.9 mA`** (khi `VR1 = 0 Ω`), chỉnh lên **`25.0 mA`** (khoảng `VR1 ≈ 6 Ω` trên mô hình ngspice). |
| **`XMM4`**<br>*(Multimeter)* | Mắc **nối tiếp** ngay sau cực `+` của nguồn `V1 (12V)` trước khi vào mạch | Chọn chế độ **`A` (DC)** | Đo tổng dòng tiêu thụ từ Adapter: **`~31.4 mA`** khi không có nhạc (tại $I_q = 25\text{ mA}$). |
| **`XWM1`**<br>*(Wattmeter)* | • Hai chân **I+** và **I-** mắc **nối tiếp** giữa cực `-` tụ `Cout` và đầu trên `RL`<br>• Chân **V+** vào `SPK`, chân **V-** vào `GND` | Mặc định (AC/True Power) | Đo công suất thực ra loa `8 Ω`:<br>• **Cấu hình A (`100 mVp`):** **`~0.34 mW`**<br>• **Cấu hình B (`100 mVp`):** **`~20.4 mW`** *(lưu ý xem mục 9 về giới hạn công suất thực tế)*. |
| **`XDA1`**<br>*(Distortion Analyzer)* | • Cực `+` nối net `SPK`<br>• Cực `-` nối `GND` | • Fundamental Freq: **`1 kHz`**<br>• Chế độ: **THD (%)** | Đo tổng méo hài THD:<br>• **Cấu hình A (`100 mVp`):** **`~0.91%`** *(tại `200 mVp`: `~2.07%`)*<br>• **Cấu hình B (`20 mVp`):** **`~18.95%`**; **(`100 mVp`):** **`~73.8%`** *(méo nặng do xén sóng)*. |
| **`XBP1`**<br>*(Bode Plotter)* | • `IN (+)` nối `IN`, `IN (-)` nối `GND`<br>• `OUT (+)` nối `SPK`, `OUT (-)` nối `GND` | • Chế độ: **Magnitude**, thang **Log**<br>• Horizontal: **`10 Hz` – `100 kHz`** *(hoặc `1 Hz – 1 MHz`)*<br>• Vertical: `-30 dB` đến `+30 dB` | • **Cấu hình A:** Đỉnh **`-2.67 dB`** (`0.736 lần`), dải thông `-3 dB`: **`19.9 Hz – 130.9 kHz`**.<br>• **Cấu hình B:** Đỉnh **`+18.65 dB`** (`8.56 lần`), dải thông `-3 dB`: **`116.2 Hz – 133.0 kHz`**. |
| **`Voltage Probes`**<br>*(Đầu dò nhanh)* | Vào `Place > Probe > Voltage` đặt sẵn lên các net:<br>`BASE1`, `E1`, `COL1`, `BN`, `BP` | Mặc định (hiển thị cả $V_{DC}$ và $V_{pp}$) | `V(BASE1) = 1.49 V`, `V(E1) = 0.86 V`, `V(COL1) = 7.29 V`, `V(BN) = 6.64 V`, `V(BP) = 5.28 V`. |

> [!TIP]
> **Mẹo dùng Oscilloscope `XSC1` cho người mới:** Trong hộp thoại Oscilloscope, khi bạn đặt kênh ở **AC**, máy tự loại bỏ điện áp nền DC (`6 V` hay `7.3 V`) để bạn phóng lớn sóng sin ở giữa màn hình. Ngược lại, khi kiểm tra điểm làm việc tĩnh $V_{mid} = 6\text{ V}$ trên kênh C, hãy bật **DC** để nhìn thấy rõ sóng sin đang "cưỡi" trên đường `6 V`.

---

## 6. Chạy các phép phân tích nâng cao (`Simulate > Analyses and Simulation`)

Ngoài bấm nút **Run** xem đồng hồ/oscilloscope thời gian thực, bạn cần biết dùng mục **`Simulate > Analyses and Simulation`** để xuất các đồ thị sắc nét chèn thẳng vào báo cáo đồ án (giống các trang 12–17 của Nhóm 1 trong folder `BTL`):

1. **DC Operating Point (Kiểm tra toàn bộ điểm tĩnh Q-point):**
   - Chọn `DC Operating Point` $\rightarrow$ Tab **Output**: chuyển các biến `V(base1)`, `V(e1)`, `V(col1)`, `V(bn)`, `V(bp)`, `V(mid)`, `I(Q2[IC])` (hoặc dòng qua nhánh nguồn `Q2`), `I(V1)` sang khung bên phải $\rightarrow$ bấm **Simulate**.
2. **Transient Analysis (Vẽ đồ thị sóng vào/ra theo thời gian):**
   - Chọn `Transient` $\rightarrow$ `Start time = 0`, `End time = 20 ms` (`0.02 s`).
   - Chọn `Maximum time step (TMAX)` = **`1e-5` (`10 µs`)** để đường sin mượt, không bị gấp khúc.
   - Tab **Output**: chọn `V(in)` và `V(spk)` $\rightarrow$ bấm **Simulate**. (Phóng to đoạn `15 ms – 20 ms` sau khi mạch đã ổn định tụ nạp).
3. **AC Sweep (Vẽ đồ thị Bode độ lợi theo tần số & Tìm băng thông):**
   - Chọn `AC Sweep` $\rightarrow$ `Start frequency = 1 Hz`, `Stop frequency = 1 MHz` (hoặc `10 Hz – 100 kHz`), `Sweep type = Decade`, `Number of points per decade = 100`, `Vertical scale = Decibel`.
   - Tab **Output**: chọn `V(spk)` $\rightarrow$ bấm **Simulate**. Đọc mức đỉnh (dB) rồi tìm 2 điểm tụt xuống `3 dB` để lấy $f_L$ và $f_H$.
4. **Fourier Analysis (Đo độ méo hài tổng THD chính xác):**
   - Chọn `Fourier` $\rightarrow$ `Fundamental frequency = 1000 Hz`, `Number of harmonics = 9` (hoặc `10`), `Output variable = V(spk)` $\rightarrow$ bấm **Simulate** để đọc bảng phổ hài và trị số `THD (%)`.
5. **Parameter Sweep (Quét điện trở `VR1` xem $I_q$ tăng thế nào):**
   - Chọn `Parameter Sweep` $\rightarrow$ `Device type = Resistor` (hoặc thay `VR1` tạm bằng 1 điện trở `RVR1` cố định để quét dễ hơn), `Parameter = Resistance`, `Start = 0.01`, `Stop = 100`, `Increment = 10` $\rightarrow$ `Analysis to sweep = DC Operating Point` $\rightarrow$ Output: dòng Collector `Q2`. Bạn sẽ thấy đồ thị dốc đứng cho thấy $I_q$ nhạy với `VR1` tới mức nào!
6. **Temperature Sweep (Tùy chọn — Kiểm tra trôi nhiệt $I_q$):**
   - Chọn `Temperature Sweep` $\rightarrow$ các mốc `25 °C`, `50 °C`, `75 °C` $\rightarrow$ Output: dòng Collector `Q2`.
   - *Lưu ý lý thuyết:* Trong SPICE, khi chạy Temperature Sweep, cả `D1, D2` lẫn `Q2, Q3` cùng nóng lên như nhau nên $I_q$ chỉ nhích nhẹ (`25.04 -> 25.35 -> 25.65 mA` trong `ngspice`). Trên mạch thực tế, nếu không ép sát `D1, D2` lên tản nhiệt của `TIP41C/42C`, cặp sò nóng lên `75 °C` trong khi diode vẫn ở `30 °C` thì $I_q$ sẽ tăng vọt mạnh hơn nhiều!

---

## 7. Bốn thí nghiệm học tập bắt buộc phải tự tay thử trên Multisim

1. **Thí nghiệm 1 — So sánh Cấu hình A và Cấu hình B của tụ `Ce`:**
   - **Cấu hình A:** Nối chân `+` của `Ce (47µF)` vào điểm giữa `E1B` (chỉ nối tắt `Re2 = 680 Ω`, giữ lại `Re1 = 330 Ω`). Đặt `XFG1 = 100 mVp`. Quan sát `XBP1` và `XSC1`: bạn sẽ thấy `V(SPK)` **nhỏ hơn `V(IN)`** ($A_v \approx 0.74 < 1$), nhưng sóng sạch (`THD ≈ 0.91%`) và bass xuống tận `~20 Hz`.
   - **Cấu hình B:** Bấm **Stop**, chuyển chân `+` của `Ce (47µF)` lên nối thẳng vào chân Emitter `E1` của `Q1` (nối tắt cả `Re1 + Re2`). Chạy lại `XBP1` và `XSC1`: độ lợi tín hiệu nhỏ vọt lên **`~8.56 lần` (`+18.65 dB`)**, nhưng cắt trầm $f_L$ bị đẩy lên **`116 Hz`** và sóng ở `100 mVp` bị xén méo nặng (`THD ≈ 74%`).
2. **Thí nghiệm 2 — Tìm giới hạn méo & Công suất cực đại:**
   - Giữ Cấu hình B (hoặc A), tăng dần biên độ `XFG1` qua các mốc `20 mVp -> 50 mVp -> 100 mVp -> 200 mVp -> 500 mVp -> 1 Vp`.
   - Ghi lại từng cặp `Pout` (`XWM1`) và `THD` (`XDA1`) để thấy chính xác tại mức nào nửa chu kỳ bị cắt phẳng trên `XSC1`.
3. **Thí nghiệm 3 — Tập chỉnh dòng tĩnh $I_q$ bằng `VR1`:**
   - Bắt đầu với `VR1 = 0%` (kiểm tra `XMM3` quanh `17 mA`). Bấm phím `A` từ từ từng nấc `0.5%` để đưa `XMM3` về đúng vùng **`20–30 mA`**. Thử đẩy lên `5%` (`~50 Ω`) xem dòng `XMM3` vọt lên hơn `100 mA` ra sao!
4. **Thí nghiệm 4 — Chứng kiến "Méo xuyên tâm" (Crossover Distortion):**
   - Bấm **Stop**. Đưa `VR1 = 0%`, tạm nối tắt 2 diode `D1, D2` bằng một đoạn dây song song qua hai đầu chuỗi diode.
   - Chạy lại ở `Vin = 100 mVp` (Cấu hình B): `XMM3` tụt về **`0.00 mA`** (Class-B thuần túy), trên `XSC1` ngay đoạn giao qua trục `0 V` bị khuyết bậc thang rất rõ và `XDA1` báo **`THD ≈ 146.6%`**!

---

## 8. Bảng tổng hợp ghi kết quả cho Báo cáo ("Tính tay vs. ngspice vs. Multisim")

Bạn hãy điền kết quả đo được trên Multisim vào cột cuối cùng để làm bảng đối chiếu chuẩn trong báo cáo đồ án:

| Thông số kỹ thuật | Tính tay (Lý thuyết) | `ngspice` (Đã kiểm chứng) | Multisim 14.3 *(Bạn tự đo & điền)* |
| :--- | :---: | :---: | :--- |
| **`V(BASE1)` (DC)** | `1.51 V` | `1.495 V` | `_______ V` |
| **`V(E1)` (DC)** | `0.83 V` | `0.855 V` | `_______ V` |
| **`V(COL1)` (DC)** | `7.39 V` | `7.289 V` | `_______ V` |
| **`I_CQ1` (DC)** | `0.823 mA` | `0.841 mA` | `_______ mA` |
| **`V(MID)` (DC)** | `6.00 V` | `5.985 V` | `_______ V` |
| **Dòng tĩnh `Iq` tại `VR1 = 0 Ω`** | `~15–20 mA` | `16.93 mA` | `_______ mA` |
| **Vị trí `VR1` đạt `Iq ≈ 25 mA`** | `~28 Ω` *(tính gần đúng)* | `6.0 Ω` *(0.6% của 1kΩ)* | `_______ % (≈ _____ Ω)` |
| **Tổng dòng nguồn tĩnh `Itot`** | `31.2 mA` | `31.38 mA` | `_______ mA` |
| **Độ lợi `Av` Cấu hình A (`1 kHz`, `50 mVp`)** | `< 1` *(do kéo tải `Zin2 ≈ 280 Ω`)* | `0.735 lần` (`-2.67 dB`) | `_______ lần (_____ dB)` |
| **Băng thông `-3 dB` Cấu hình A** | `f_L ≈ 20 Hz` | `19.9 Hz – 130.9 kHz` | `_______ Hz – _______ kHz` |
| **Độ lợi `Av` Cấu hình B (tín hiệu nhỏ `AC`)** | `~9 lần` | `8.56 lần` (`+18.65 dB`) | `_______ lần (_____ dB)` |
| **Băng thông `-3 dB` Cấu hình B** | — | `116.2 Hz – 133.0 kHz` | `_______ Hz – _______ kHz` |
| **Thử nghiệm bỏ Diode (`Iq` & `THD` @ `100 mVp`)** | `Iq = 0 mA`, méo nặng | `Iq = 0 mA`, `THD = 146.6%` | `Iq = _____ mA`, `THD = _____%` |

---

## 9. Kết quả đáng chú ý & Cảnh báo thiết kế (Cần đọc kỹ trước khi vẽ PCB KiCad!)

Quá trình chạy mô phỏng định lượng bằng `ngspice` trên đúng sơ đồ [Chat1.pdf](file:///home/fuchs/Documents/Amplifier_Project/Chat1.pdf) (trang 20) đã bóc tách ra **2 vấn đề kỹ thuật rất quan trọng** mà nếu chỉ nhìn sơ đồ khối trên giấy rất dễ bỏ qua:

### Cảnh báo 1: Hiệu ứng kéo tải tầng 2 & Giới hạn dòng tầng 1 khiến mạch không thể đạt 1.44 W sạch!
- **Số liệu thực đo từ `ngspice`:**
  - **Cấu hình A (`Ce` nối tắt `Re2`):** Độ lợi toàn mạch chỉ đạt **`0.736 lần` (`-2.67 dB`)** — tức là tín hiệu ra loa còn **nhỏ hơn tín hiệu vào**! Ở `Vin = 200 mVp`, `THD = 2.07%` nhưng công suất ra loa mới chỉ là **`1.32 mW`**.
  - **Cấu hình B (`Ce` nối tắt cả `Re1 + Re2`):** Độ lợi tín hiệu nhỏ đạt **`8.56 lần` (`+18.65 dB`)**, nhưng:
    1. Tần số cắt dưới bị đẩy lên **`116.2 Hz`** (bị hụt tiếng Bass trầm).
    2. Ngay tại `Vin = 20 mVp`, `THD` đã là **`18.95%`** (`Pout = 1.7 mW`). Ở `Vin = 100 mVp`, `Pout = 20.4 mW` nhưng **`THD = 73.76%`**. Ở `Vin = 500 mVp`, công suất chạm ngưỡng **`102 mW` (`0.1 W`)** và méo nặng **`149.7%`**.
- **Giải thích bản chất vật lý tại sao bị như vậy:**
  1. **Tầng 2 kéo tải quá nặng:** Trở kháng vào xoay chiều của tầng công suất là $Z_{in2} = R_{b1} \parallel R_{b2} \parallel [h_{FE}(R_{e3} + R_L)] \approx 1\text{ k}\Omega \parallel 1\text{ k}\Omega \parallel 630\,\Omega \approx \mathbf{280\,\Omega}$. Ở Cấu hình A, `Q1` nhìn thấy tải $r_c = R_C \parallel Z_{in2} \approx 267\,\Omega$, chia cho `Re1 + re' = 361 Ω` nên hệ số khuếch đại chỉ còn $267 / 361 \approx 0.74$.
  2. **Giới hạn dòng tĩnh của `Q1` (`0.84 mA`):** Khi mắc nối tiếp tụ `C_c` vào `COL1`, dòng tín hiệu xoay chiều cực đại mà `Q1` có thể bơm/hút qua `C_c` vào tải `280 Ω` bị chặn cứng bởi dòng tĩnh $I_{CQ1} = 0.84\text{ mA}$ (cộng với việc $R_C = 5.6\text{ k}\Omega$ rất lớn không thể kéo dòng dương mạnh). Do đó, biên độ áp đỉnh sạch tối đa tại `COL1` bị khóa quanh mức $0.84\text{ mA} \times 280\,\Omega \approx \mathbf{0.23\text{ V}_{pk}}$! Vượt quá mức này, một nửa chu kỳ bị tắt hẳn (clipping bất đối xứng), làm `THD` vọt lên 40–150% dù công suất mới đạt `~0.02–0.1 W` thay vì `1.44 W`.

### Cảnh báo 2: Biến trở `VR1 (1 kΩ)` cực kỳ nhạy — Nguy cơ tăng vọt dòng tĩnh
- **Số liệu thực đo từ `ngspice`:**
  - `VR1 = 0 Ω` $\implies I_q = 16.93\text{ mA}$
  - `VR1 = 6 Ω` $\implies I_q = 25.07\text{ mA}$
  - `VR1 = 20 Ω` $\implies I_q = 49.38\text{ mA}$
  - `VR1 = 50 Ω` $\implies I_q = 105.61\text{ mA}$
  - `VR1 = 100 Ω` $\implies I_q = 176.11\text{ mA}$
- **Ý nghĩa thực hành:** Toàn bộ vùng dòng tĩnh an toàn (`17 – 31 mA`) nằm gọn trong **`1%` hành trình đầu tiên (`0 – 10 Ω`)** của biến trở `1 kΩ` (tức chưa tới `1/4` vòng xoay trên loại 25 vòng `3296W`)!
- **Quy tắc sống còn khi mô phỏng & lắp mạch thật:** Trước khi cấp nguồn `12 V` lần đầu, **bắt buộc vặn `VR1` về sát `0 Ω` (`0%`)**, kẹp sẵn ampe kế `XMM3`, rồi mới nhích từng chút một cực kỳ chậm.

### Các phương án cải tiến để thảo luận (Nếu bạn muốn mạch đánh ra đủ `1.2 – 1.4 W` sạch trước khi vẽ PCB KiCad)
Nếu bạn giữ mạch gốc ở trên thì mạch vẫn **chạy được, không cháy linh kiện và đủ để phân tích/học tập**, nhưng âm lượng thực tế chỉ nhỏ như loa điện thoại/tai nghe mở to (~0.05–0.1 W). Nếu muốn nâng cấp thành một mạch đánh loa `1 W+` tròn tiếng thực thụ (vẫn dùng **đúng số linh kiện bạn đã mua** hoặc chỉ điều chỉnh nhẹ giá trị trở):
1. **Phương án 1 (Hay nhất — Ghép trực tiếp chuẩn sách giáo trình + Hồi tiếp DC):** Bỏ tụ `C_c`, bỏ `R_b2` (hoặc dùng `Q1` mắc trực tiếp kéo dòng qua chuỗi diode `D1, VR1, D2` lên `R_b1`), lấy hồi tiếp âm từ `MID` về chân `E1` hoặc `BASE1` để tự động khóa $V_{mid} = 6\text{ V}$. Khi đó không bị tổn hao ghép tầng qua `R_b1 // R_b2` và đánh lên sát `1.2–1.4 W` sạch sẽ!
2. **Phương án 2 (Thêm tụ Bootstrap hoặc tầng đệm Emitter Follower):** Dùng thêm 1 con `2N2222` (bạn đã có sẵn dự phòng!) mắc làm tầng đệm CC (hoặc Darlington) giữa `Q1` và tầng công suất để nâng $Z_{in2}$ từ `280 Ω` lên vài chục `kΩ` — tương tự cách Nhóm 1 đã giải quyết vấn đề tải ở tầng đầu, nhưng ghép vào tầng đẩy-kéo Class-AB của bạn để không bị nóng như Nhóm 1 và Nhóm 14.
3. **Phương án 3 (Thu nhỏ dải biến trở `VR1`):** Đổi `VR1` sang loại `100 Ω` / `200 Ω` (hoặc mắc song song một điện trở `100 Ω` với `VR1 1kΩ`, hay dùng mạch `VBE Multiplier` bằng 1 con `2N2222` + 2 trở) để vặn chỉnh $I_q$ êm hơn hẳn, không lo lỡ tay quá `50 Ω`.

---

## 10. Xử lý các lỗi thường gặp khi chạy Multisim

| Triệu chứng lỗi trên Multisim | Nguyên nhân phổ biến | Cách khắc phục nhanh |
| :--- | :--- | :--- |
| Báo lỗi **"The circuit does not contain a Ground node"** | Quên nối biểu tượng `GROUND` vào dây mass chung của mạch. | Vào `Sources > POWER_SOURCES > GROUND` đặt vào đường 0V bên dưới. |
| Báo lỗi **"Timestep too small"** hoặc **"Convergence error"** | Có một chân linh kiện bị hở (chưa nối kín vào chấm node), tụ điện nối nhầm cực, hoặc biến trở `VR1` bị kéo về đúng `0.000 Ω` làm 2 đầu chập nhau gây ma trận kỳ dị. | Kiểm tra lại tất cả mối nối (phải có chấm vuông/tròn đỏ tại ngã ba), kiểm tra cực `+` tụ hóa, thử đặt `VR1` ở `0.5%` (`5 Ω`) thay vì `0%`, hoặc dùng `Simulate > Interactive Simulation Settings` $\rightarrow$ chọn `Maximum time step` = `1e-5` và bật `Set to zero` cho điều kiện đầu nếu cần. |
| Mô phỏng chạy rất chậm (`Simulating...` ì ạch) | `Maximum time step` quá nhỏ (ví dụ `1e-9`) hoặc `XSC1` đang để Timebase quá lớn. | Vào `Simulate > Interactive Simulation Settings` đặt `Maximum time step (TMAX)` = **`1e-5`** (`10 µs`). |
| Không nghe/không thấy sóng trên `XSC1` | Quên nối chân `GND` cho `XFG1`, hoặc đang để thang `V/div` của `XSC1` quá lớn (ví dụ `5 V/div` trong khi sóng ra chỉ `0.1 V`). | Kiểm tra dây `COM` của `XFG1` nối `GND`, giảm `V/div` của kênh D xuống `100 mV/div` hoặc `200 mV/div` và bật chế độ **AC**. |
