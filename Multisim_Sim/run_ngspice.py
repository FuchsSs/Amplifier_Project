#!/usr/bin/env python3
"""Drive libngspice.so.0 via ctypes (stdlib only) to verify amp_classAB.cir."""

import ctypes
import math
import os
import re

LIB_PATH = "/usr/lib/x86_64-linux-gnu/libngspice.so.0"
SIM_DIR = os.path.dirname(os.path.abspath(__file__))
CIR_PATH = os.path.join(SIM_DIR, "amp_classAB.cir")
OUT_PATH = os.path.join(SIM_DIR, "results_ngspice.txt")

captured_lines = []


@ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
def cb_printf(msg, ident, userdata):
    if msg:
        text = msg.decode("utf-8", errors="replace")
        # Strip ngspice stream prefixes like "stdout " or "stderr "
        for prefix in ("stdout ", "stderr "):
            if text.startswith(prefix):
                text = text[len(prefix):]
                break
        captured_lines.append(text)
    return 0


@ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
def cb_stat(msg, ident, userdata):
    return 0


@ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
def cb_exit(status, immediate, quitexit, ident, userdata):
    return 0


class NgSpice:
    def __init__(self):
        self.lib = ctypes.CDLL(LIB_PATH)
        self.lib.ngSpice_Init(cb_printf, cb_stat, cb_exit, None, None, None, None)

    def cmd(self, s):
        captured_lines.clear()
        rc = self.lib.ngSpice_Command(s.encode("utf-8"))
        return rc, "\n".join(captured_lines)

    def cmds(self, lines):
        all_out = []
        for s in lines:
            s = s.strip()
            if not s:
                continue
            rc, out = self.cmd(s)
            all_out.append(out)
        return "\n".join(all_out)

    def load_circuit(self, lines):
        captured_lines.clear()
        c_arr = (ctypes.c_char_p * (len(lines) + 1))()
        for i, line in enumerate(lines):
            c_arr[i] = line.encode("utf-8")
        c_arr[len(lines)] = None
        rc = self.lib.ngSpice_Circ(c_arr)
        return rc, "\n".join(captured_lines)


def make_netlist(rvr1=50, vamp=0.1, config="A", temp=27, short_diodes=False):
    if rvr1 == 0:
        rvr1 = 0.001
    with open(CIR_PATH, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    out = []
    for line in lines:
        if line.startswith(".param RVR1="):
            out.append(f".param RVR1={rvr1}")
        elif line.startswith(".param VAMP="):
            out.append(f".param VAMP={vamp}")
        elif line.startswith("Ce "):
            if config == "A":
                out.append("Ce E1B 0 47u")
            else:
                out.append("Ce E1 0 47u")
        elif short_diodes and line.startswith("D1 "):
            out.append("RD1_SHORT BN NX 0.001")
        elif short_diodes and line.startswith("D2 "):
            out.append("RD2_SHORT NY BP 0.001")
        elif line.strip() == ".end":
            if temp != 27:
                out.append(f".option temp={temp}")
            out.append(".end")
        else:
            out.append(line)
    return out


def parse_op(text):
    vals = {}
    for line in text.splitlines():
        m = re.match(r"^\s*([a-zA-Z0-9_#().]+)\s*=\s*([+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)", line)
        if m:
            vals[m.group(1).lower()] = float(m.group(2))
    return vals


def parse_meas(text):
    vals = {}
    for line in text.splitlines():
        m = re.match(r"^\s*([a-zA-Z0-9_]+)\s*=\s*([+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)", line)
        if m:
            vals[m.group(1).lower()] = float(m.group(2))
    return vals


def parse_thd(text):
    for line in text.splitlines():
        m = re.search(r"THD\s*[:=]\s*([0-9.eE+-]+)\s*%", line, re.IGNORECASE)
        if m:
            return float(m.group(1))
    return None


def main():
    ng = NgSpice()
    report = []

    def log(s=""):
        report.append(s)

    log("=" * 72)
    log("KET QUA MO PHONG NGSPICE - MACH KHUẾCH ĐẠI CLASS-AB OTL 12V / 8 OHM")
    log("=" * 72)

    # 1. DC OP sweep over RVR1 (Config A)
    log("\n[1] DIEM LAM VIEC TINH (DC OPERATING POINT) THEO BIEN TRO VR1 (Cau hinh A)")
    log("-" * 72)
    header = (
        f"{'VR1(Ohm)':>8} | {'V(BASE1)':>8} | {'V(E1)':>7} | {'V(COL1)':>8} | "
        f"{'V(BN)':>7} | {'V(NX)':>7} | {'V(NY)':>7} | {'V(BP)':>7} | "
        f"{'V(MID)':>7} | {'Iq(mA)':>8} | {'Itot(mA)':>8}"
    )
    log(header)
    log("-" * len(header))

    best_rvr1 = None
    best_diff = 1e9
    for rvr1 in [0, 2, 5, 8, 10, 15, 20, 30, 50, 100]:
        r_sim = 0.001 if rvr1 == 0 else rvr1
        ng.load_circuit(make_netlist(rvr1=r_sim, vamp=0.1, config="A"))
        ng.cmd("op")
        _, txt = ng.cmd(
            "print v(base1) v(e1) v(col1) v(bn) v(nx) v(ny) v(bp) v(mid) i(viq) i(vitot)"
        )
        v = parse_op(txt)
        iq_ma = v.get("i(viq)", 0.0) * 1000.0
        itot_ma = v.get("i(vitot)", 0.0) * 1000.0
        log(
            f"{rvr1:8g} | {v.get('v(base1)',0):8.4f} | {v.get('v(e1)',0):7.4f} | "
            f"{v.get('v(col1)',0):8.4f} | {v.get('v(bn)',0):7.4f} | "
            f"{v.get('v(nx)',0):7.4f} | {v.get('v(ny)',0):7.4f} | "
            f"{v.get('v(bp)',0):7.4f} | {v.get('v(mid)',0):7.4f} | "
            f"{iq_ma:8.2f} | {itot_ma:8.2f}"
        )
        if abs(iq_ma - 25.0) < best_diff:
            best_diff = abs(iq_ma - 25.0)
            best_rvr1 = rvr1
        ng.cmd("destroy all")

    log(f"\n-> VR1 gan muc Iq = 25 mA nhat trong cac moc thu: VR1 = {best_rvr1} Ohm")

    # Fine tune VR1 over 0..30 Ohm in 0.5 Ohm steps to hit ~25 mA
    fine_rvr1 = best_rvr1
    fine_diff = 1e9
    for step in range(0, 61):
        rvr1 = step * 0.5
        r_sim = 0.001 if rvr1 == 0 else rvr1
        ng.load_circuit(make_netlist(rvr1=r_sim, vamp=0.1, config="A"))
        ng.cmd("op")
        _, txt = ng.cmd("print i(viq)")
        iq_ma = parse_op(txt).get("i(viq)", 0.0) * 1000.0
        if abs(iq_ma - 25.0) < fine_diff:
            fine_diff = abs(iq_ma - 25.0)
            fine_rvr1 = rvr1
        ng.cmd("destroy all")

    log(f"-> Moc VR1 tinh chinh de dat Iq ~ 25 mA: VR1 = {fine_rvr1:g} Ohm")

    # Also print full node voltages at fine_rvr1 and at 0 and 50 Ohm
    for r_check in sorted(set([0.001, fine_rvr1, 50])):
        ng.load_circuit(make_netlist(rvr1=r_check, vamp=0.1, config="A"))
        ng.cmd("op")
        _, txt = ng.cmd(
            "print v(vcc) v(base1) v(e1) v(e1b) v(col1) v(bn) v(nx) v(ny) v(bp) v(en) v(mid) v(ep) v(spk) i(viq) i(vitot) @q1[ic] @q1[ib] @q2[ic] @q3[ic]"
        )
        lbl = "0" if r_check == 0.001 else f"{r_check:g}"
        log(f"\nChi tiet OP tai VR1 = {lbl} Ohm:")
        log(txt.strip())
        ng.cmd("destroy all")

    # 2. Temperature drift of Iq at fine_rvr1
    log(f"\n[2] KHAO SAT TROI NHIET DONG TINH Iq TAI VR1 = {fine_rvr1} Ohm")
    log("-" * 50)
    for T in [25, 50, 75]:
        ng.load_circuit(make_netlist(rvr1=fine_rvr1, vamp=0.1, config="A", temp=T))
        ng.cmd("op")
        _, txt = ng.cmd("print v(mid) i(viq) i(vitot)")
        v = parse_op(txt)
        log(f"T = {T:2d} C | V(MID) = {v.get('v(mid)',0):.4f} V | Iq = {v.get('i(viq)',0)*1000:.2f} mA | Itot = {v.get('i(vitot)',0)*1000:.2f} mA")
        ng.cmd("destroy all")

    # 3. Transient + THD + AC Sweep for Config A and Config B at fine_rvr1
    for cfg in ["A", "B"]:
        desc = "Ce noi tat Re2 (E1B -> GND)" if cfg == "A" else "Ce noi tat Re1+Re2 (E1 -> GND)"
        log(f"\n[3-{cfg}] KHAO SAT TRANSIENT & AC SWEEP - CAU HINH {cfg} ({desc}), VR1 = {fine_rvr1} Ohm")
        log("-" * 92)
        t_hdr = f"{'Vin_pk(V)':>9} | {'Vcol1_ac_pk(V)':>14} | {'Vmid_ac_pk(V)':>13} | {'Vspk_pk(V)':>10} | {'Gain(Av)':>8} | {'Pout(mW)':>9} | {'THD(%)':>8}"
        log(t_hdr)
        log("-" * len(t_hdr))

        for vamp in [0.02, 0.05, 0.10, 0.20, 0.50, 1.00]:
            ng.load_circuit(make_netlist(rvr1=fine_rvr1, vamp=vamp, config=cfg))
            ng.cmd("tran 10u 20m 0 10u")
            mtxt = ng.cmds([
                "meas tran vin_max max v(in) from=15m to=20m",
                "meas tran vin_min min v(in) from=15m to=20m",
                "meas tran vcol_max max v(col1) from=15m to=20m",
                "meas tran vcol_min min v(col1) from=15m to=20m",
                "meas tran vmid_max max v(mid) from=15m to=20m",
                "meas tran vmid_min min v(mid) from=15m to=20m",
                "meas tran vspk_max max v(spk) from=15m to=20m",
                "meas tran vspk_min min v(spk) from=15m to=20m",
            ])
            mv = parse_meas(mtxt)
            vin_pk = 0.5 * (mv.get("vin_max", 0) - mv.get("vin_min", 0))
            vcol_pk = 0.5 * (mv.get("vcol_max", 0) - mv.get("vcol_min", 0))
            vmid_pk = 0.5 * (mv.get("vmid_max", 0) - mv.get("vmid_min", 0))
            vspk_pk = 0.5 * (mv.get("vspk_max", 0) - mv.get("vspk_min", 0))
            av = vspk_pk / vin_pk if vin_pk > 0 else 0.0
            pout_mw = (vspk_pk ** 2) / (2.0 * 8.0) * 1000.0
            _, ftxt = ng.cmd("fourier 1k v(spk)")
            thd = parse_thd(ftxt)
            thd_str = f"{thd:8.3f}" if thd is not None else "     N/A"
            log(f"{vin_pk:9.4f} | {vcol_pk:14.4f} | {vmid_pk:13.4f} | {vspk_pk:10.4f} | {av:8.3f} | {pout_mw:9.3f} | {thd_str}")
            ng.cmd("destroy all")

        # AC Sweep 1 Hz to 10 MHz to see full -3 dB bandwidth
        ng.load_circuit(make_netlist(rvr1=fine_rvr1, vamp=0.05, config=cfg))
        ng.cmd("ac dec 100 1 10meg")
        atxt1 = ng.cmds([
            "meas ac gain_1k find vdb(spk) at=1k",
            "meas ac gain_max max vdb(spk) from=1 to=10meg",
        ])
        av_meas1 = parse_meas(atxt1)
        g1k = av_meas1.get("gain_1k", float("nan"))
        gmax = av_meas1.get("gain_max", float("nan"))
        fl = float("nan")
        fh = float("nan")
        if not math.isnan(g1k):
            target = g1k - 3.0
            atxt2 = ng.cmds([
                f"meas ac f_low when vdb(spk)={target:.6f} rise=1",
                f"meas ac f_high when vdb(spk)={target:.6f} fall=1",
            ])
            av_meas2 = parse_meas(atxt2)
            fl = av_meas2.get("f_low", float("nan"))
            fh = av_meas2.get("f_high", float("nan"))
        av_lin = 10 ** (g1k / 20.0) if not math.isnan(g1k) else float("nan")
        log(f"\nAC Sweep Cau hinh {cfg}: Gain@1kHz = {g1k:.2f} dB ({av_lin:.3f} lan) | Max = {gmax:.2f} dB | f_low(-3dB) = {fl:.2f} Hz | f_high(-3dB) = {fh:.1f} Hz")
        ng.cmd("destroy all")

    # 4. Crossover distortion demo: short D1, D2 and set VR1 = 0
    log("\n[4] THI NGHIEM MEO XUYEN TAM (Ngan mach D1, D2 va VR1 = 0 Ohm, Cau hinh B, Vin=0.1V)")
    ng.load_circuit(make_netlist(rvr1=0.001, vamp=0.1, config="B", short_diodes=True))
    ng.cmd("op")
    _, optxt = ng.cmd("print v(mid) i(viq)")
    vop = parse_op(optxt)
    ng.cmd("tran 10u 20m 0 10u")
    mtxt = ng.cmds([
        "meas tran vspk_max max v(spk) from=15m to=20m",
        "meas tran vspk_min min v(spk) from=15m to=20m",
    ])
    mv = parse_meas(mtxt)
    vspk_pk = 0.5 * (mv.get("vspk_max", 0) - mv.get("vspk_min", 0))
    _, ftxt = ng.cmd("fourier 1k v(spk)")
    thd = parse_thd(ftxt)
    log(f"OP khi bo diode: V(MID) = {vop.get('v(mid)',0):.4f} V | Iq = {vop.get('i(viq)',0)*1000:.4f} mA")
    thd_str = f"{thd:.2f}%" if thd is not None else "N/A"
    log(f"Vspk_pk = {vspk_pk:.4f} V | THD = {thd_str} (meo xuyen tam nang!)")
    ng.cmd("destroy all")

    out_text = "\n".join(report) + "\n"
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(out_text)
    print(out_text)


if __name__ == "__main__":
    main()
