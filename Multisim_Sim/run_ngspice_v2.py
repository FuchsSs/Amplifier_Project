#!/usr/bin/env python3
"""Verify Option 2 optimized Class-AB OTL schematic via libngspice.so.0."""

import ctypes
import math
import os
import tempfile

LIB_PATH = "/usr/lib/x86_64-linux-gnu/libngspice.so.0"
SIM_DIR = os.path.dirname(os.path.abspath(__file__))
CIR_PATH = os.path.join(SIM_DIR, "amp_classAB_v2_opt.cir")
OUT_PATH = os.path.join(SIM_DIR, "results_ngspice_v2.txt")

lines = []


@ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
def cb_printf(msg, ident, ud):
    if msg:
        t = msg.decode("utf-8", errors="replace")
        for p in ("stdout ", "stderr "):
            if t.startswith(p):
                t = t[len(p):]
                break
        lines.append(t)
    return 0


@ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
def cb_bg(f, a, b, i, u):
    return 0


lib = ctypes.CDLL(LIB_PATH)
lib.ngSpice_Init(cb_printf, None, None, None, None, cb_bg, None)

with open(CIR_PATH, "r", encoding="utf-8") as f:
    BASE_CIR = f.read()


def run_cmds(cir_text, cmds):
    lines.clear()
    with tempfile.NamedTemporaryFile("w", suffix=".cir", delete=False) as tf:
        tf.write(cir_text)
        p = tf.name
    try:
        lib.ngSpice_Command(f"source {p}".encode())
        for c in cmds:
            lib.ngSpice_Command(c.encode())
        lib.ngSpice_Command(b"destroy all")
    finally:
        os.unlink(p)
    return list(lines)


def parse_vals(out):
    res = {}
    for ln in out:
        if "=" in ln and not ln.strip().startswith("THD"):
            k, _, v = ln.partition("=")
            k = k.strip()
            try:
                res[k] = float(v.strip().split()[0])
            except ValueError:
                pass
    return res


def parse_fourier(out):
    fund, thd = 0.0, float("nan")
    for ln in out:
        if "THD:" in ln:
            try:
                thd = float(ln.split("THD:")[-1].split("%")[0].strip())
            except ValueError:
                pass
        parts = ln.split()
        if len(parts) >= 3 and parts[0] == "1":
            try:
                if abs(float(parts[1]) - 1000.0) < 10.0:
                    fund = float(parts[2])
            except ValueError:
                pass
    return fund, thd


report = []
report.append("========================================================================")
report.append("KET QUA MO PHONG PHUONG AN 2 (TOI UU CHO LOA 8 OHM - CO J_CE 2 CHE DO)")
report.append("========================================================================")

# 1. DC Sweep VR1 (bao gom moc 1000 Ohm de kiem chung tro bao ve R_vr_lim = 10 Ohm)
report.append("\n[1] DIEM LAM VIEC TINH (DC) THEO VR1 (Co R_vr_lim = 10 Ohm // VR1, tai 27 C)")
report.append("VR1(Ohm) | R_eff(Ohm) | V(COL1) | V(MID)  | @q1[ic](mA) | Iq(mA)  | Itot(mA)")
report.append("-" * 78)
for vr in (0, 2, 5, 10, 50, 100, 1000):
    cir = BASE_CIR.replace(".param RVR1=2", f".param RVR1={vr}")
    out = run_cmds(cir, ["op", "print v(col1) v(mid) @q1[ic] i(viq) i(vitot)"])
    d = parse_vals(out)
    r_eff = 0.0 if vr == 0 else (vr * 10.0) / (vr + 10.0)
    report.append(
        f"{vr:8d} | {r_eff:10.2f} | {d.get('v(col1)',0):7.3f} | {d.get('v(mid)',0):7.3f} | "
        f"{d.get('@q1[ic]',0)*1e3:11.2f} | {d.get('i(viq)',0)*1e3:7.2f} | {d.get('i(vitot)',0)*1e3:8.2f}"
    )

# 2. Thermal drift at VR1 = 2 Ohm
report.append("\n[2] ON DINH NHIET DO (VR1 = 2 Ohm, tu 25 C -> 75 C)")
for temp in (25, 50, 75):
    out = run_cmds(BASE_CIR, [f"set temp={temp}", "op", "print v(mid) i(viq)"])
    d = parse_vals(out)
    report.append(f"  Temp = {temp} C | V(MID) = {d.get('v(mid)',0):.4f} V | Iq = {d.get('i(viq)',0)*1e3:.2f} mA")

# 3. Transient + AC sweep for Mode A and Mode B
for label, ce_node in (("Mode A (J_CE 1-2: Do kiem Hi-Fi)", "E1B"), ("Mode B (J_CE 2-3: Ra loa to)", "E1A")):
    report.append(f"\n[3] {label}")
    report.append("Vin_pk(V) | Vspk_pk(V) | Gain(Av) | Pout(mW) | THD(%)")
    report.append("-" * 58)
    for v in (0.05, 0.1, 0.2, 0.4, 0.6, 0.8):
        cir = BASE_CIR.replace("Ce E1B 0 470u", f"Ce {ce_node} 0 470u").replace(".param VAMP=0.2", f".param VAMP={v}")
        out = run_cmds(cir, ["tran 20u 40m 30m 20u", "fourier 1k v(spk)"])
        fund, thd = parse_fourier(out)
        pout = (fund ** 2) / (2 * 8) * 1000.0
        report.append(f"{v:9.2f} | {fund:10.3f} | {fund/v:8.2f} | {pout:8.1f} | {thd:6.2f}%")

    # AC Bandwidth
    cir_ac = BASE_CIR.replace("Ce E1B 0 470u", f"Ce {ce_node} 0 470u")
    out_ac = run_cmds(cir_ac, ["ac dec 40 5 200k", "print frequency mag(v(spk))"])
    freqs, mags = [], []
    for ln in out_ac:
        parts = ln.split()
        if len(parts) >= 3 and parts[0].isdigit():
            try:
                fval = float(parts[1])
                # print frequency mag(v(spk)) outputs index, freq, mag (or freq, real, imag)
                mval = float(parts[2])
                freqs.append(fval)
                mags.append(mval)
            except ValueError:
                pass
    if mags:
        # find gain at ~1kHz
        idx_1k = min(range(len(freqs)), key=lambda i: abs(freqs[i] - 1000.0))
        g1k = mags[idx_1k]
        thresh = g1k / math.sqrt(2)
        in_band = [freqs[i] for i in range(len(freqs)) if mags[i] >= thresh]
        f_lo = in_band[0] if in_band else 0.0
        f_hi = in_band[-1] if in_band else 0.0
        report.append(f"  AC Sweep @1kHz: Gain = {g1k:.2f}x ({20*math.log10(max(g1k,1e-9)):.2f} dB) | f_low(-3dB) = {f_lo:.1f} Hz | f_high(-3dB) = {f_hi:.0f} Hz")

text = "\n".join(report) + "\n"
with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(text)
print(text)
