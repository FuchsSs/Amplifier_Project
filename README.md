# Ampli Công suất Âm thanh Class-AB OTL `1W / 8Ω` (Rev 3.1 — Đề tài 1)

> **Bài tập lớn môn Điện tử tương tự 1** · Chỉ tiêu Đề tài 1: $P_{\text{out}} \ge 1.0\,\text{W}$ trên tải $R_L = 8\,\Omega$ ($V_{\text{out,rms}} \ge 2.83\,\text{V}$), ngõ vào $V_{\text{in}} = 5\,\text{mV}_{\text{rms}}$ (`1 kHz`), nguồn nuôi **`19 V DC`** (adapter laptop `DC5525` tâm dương) và nguồn PSU phòng lab **`15–19 V DC`** (`JP_PWR` qua diode Schottky bảo vệ ngược cực `1N5819`).

---

## 1. Cấu trúc thư mục dự án

```text
Amplifier_Project/
├── Multisim_Sim/                  # Mô phỏng SPICE (ngspice), script kiểm chứng góc & biểu đồ
│   ├── amp_classAB_v3_topic1.cir  # Netlist chuẩn Rev 3 / 3.1 (PA1 2 tầng CE + Q2_buf + NFB AC)
│   ├── run_ngspice_v3.py          # Chạy kiểm tra 9 tiêu chí tại 19V và 15V
│   ├── verify_v3_corners.py       # Kiểm chứng 23 góc (BF1, RPSU, 27-65°C, VR1 hở, công suất R)
│   └── BIEU_DO_KIEM_CHUNG_V3_TOPIC1.png
├── PCB_KiCad/                     # Thiết kế KiCad 10 hoàn chỉnh (110.0 x 75.0 mm, 2 lớp THT)
│   ├── amp_classab_otl.kicad_sch  # Sơ đồ nguyên lý (ERC = 0 vi phạm)
│   ├── amp_classab_otl.kicad_pcb  # Layout PCB Rev 3.1 (DRC = 0 vi phạm, 0 pad hở)
│   ├── fab/                       # File đặt mạch: gerbers/, *_gerbers.zip, *_1to1_print.pdf, BOM_MUA_LINH_KIEN_VN.csv
│   ├── analysis/                  # Báo cáo ERC/DRC, SVG, netlist đối chiếu
│   ├── libs/amp_custom.pretty/    # 6 footprint tự dựng & kiểm định
│   └── HUONG_DAN_HAN_VA_DO_KIEM.md
├── docs/                          # Tính toán lý thuyết, đối chiếu 3 cột & nhật ký kỹ thuật
│   ├── TINH_TOAN_TAY_V3.md
│   ├── TINH_TOAN_VA_SO_SANH_DE_TAI_1.md
│   ├── logs/2026-12-08-rev3.1-audit-and-fixes.md
│   └── plans/
└── PROGRESS.md                    # Nhật ký tiến độ toàn dự án
```

---

## 2. Thông số kiểm chứng Rev 3.1 (`ngspice` & `KiCad 10`)

| Điều kiện (`Vin = 5 mV_rms @ 1 kHz`, `RL = 8 Ω`) | `Pout` (`W`) | `Vout_rms` (`V`) | `THD` (`%`) | `Av` (`V/V`) | Dải thông `-3 dB` | `Zin` (`kΩ`) | `Zout` (`Ω`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Nguồn danh định `19.0 V`** | **`1.170 W`** | `3.060 V` | `0.465%` | `616.15` | `22.3 Hz – 70.7 kHz` | `19.08` | `0.107` |
| **Nguồn Lab `15.0 V` (trực tiếp)** | **`1.049 W`** | `2.897 V` | `1.497%` | `592.84` | `22.3 Hz – 63.0 kHz` | `18.52` | `0.165` |
| **Nguồn Lab `15.0 V` sau `D_prot = 1N5819` (`14.65 V`)** | **`1.014 W`** | `2.848 V` | `1.872%` | — | — | — | — |

- **Kiểm tra góc (`23/23 PASS`):** Biến thiên `BF1 ∈ [120, 300]`, nội trở nguồn `RPSU = 0.5 Ω` (không tự kích tới `10 MHz`), trôi nhiệt `27→65°C` (`Iq` tăng `1.03×`), hở `VR1` (`Iq <= 49.3 mA`), tải nặng nhất trên `Re_buf 300 Ω 1W` đạt `34.7% <= 50%`.
- **Kiểm tra PCB KiCad 10:** `ERC = 0`, `DRC = 0` (`0` pad hở), `0` sai lệch netlist (`68/68` linh kiện), khoảng trống sau lưng tản nhiệt `Q3_out` / `Q4_out` đạt **`15.24 mm`**, `D1/D2` đặt cách sò **`4.00 mm`**.

---

## 3. Lệnh chạy kiểm chứng nhanh

```bash
# 1. Kiểm chứng SPICE (19V và 15V) + Ma trận 23 góc
python3 Multisim_Sim/run_ngspice_v3.py --vcc 19
python3 Multisim_Sim/run_ngspice_v3.py --vcc 15
python3 Multisim_Sim/verify_v3_corners.py

# 2. Kiểm tra ERC / DRC / Footprint KiCad 10
kicad-cli sch erc --severity-all --exit-code-violations -o PCB_KiCad/analysis/erc.rpt PCB_KiCad/amp_classab_otl.kicad_sch
kicad-cli pcb drc --severity-all --exit-code-violations -o PCB_KiCad/analysis/drc.rpt PCB_KiCad/amp_classab_otl.kicad_pcb
python3 PCB_KiCad/scripts/verify_footprints.py
```
