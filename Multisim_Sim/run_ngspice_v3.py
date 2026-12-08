#!/usr/bin/env python3
"""Automated ngspice verification for Rev 3 Topic 1 (1W / 8 Ohm, 19V/15V) Class-AB OTL."""

import argparse
import ctypes
import math
import os
import re
import sys
import tempfile

LIB_PATH = "/usr/lib/x86_64-linux-gnu/libngspice.so.0"
SIM_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CIR = os.path.join(SIM_DIR, "amp_classAB_v3_topic1.cir")

# Rated power (Watts) for resistors that exceed 0.25W standard rating
R_POWER_RATINGS = {
    "rc2": 0.5,
    "re_buf": 1.0,
    "re3": 1.0,
    "re4": 1.0,
    "r_zob": 0.5,
    "rl": 10.0,
    "r_psu": 10.0,
}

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
            k = k.strip().lower()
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


def parse_ac_table(out):
    freqs, mags = [], []
    for ln in out:
        parts = ln.split()
        if len(parts) >= 3 and parts[0].isdigit():
            try:
                fval = float(parts[1])
                mval = float(parts[2])
                freqs.append(fval)
                mags.append(mval)
            except ValueError:
                pass
    return freqs, mags


def patch_netlist(cir_text, vcc, vin_rms, beta, rpsu, rvr1):
    # Override .param keys if present (v3 format)
    has_v3_params = bool(re.search(r"\bVCC\s*=", cir_text))
    if has_v3_params:
        cir_text = re.sub(r"\bVCC\s*=\s*[^\s]+", f"VCC={vcc}", cir_text)
        cir_text = re.sub(r"\bVIN_RMS\s*=\s*[^\s]+", f"VIN_RMS={vin_rms}", cir_text)
        cir_text = re.sub(r"\bRPSU\s*=\s*[^\s]+", f"RPSU={rpsu}", cir_text)
        cir_text = re.sub(r"\bBF1\s*=\s*[^\s]+", f"BF1={beta}", cir_text)
        if rvr1 is not None:
            cir_text = re.sub(r"\bRVR1\s*=\s*[^\s]+", f"RVR1={rvr1}", cir_text)
    else:
        # Legacy v2 fallback
        vamp = vin_rms * math.sqrt(2.0)
        cir_text = re.sub(r"\bVAMP\s*=\s*[^\s]+", f"VAMP={vamp}", cir_text)
        if rvr1 is not None:
            cir_text = re.sub(r"\bRVR1\s*=\s*[^\s]+", f"RVR1={rvr1}", cir_text)
    return cir_text


def extract_resistors(cir_text):
    resistors = []
    for ln in cir_text.splitlines():
        s = ln.strip()
        if not s or s.startswith("*") or s.startswith("."):
            continue
        parts = s.split()
        if len(parts) >= 4 and parts[0].lower().startswith("r"):
            resistors.append(parts[0].lower())
    return resistors


def main():
    ap = argparse.ArgumentParser(description="Verify Rev 3 Topic 1 Class-AB OTL in ngspice.")
    ap.add_argument("--cir", default=DEFAULT_CIR, help="Path to SPICE netlist (.cir)")
    ap.add_argument("--vcc", type=float, default=19.0, help="Supply voltage VCC (V)")
    ap.add_argument("--vin", type=float, default=5e-3, help="Input RMS voltage at 1 kHz (V)")
    ap.add_argument("--beta", type=float, default=255.9, help="Stage 1 BJT forward beta (BF1)")
    ap.add_argument("--rpsu", type=float, default=0.0, help="PSU series resistance (Ohm)")
    ap.add_argument("--rvr1", type=float, default=None, help="Override VR1 resistance (Ohm)")
    ap.add_argument("--temp", type=float, default=27.0, help="Simulation temperature (C)")
    args = ap.parse_args()

    with open(args.cir, "r", encoding="utf-8") as f:
        raw_cir = f.read()

    cir = patch_netlist(raw_cir, args.vcc, args.vin, args.beta, args.rpsu, args.rvr1)
    is_v3 = "Q1_pre" in cir and "Q2_drv" in cir

    print(f"=== NGSPICE VERIFICATION: {os.path.basename(args.cir)} ===")
    print(f"Params: VCC={args.vcc}V, VIN_RMS={args.vin*1e3:.3f}mV, BF1={args.beta}, RPSU={args.rpsu}Ohm, TEMP={args.temp}C")

    # 1. DC Operating Point + Stage 1/2 active region + Resistor Pdiss
    resistors = extract_resistors(cir)
    r_p_exprs = " ".join(f"@{r}[p]" for r in resistors)
    if is_v3:
        dc_print = f"print v(vcc) v(vcc_pre) v(mid) i(viq) i(vitot) v(col1) v(e1) @q1_pre[ic] v(col2) v(e2) @q2_drv[ic] {r_p_exprs}"
    else:
        dc_print = f"print v(vcc) v(mid) i(viq) i(vitot) v(col1) v(e1) @q1[ic] {r_p_exprs}"

    out_dc = run_cmds(cir, [f"set temp={args.temp}", "op", dc_print])
    d_dc = parse_vals(out_dc)

    vcc_meas = d_dc.get("v(vcc)", args.vcc)
    vmid = d_dc.get("v(mid)", float("nan"))
    iq_ma = d_dc.get("i(viq)", float("nan")) * 1e3
    itot_ma = d_dc.get("i(vitot)", float("nan")) * 1e3

    # Check Stage 1/2 active region
    active_ok = True
    if is_v3:
        vce1 = d_dc.get("v(col1)", 0.0) - d_dc.get("v(e1)", 0.0)
        ic1_ma = d_dc.get("@q1_pre[ic]", 0.0) * 1e3
        vce2 = d_dc.get("v(col2)", 0.0) - d_dc.get("v(e2)", 0.0)
        ic2_ma = d_dc.get("@q2_drv[ic]", 0.0) * 1e3
        if not (vce1 > 1.0 and ic1_ma > 0.2 and vce2 > 1.0 and ic2_ma > 1.0):
            active_ok = False
        print(f"DC: V(VCC)={vcc_meas:.3f}V, V(VCC_PRE)={d_dc.get('v(vcc_pre)',0):.3f}V, V(MID)={vmid:.3f}V, Iq={iq_ma:.2f}mA, Itot={itot_ma:.2f}mA")
        print(f"    Stage1: Vce1={vce1:.2f}V, Ic1={ic1_ma:.2f}mA | Stage2: Vce2={vce2:.2f}V, Ic2={ic2_ma:.2f}mA")
    else:
        vce1 = d_dc.get("v(col1)", 0.0) - d_dc.get("v(e1)", 0.0)
        ic1_ma = d_dc.get("@q1[ic]", 0.0) * 1e3
        print(f"DC: V(VCC)={vcc_meas:.3f}V, V(MID)={vmid:.3f}V, Iq={iq_ma:.2f}mA, Itot={itot_ma:.2f}mA | Q1: Vce={vce1:.2f}V, Ic={ic1_ma:.2f}mA")

    # Check resistor Pdiss <= 50% rated wattage
    max_ratio = 0.0
    worst_r = ""
    pdiss_ok = True
    for r in resistors:
        p_w = abs(d_dc.get(f"@{r}[p]", 0.0))
        rated = R_POWER_RATINGS.get(r, 0.25)
        ratio = p_w / rated
        if ratio > max_ratio:
            max_ratio = ratio
            worst_r = f"{r}({p_w*1e3:.1f}mW/{rated*1e3:.0f}mW)"
        if ratio > 0.50:
            pdiss_ok = False
    print(f"    Max resistor Pdiss ratio: {max_ratio*100:.1f}% at {worst_r}")

    # 2. Transient + Fourier @ 1kHz (settled 180-200ms steady state)
    out_tran = run_cmds(cir, [f"set temp={args.temp}", "tran 20u 200m 180m 20u", "fourier 1k v(spk)"])
    vpk_fund, thd = parse_fourier(out_tran)
    vout_rms = vpk_fund / math.sqrt(2.0)
    pout_w = (vout_rms ** 2) / 8.0
    print(f"TRAN: Vout_pk={vpk_fund:.3f}V, Vout_rms={vout_rms:.3f}V, Pout={pout_w:.3f}W, THD={thd:.3f}%")

    # 3. AC Sweep (5 Hz .. 10 MHz)
    out_ac = run_cmds(cir, [f"set temp={args.temp}", "ac dec 40 5 10Meg", "print frequency mag(v(spk))"])
    freqs, mags = parse_ac_table(out_ac)
    av_1k, fl, fh, peak_db = float("nan"), float("nan"), float("nan"), float("nan")
    if freqs:
        idx_1k = min(range(len(freqs)), key=lambda i: abs(freqs[i] - 1000.0))
        av_1k = mags[idx_1k]
        thresh = av_1k / math.sqrt(2.0)
        # Find fL (walking left from 1kHz) and fH (walking right from 1kHz)
        fl = freqs[0]
        for i in range(idx_1k, -1, -1):
            if mags[i] < thresh:
                fl = freqs[min(i + 1, idx_1k)]
                break
        fh = freqs[-1]
        for i in range(idx_1k, len(freqs)):
            if mags[i] < thresh:
                fh = freqs[max(i - 1, idx_1k)]
                break
        max_mag = max(mags)
        peak_db = 20.0 * math.log10(max_mag / max(av_1k, 1e-12))
    print(f"AC: Av(1kHz)={av_1k:.2f} V/V ({20*math.log10(max(av_1k,1e-12)):.2f} dB), fL={fl:.2f} Hz, fH={fh:.1f} Hz, Peak={peak_db:.3f} dB")

    # 4. ZIN at 1 kHz
    if "VGEN " in cir:
        out_zin = run_cmds(cir, [f"set temp={args.temp}", "ac lin 1 1k 1k", "print mag(v(in_lab)) mag(i(vgen))"])
        d_zin = parse_vals(out_zin)
        vin_m = d_zin.get("mag(v(in_lab))", 0.0)
        iin_m = d_zin.get("mag(i(vgen))", 0.0)
    else:
        out_zin = run_cmds(cir, [f"set temp={args.temp}", "ac lin 1 1k 1k", "print mag(v(in_l)) mag(i(vgen_l))"])
        d_zin = parse_vals(out_zin)
        vin_m = d_zin.get("mag(v(in_l))", 0.0)
        iin_m = d_zin.get("mag(i(vgen_l))", 0.0)
    zin_1k = (vin_m / iin_m) if iin_m > 0 else float("nan")

    # 5. ZOUT at 1 kHz (via open-circuit vs 8 Ohm loaded AC gain)
    cir_oc = re.sub(r"(?im)^RL\s+SPK\s+0\s+8\b", "RL SPK 0 1Meg", cir)
    out_oc = run_cmds(cir_oc, [f"set temp={args.temp}", "ac lin 1 1k 1k", "print mag(v(spk))"])
    d_oc = parse_vals(out_oc)
    voc_1k = d_oc.get("mag(v(spk))", float("nan"))
    zout_1k = 8.0 * (voc_1k / av_1k - 1.0) if (not math.isnan(voc_1k) and av_1k > 0) else float("nan")
    print(f"IMP: Zin(1kHz)={zin_1k/1e3:.2f} kOhm, Zout(1kHz)={zout_1k:.4f} Ohm")

    # Evaluate checks
    checks = [
        ("DC_VMID", f"{vmid:.3f}V", abs(vmid - args.vcc / 2.0) <= 0.5),
        ("DC_IQ", f"{iq_ma:.2f}mA", (15.0 <= iq_ma <= 30.0) and active_ok and pdiss_ok),
        ("TRAN_VOUT", f"{vout_rms:.3f}V({pout_w:.3f}W)", vout_rms >= 2.83),
        ("TRAN_THD", f"{thd:.3f}%", (not math.isnan(thd)) and (thd < 3.0)),
        ("AC_AV", f"{av_1k:.2f}", 566.0 <= av_1k <= 680.0),
        ("AC_BW", f"{fl:.1f}Hz..{fh:.0f}Hz", (fl <= 30.0) and (fh >= 20000.0)),
        ("AC_PEAK", f"{peak_db:.3f}dB", peak_db < 1.0),
        ("ZIN", f"{zin_1k/1e3:.2f}kOhm", zin_1k >= 8000.0),
        ("ZOUT", f"{zout_1k:.4f}Ohm", (not math.isnan(zout_1k)) and (0.0 <= zout_1k <= 1.0)),
    ]

    print("")
    all_pass = True
    for name, val, ok in checks:
        status = "PASS" if ok else "FAIL"
        if not ok:
            all_pass = False
        print(f"CHECK {name} {val} {status}")

    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
