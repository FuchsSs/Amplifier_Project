#!/usr/bin/env python3
"""Independent corner-verification suite for Rev 3 Topic 1 Class-AB amplifier.

Uses a standalone ctypes wrapper around /usr/lib/x86_64-linux-gnu/libngspice.so.0
and verifies all corners required by Task 2 without sharing code with run_ngspice_v3.py.
"""

import argparse
import ctypes
import math
import os
import re
import sys
import tempfile

LIBNGSPICE_PATH = "/usr/lib/x86_64-linux-gnu/libngspice.so.0"
SIM_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CIR = os.path.join(SIM_DIR, "amp_classAB_v3_topic1.cir")


class NgComplex(ctypes.Structure):
    _fields_ = [("cx_real", ctypes.c_double), ("cx_imag", ctypes.c_double)]


class VectorInfo(ctypes.Structure):
    _fields_ = [
        ("v_name", ctypes.c_char_p),
        ("v_type", ctypes.c_int),
        ("v_flags", ctypes.c_short),
        ("v_realdata", ctypes.POINTER(ctypes.c_double)),
        ("v_compdata", ctypes.POINTER(NgComplex)),
        ("v_length", ctypes.c_int),
    ]


class NgSpiceRunner:
    """Minimal independent ctypes driver for libngspice.so.0."""

    def __init__(self, lib_path=LIBNGSPICE_PATH):
        self.logs = []
        self.lib = ctypes.CDLL(lib_path)
        self.lib.ngSpice_Command.argtypes = [ctypes.c_char_p]
        self.lib.ngSpice_Command.restype = ctypes.c_int
        self.lib.ngGet_Vec_Info.argtypes = [ctypes.c_char_p]
        self.lib.ngGet_Vec_Info.restype = ctypes.POINTER(VectorInfo)

        @ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
        def _cb_print(msg, ident, ud):
            if msg:
                txt = msg.decode("utf-8", errors="replace")
                for prefix in ("stdout ", "stderr "):
                    if txt.startswith(prefix):
                        txt = txt[len(prefix):]
                        break
                self.logs.append(txt)
            return 0

        @ctypes.CFUNCTYPE(
            ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p
        )
        def _cb_bg(finished, ident, running, ret, ud):
            return 0

        self._cb_print = _cb_print
        self._cb_bg = _cb_bg
        self.lib.ngSpice_Init(self._cb_print, None, None, None, None, self._cb_bg, None)

    def cmd(self, command_str):
        rc = self.lib.ngSpice_Command(command_str.encode("utf-8"))
        return rc

    def get_real_vec(self, vec_name):
        ptr = self.lib.ngGet_Vec_Info(vec_name.encode("utf-8"))
        if not ptr:
            return []
        vi = ptr.contents
        n = vi.v_length
        if n <= 0 or not vi.v_realdata:
            return []
        return [vi.v_realdata[i] for i in range(n)]

    def get_complex_vec(self, vec_name):
        ptr = self.lib.ngGet_Vec_Info(vec_name.encode("utf-8"))
        if not ptr:
            return []
        vi = ptr.contents
        n = vi.v_length
        if n <= 0:
            return []
        if vi.v_compdata:
            return [complex(vi.v_compdata[i].cx_real, vi.v_compdata[i].cx_imag) for i in range(n)]
        if vi.v_realdata:
            return [complex(vi.v_realdata[i], 0.0) for i in range(n)]
        return []

    def run_netlist(self, cir_text, commands, save_specs=None, vec_names=None):
        self.logs.clear()
        with tempfile.NamedTemporaryFile("w", suffix=".cir", delete=False, encoding="utf-8") as tf:
            tf.write(cir_text)
            cir_file = tf.name
        try:
            self.cmd(f"source {cir_file}")
            if save_specs:
                self.cmd("save " + " ".join(save_specs))
            for c in commands:
                self.cmd(c)
            out_vecs = {}
            if vec_names:
                for vn in vec_names:
                    # Try complex if ac plot, else real
                    ptr = self.lib.ngGet_Vec_Info(vn.encode("utf-8"))
                    if ptr:
                        vi = ptr.contents
                        n = vi.v_length
                        if n > 0 and vi.v_compdata:
                            out_vecs[vn] = [
                                complex(vi.v_compdata[i].cx_real, vi.v_compdata[i].cx_imag)
                                for i in range(n)
                            ]
                        elif n > 0 and vi.v_realdata:
                            out_vecs[vn] = [vi.v_realdata[i] for i in range(n)]
                        else:
                            out_vecs[vn] = []
                    else:
                        out_vecs[vn] = []
            self.cmd("destroy all")
            return list(self.logs), out_vecs
        finally:
            if os.path.exists(cir_file):
                os.unlink(cir_file)


SPICE_SUFFIXES = {
    "t": 1e12,
    "g": 1e9,
    "meg": 1e6,
    "k": 1e3,
    "m": 1e-3,
    "u": 1e-6,
    "n": 1e-9,
    "p": 1e-12,
    "f": 1e-15,
}


def parse_spice_val(token):
    """Parse a SPICE numeric literal such as 10k, 4.7u, 0.47, 1meg."""
    s = token.strip().lower()
    m = re.match(r"^([+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?)(meg|[tgkmunpf])?(?:ohm|ohms|v|a|w|hz)?$", s)
    if not m:
        return None
    val = float(m.group(1))
    suf = m.group(2)
    if suf:
        val *= SPICE_SUFFIXES[suf]
    return val


def parse_netlist_elements(cir_text):
    """Extract resistors (with optional wattage annotations) and BJTs from netlist."""
    resistors = []
    bjts = []
    param_map = {}
    header_ratings = {}

    for raw_line in cir_text.splitlines():
        line = raw_line.strip()
        if line.startswith("*"):
            # Parse header wattage annotations like "Re_buf = 0.5W, Re3/Re4 = 1.0W"
            for m in re.finditer(r"\b(R[A-Za-z0-9_]*(?:/R[A-Za-z0-9_]*)*)\s*=\s*(\d+(?:\.\d+)?)\s*W\b", line, re.IGNORECASE):
                w_val = float(m.group(2))
                for rname in m.group(1).split("/"):
                    header_ratings[rname.strip().upper()] = w_val
            continue
        if not line:
            continue
        if line.lower().startswith(".param"):
            for m in re.finditer(r"\b([A-Za-z_]\w*)\s*=\s*([^\s]+)", line):
                pv = parse_spice_val(m.group(2))
                if pv is not None:
                    param_map[m.group(1).upper()] = pv
            continue
        if line.startswith("."):
            continue

        code, _, comment = line.partition("$")
        if ";" in code and not comment:
            code, _, comment = code.partition(";")
        tokens = code.split()
        if not tokens:
            continue

        name = tokens[0]
        head = name[0].upper()
        if head == "R" and len(tokens) >= 4:
            n1, n2, val_tok = tokens[1], tokens[2], tokens[3]
            if val_tok.startswith("{") and val_tok.endswith("}"):
                pname = val_tok[1:-1].strip().upper()
                r_val = param_map.get(pname)
            else:
                r_val = parse_spice_val(val_tok)

            # Check inline/trailing wattage hint e.g. 0.5W, 1W, 2W, 1/2W, 1/4W, 5W
            rated_w = header_ratings.get(name.upper(), 0.25)
            search_txt = raw_line
            wm_frac = re.search(r"\b(\d+)\s*/\s*(\d+)\s*W\b", search_txt, re.IGNORECASE)
            wm_dec = re.search(r"\b(\d+(?:\.\d+)?)\s*W\b", search_txt, re.IGNORECASE)
            if wm_frac:
                rated_w = float(wm_frac.group(1)) / float(wm_frac.group(2))
            elif wm_dec:
                rated_w = float(wm_dec.group(1))
            elif name.upper() in ("RL", "R_L", "RLOAD"):
                rated_w = 5.0  # Dummy speaker load
            resistors.append({
                "name": name,
                "n1": n1.lower(),
                "n2": n2.lower(),
                "val_tok": val_tok,
                "ohms": r_val,
                "rated_w": rated_w,
            })
        elif head == "Q" and len(tokens) >= 5:
            bjts.append({
                "name": name.lower(),
                "c": tokens[1].lower(),
                "b": tokens[2].lower(),
                "e": tokens[3].lower(),
                "model": tokens[4],
            })
    return resistors, bjts, param_map


def configure_cir(base_cir, params=None, temp=None):
    """Return a modified netlist string with overridden .param values and .temp."""
    lines = base_cir.splitlines()
    params = params or {}
    out_lines = []
    inserted_temp = False

    for line in lines:
        stripped = line.strip()
        if stripped.lower().startswith(".param"):
            new_line = line
            for k, v in params.items():
                new_line = re.sub(
                    rf"(\b{re.escape(k)}\s*=\s*)([^\s]+)",
                    rf"\g<1>{v}",
                    new_line,
                    flags=re.IGNORECASE,
                )
            out_lines.append(new_line)
        elif stripped.lower().startswith(".temp"):
            if temp is not None:
                out_lines.append(f".temp {temp}")
                inserted_temp = True
            else:
                out_lines.append(line)
        elif stripped.lower() == ".end":
            if temp is not None and not inserted_temp:
                out_lines.append(f".temp {temp}")
                inserted_temp = True
            out_lines.append(line)
        else:
            out_lines.append(line)
    return "\n".join(out_lines) + "\n"


def parse_fourier_output(logs, target_freq=1000.0):
    fund_amp = float("nan")
    thd_pct = float("nan")
    for ln in logs:
        if "THD:" in ln:
            m = re.search(r"THD:\s*([0-9.eE+-]+)\s*%", ln)
            if m:
                thd_pct = float(m.group(1))
        parts = ln.split()
        if len(parts) >= 3 and parts[0] == "1":
            try:
                freq = float(parts[1])
                if abs(freq - target_freq) <= max(5.0, 0.05 * target_freq):
                    fund_amp = float(parts[2])
            except ValueError:
                pass
    return fund_amp, thd_pct


def analyze_op(runner, base_cir, params, temp):
    cir = configure_cir(base_cir, params=params, temp=temp)
    resistors, bjts, parsed_params = parse_netlist_elements(cir)
    bjt_saves = []
    for q in bjts:
        qn = q["name"]
        bjt_saves.extend([f"@{qn}[ic]", f"@{qn}[ib]", f"@{qn}[ie]", f"@{qn}[vce]", f"@{qn}[vbe]"])

    logs, vecs = runner.run_netlist(
        cir,
        commands=["op"],
        save_specs=["all"] + bjt_saves,
        vec_names=[
            "v(vcc)", "v(vcc_pre)", "v(in_lab)", "v(base1)", "v(e1)", "v(col1)",
            "v(base2)", "v(col2)", "v(nx)", "v(mid)", "v(spk)"
        ] + bjt_saves + sorted({f"v({r['n1']})" for r in resistors if r["n1"] != "0"} | {f"v({r['n2']})" for r in resistors if r["n2"] != "0"}),
    )

    def vnode(n):
        if n == "0":
            return 0.0
        arr = vecs.get(f"v({n})", [])
        return arr[0] if arr else float("nan")

    # Compute resistor DC dissipation
    res_power = []
    for r in resistors:
        if r["ohms"] is None or r["ohms"] <= 0:
            continue
        v1 = vnode(r["n1"])
        v2 = vnode(r["n2"])
        if math.isnan(v1) or math.isnan(v2):
            continue
        p = ((v1 - v2) ** 2) / r["ohms"]
        ratio = p / r["rated_w"] if r["rated_w"] > 0 else float("inf")
        res_power.append({
            "name": r["name"],
            "ohms": r["ohms"],
            "p_dc": p,
            "rated_w": r["rated_w"],
            "ratio_dc": ratio,
            "is_load": r["name"].upper() in ("RL", "R_L", "RLOAD"),
        })

    q_info = {}
    for q in bjts:
        qn = q["name"]
        q_info[qn] = {
            "model": q["model"],
            "ic": (vecs.get(f"@{qn}[ic]") or [float("nan")])[0],
            "ib": (vecs.get(f"@{qn}[ib]") or [float("nan")])[0],
            "ie": (vecs.get(f"@{qn}[ie]") or [float("nan")])[0],
            "vce": (vecs.get(f"@{qn}[vce]") or [float("nan")])[0],
            "vbe": (vecs.get(f"@{qn}[vbe]") or [float("nan")])[0],
        }

    # Find output TIP41C / TIP42C Iq
    iq_npn = float("nan")
    iq_pnp = float("nan")
    for qn, info in q_info.items():
        if "TIP41" in info["model"].upper():
            iq_npn = info["ic"]
        elif "TIP42" in info["model"].upper():
            iq_pnp = abs(info["ic"])

    iq = iq_npn if not math.isnan(iq_npn) else iq_pnp
    return {
        "nodes": {n: vnode(n) for n in ("vcc", "vcc_pre", "in_lab", "base1", "e1", "col1", "base2", "col2", "nx", "mid", "spk")},
        "bjts": q_info,
        "iq_npn": iq_npn,
        "iq_pnp": iq_pnp,
        "iq": iq,
        "res_power": res_power,
        "params": parsed_params,
    }


def analyze_tran_power(runner, base_cir, params, temp, r_load_val=8.0):
    cir = configure_cir(base_cir, params=params, temp=temp)
    resistors, _, _ = parse_netlist_elements(cir)
    node_vecs = sorted(
        {f"v({r['n1']})" for r in resistors if r["n1"] != "0"}
        | {f"v({r['n2']})" for r in resistors if r["n2"] != "0"}
    )
    # 200 ms total, record 180..200 ms (20 full 1 kHz cycles after coupling/bias caps settle) at 10 us step
    logs, vecs = runner.run_netlist(
        cir,
        commands=["tran 10u 200m 180m 10u", "fourier 1k v(spk)"],
        save_specs=["all"],
        vec_names=["time", "v(spk)", "v(in_lab)", "v(mid)", "v(vcc_pre)"] + node_vecs,
    )
    fund_pk, thd_pct = parse_fourier_output(logs, 1000.0)
    vspk = vecs.get("v(spk)", [])
    if vspk:
        mean_spk = sum(vspk) / len(vspk)
        vout_rms = math.sqrt(sum((x - mean_spk) ** 2 for x in vspk) / len(vspk))
    else:
        vout_rms = float("nan")
    pout_w = (vout_rms ** 2) / r_load_val if not math.isnan(vout_rms) else float("nan")
    pout_fund_w = ((fund_pk / math.sqrt(2.0)) ** 2) / r_load_val if not math.isnan(fund_pk) else float("nan")

    for r in resistors:
        if r["name"].upper() in ("RL", "R_L", "RLOAD") and r["ohms"]:
            r_load_val = r["ohms"]
            pout_w = (vout_rms ** 2) / r_load_val if not math.isnan(vout_rms) else float("nan")
            pout_fund_w = ((fund_pk / math.sqrt(2.0)) ** 2) / r_load_val if not math.isnan(fund_pk) else float("nan")
            break

    # Transient RMS resistor dissipation over steady-state 20 cycles
    res_tran = []
    n_pts = len(vspk)
    if n_pts > 0:
        for r in resistors:
            if r["ohms"] is None or r["ohms"] <= 0:
                continue
            v1_arr = [0.0] * n_pts if r["n1"] == "0" else vecs.get(f"v({r['n1']})", [])
            v2_arr = [0.0] * n_pts if r["n2"] == "0" else vecs.get(f"v({r['n2']})", [])
            if len(v1_arr) != n_pts or len(v2_arr) != n_pts:
                continue
            p_avg = sum(((v1_arr[i] - v2_arr[i]) ** 2) for i in range(n_pts)) / (n_pts * r["ohms"])
            res_tran.append({
                "name": r["name"],
                "ohms": r["ohms"],
                "p_rms": p_avg,
                "rated_w": r["rated_w"],
                "ratio_rms": p_avg / r["rated_w"] if r["rated_w"] > 0 else float("inf"),
                "is_load": r["name"].upper() in ("RL", "R_L", "RLOAD"),
            })

    return {
        "fund_pk": fund_pk,
        "thd_pct": thd_pct,
        "vout_rms": vout_rms,
        "pout_w": pout_w,
        "pout_fund_w": pout_fund_w,
        "res_tran": res_tran,
    }


def _boxcar_1ms_bins(t, y, t_start, t_end):
    """Average all native SPICE points inside each 1 ms bucket to notch 1 kHz & harmonics."""
    if not t or len(t) != len(y):
        return []
    n_bins = int(round((t_end - t_start) / 1e-3))
    sums = [0.0] * n_bins
    counts = [0] * n_bins
    for ti, yi in zip(t, y):
        if t_start <= ti < t_end:
            b = int((ti - t_start) / 1e-3)
            if 0 <= b < n_bins:
                sums[b] += yi
                counts[b] += 1
    bins = []
    last_val = None
    for b in range(n_bins):
        if counts[b] > 0:
            last_val = sums[b] / counts[b]
            bins.append(last_val)
        elif last_val is not None:
            bins.append(last_val)
    return bins


def _sub20hz_amplitude(t, y, t_start=0.8, t_end=1.5):
    """Compute 20ms-averaged drift pp and max DFT tone in [1 Hz, 20 Hz] on settled window."""
    gy = _boxcar_1ms_bins(t, y, t_start, t_end)
    if len(gy) < 100:
        return float("nan"), float("nan")
    mean_y = sum(gy) / len(gy)
    centered = [v - mean_y for v in gy]

    # Moving average over 20 ms (50 Hz zero)
    win = 20
    if len(centered) > win:
        lpf = [
            sum(centered[i:i + win]) / win
            for i in range(0, len(centered) - win + 1)
        ]
        drift_pp = max(lpf) - min(lpf)
    else:
        drift_pp = max(centered) - min(centered)

    # Direct DFT on 1 ms-averaged waveform for 1 Hz .. 20 Hz
    n = len(centered)
    fs = 1000.0
    max_tone_pk = 0.0
    for freq in range(1, 21):
        re_s = 0.0
        im_s = 0.0
        w = 2.0 * math.pi * freq / fs
        for k, val in enumerate(centered):
            ang = w * k
            re_s += val * math.cos(ang)
            im_s -= val * math.sin(ang)
        amp = (2.0 / n) * math.hypot(re_s, im_s)
        if amp > max_tone_pk:
            max_tone_pk = amp
    return drift_pp, max_tone_pk


def analyze_motorboating(runner, base_cir, params, temp):
    """Test both active-signal (1.5s @ 1kHz) and startup (3.0s @ Vin=0 uic) for sub-20Hz oscillation."""
    # 1. Active signal 1.5s (settled window 0.8s..1.5s)
    cir_sig = configure_cir(base_cir, params=params, temp=temp)
    _, vecs_sig = runner.run_netlist(
        cir_sig,
        commands=["tran 20u 1.5 0.8 20u"],
        save_specs=["v(mid)", "v(vcc_pre)", "v(spk)"],
        vec_names=["time", "v(mid)", "v(vcc_pre)", "v(spk)"],
    )
    t_sig = vecs_sig.get("time", [])
    sig_metrics = {}
    for node in ("v(mid)", "v(vcc_pre)", "v(spk)"):
        d_pp, tone_pk = _sub20hz_amplitude(t_sig, vecs_sig.get(node, []), 0.8, 1.5)
        sig_metrics[node] = {"drift_pp": d_pp, "sub20_tone_pk": tone_pk}

    # 2. Startup uic with VIN_RMS=0 for 3.0s (R_dec*C_dec1 = 0.47s -> >5 tau by 2.4s)
    p_zero = dict(params)
    p_zero["VIN_RMS"] = 0
    cir_zero = configure_cir(base_cir, params=p_zero, temp=temp)
    _, vecs_zero = runner.run_netlist(
        cir_zero,
        commands=["tran 500u 3.0 2.4 500u uic"],
        save_specs=["v(mid)", "v(vcc_pre)", "v(spk)"],
        vec_names=["time", "v(mid)", "v(vcc_pre)", "v(spk)"],
    )
    t_z = vecs_zero.get("time", [])
    zero_metrics = {}
    for node in ("v(mid)", "v(vcc_pre)", "v(spk)"):
        arr = vecs_zero.get(node, [])
        if t_z and len(arr) == len(t_z):
            tail = [arr[i] for i in range(len(t_z)) if t_z[i] >= 2.5]
            pp_tail = (max(tail) - min(tail)) if tail else float("nan")
        else:
            pp_tail = float("nan")
        zero_metrics[node] = {"tail_pp_settled": pp_tail}

    return {"signal_settled": sig_metrics, "startup_uic_settled": zero_metrics}


def analyze_ac(runner, base_cir, params, temp):
    cir = configure_cir(base_cir, params=params, temp=temp)
    _, vecs = runner.run_netlist(
        cir,
        commands=["ac dec 50 1 10meg"],
        save_specs=["all"],
        vec_names=["frequency", "v(spk)", "v(in_lab)", "v(col1)", "v(base1)", "v(col2)", "v(base2)", "v(nx)"],
    )
    freqs = [abs(f.real) for f in vecs.get("frequency", [])]
    vspk = vecs.get("v(spk)", [])
    vin_lab = vecs.get("v(in_lab)", [])
    vcol1 = vecs.get("v(col1)", [])
    vbase1 = vecs.get("v(base1)", [])
    vcol2 = vecs.get("v(col2)", [])
    vbase2 = vecs.get("v(base2)", [])
    vnx = vecs.get("v(nx)", [])

    if not freqs or len(vspk) != len(freqs) or len(vin_lab) != len(freqs):
        return {}

    gains = [abs(vspk[i]) / max(abs(vin_lab[i]), 1e-15) for i in range(len(freqs))]
    idx_1k = min(range(len(freqs)), key=lambda i: abs(freqs[i] - 1000.0))
    av_1k = gains[idx_1k]

    # Reference midband peak in 200 Hz .. 5 kHz for fL/fH, and peaking relative to 1kHz
    thresh = av_1k / math.sqrt(2.0)
    f_low = freqs[0]
    for i in range(idx_1k, -1, -1):
        if gains[i] < thresh:
            if i + 1 < len(freqs):
                # linear-log interpolation
                g0, g1 = gains[i], gains[i + 1]
                f0, f1 = freqs[i], freqs[i + 1]
                frac = (thresh - g0) / max(g1 - g0, 1e-15)
                f_low = f0 * ((f1 / f0) ** frac)
            else:
                f_low = freqs[i]
            break

    f_high = freqs[-1]
    for i in range(idx_1k, len(freqs)):
        if gains[i] < thresh:
            if i > 0:
                g0, g1 = gains[i - 1], gains[i]
                f0, f1 = freqs[i - 1], freqs[i]
                frac = (g0 - thresh) / max(g0 - g1, 1e-15)
                f_high = f0 * ((f1 / f0) ** frac)
            else:
                f_high = freqs[i]
            break

    max_gain_10m = max(gains)
    peak_idx = gains.index(max_gain_10m)
    peaking_db = 20.0 * math.log10(max(max_gain_10m / max(av_1k, 1e-15), 1e-15))

    av1_1k = (abs(vcol1[idx_1k]) / max(abs(vbase1[idx_1k]), 1e-15)) if vcol1 and vbase1 else float("nan")
    av2_1k = (abs(vcol2[idx_1k]) / max(abs(vbase2[idx_1k]), 1e-15)) if vcol2 and vbase2 else float("nan")
    av2_nx_1k = (abs(vnx[idx_1k]) / max(abs(vbase2[idx_1k]), 1e-15)) if vnx and vbase2 else float("nan")

    return {
        "av_1k": av_1k,
        "av_1k_db": 20.0 * math.log10(max(av_1k, 1e-15)),
        "f_low": f_low,
        "f_high": f_high,
        "peaking_db": peaking_db,
        "peak_freq": freqs[peak_idx],
        "av1_1k": av1_1k,
        "av2_1k": av2_1k,
        "av2_nx_1k": av2_nx_1k,
    }


def analyze_zin_zout(runner, base_cir, params, temp):
    """Measure Zin and Zout at 1 kHz independently by injecting AC test sources."""
    cir_base = configure_cir(base_cir, params=params, temp=temp)

    # 1. Zin: find any V-source connected to IN_LAB (or driving IN_LAB through R)
    # Replace AC source(s) in netlist with AC 0, and attach VZIN_TEST IN_LAB 0 DC 0 AC 1
    # Wait: if VGEN directly drives IN_LAB, shorting VGEN would short VZIN_TEST!
    # So comment out any independent V-source whose positive or negative node is IN_LAB,
    # or check how IN_LAB is driven.
    lines_zin = []
    removed_in_src = False
    for ln in cir_base.splitlines():
        st = ln.strip()
        if st and not st.startswith("*") and not st.startswith("."):
            toks = st.split()
            if toks[0].upper().startswith("V") and len(toks) >= 3:
                n1, n2 = toks[1].lower(), toks[2].lower()
                if "in_lab" in (n1, n2):
                    lines_zin.append("* [ZIN_TEST disabled] " + ln)
                    removed_in_src = True
                    continue
            # Also handle if a series resistor from VGEN drives IN_LAB: set VGEN AC 0 -> wait,
            # if VGEN is grounded AC 0 and connected via R_gen to IN_LAB, keeping R_gen in parallel
            # would distort Zin! So comment out any V-source with AC in it if IN_LAB wasn't direct.
        if st.lower() == ".end":
            lines_zin.append("VZIN_TEST IN_LAB 0 DC 0 AC 1")
            lines_zin.append(ln)
        else:
            lines_zin.append(ln)

    if not removed_in_src:
        # Remove any V-source that feeds IN_LAB via a single resistor? Better: if VGEN feeds
        # IN_LAB via R_s, Zin at IN_LAB looking into the amp shouldn't see R_s to GND.
        # Check if any resistor connects a V-source node to IN_LAB; if so, float the V-source.
        v_nodes = set()
        for ln in cir_base.splitlines():
            st = ln.strip()
            if st and not st.startswith("*") and st[0].upper() == "V":
                toks = st.split()
                m_ac = re.search(r"\bAC\s+([^\s]+)", st, flags=re.IGNORECASE)
                if len(toks) >= 3 and m_ac and m_ac.group(1) not in ("0", "0.0"):
                    v_nodes.add(toks[1].lower())
        if v_nodes:
            new_lines = []
            for ln in lines_zin:
                st = ln.strip()
                if st and not st.startswith("*") and st[0].upper() == "V" and any(st.split()[1].lower() == vn for vn in v_nodes):
                    new_lines.append("* [ZIN_TEST disabled AC src] " + ln)
                else:
                    new_lines.append(ln)
            lines_zin = new_lines

    cir_zin = "\n".join(lines_zin) + "\n"
    _, vecs_zin = runner.run_netlist(
        cir_zin,
        commands=["ac lin 1 1k 1k"],
        save_specs=["v(in_lab)", "i(vzin_test)"],
        vec_names=["v(in_lab)", "i(vzin_test)"],
    )
    zin_val = float("nan")
    if vecs_zin.get("v(in_lab)") and vecs_zin.get("i(vzin_test)"):
        vin = vecs_zin["v(in_lab)"][0]
        iin = -vecs_zin["i(vzin_test)"][0]
        if abs(iin) > 1e-18:
            zin_val = abs(vin / iin)

    # 2. Zout: set input AC to 0 (remove AC from V-sources), disconnect RL, inject ITEST 0 SPK AC 1
    lines_zout = []
    for ln in cir_base.splitlines():
        st = ln.strip()
        if st and not st.startswith("*") and not st.startswith("."):
            toks = st.split()
            if toks[0].upper() in ("RL", "R_L", "RLOAD"):
                lines_zout.append("* [ZOUT_TEST disconnected] " + ln)
                continue
            if toks[0].upper().startswith("V") and "AC" in st.upper():
                ln = re.sub(r"\bAC\s+[^\s]+(?:\s+[^\s]+)?", "AC 0", ln, flags=re.IGNORECASE)
        if st.lower() == ".end":
            lines_zout.append("IZOUT_TEST 0 SPK AC 1")
            lines_zout.append(ln)
        else:
            lines_zout.append(ln)

    cir_zout = "\n".join(lines_zout) + "\n"
    _, vecs_zout = runner.run_netlist(
        cir_zout,
        commands=["ac lin 1 1k 1k"],
        save_specs=["v(spk)"],
        vec_names=["v(spk)"],
    )
    zout_val = float("nan")
    if vecs_zout.get("v(spk)"):
        zout_val = abs(vecs_zout["v(spk)"][0])

    return zin_val, zout_val


def main():
    parser = argparse.ArgumentParser(description="Independent Rev 3 corner verifier")
    parser.add_argument("--cir", default=DEFAULT_CIR, help="Path to SPICE netlist")
    parser.add_argument("--out", default=None, help="Optional output report path")
    args = parser.parse_args()

    if not os.path.exists(args.cir):
        print(f"ERROR: Netlist not found: {args.cir}", file=sys.stderr)
        sys.exit(2)

    with open(args.cir, "r", encoding="utf-8") as f:
        base_cir = f.read()

    # Check mandatory interface items
    required_params = ["VCC", "VIN_RMS", "RPSU", "BF1", "RVR1"]
    required_nodes = ["VCC", "VCC_PRE", "IN_LAB", "BASE1", "E1", "COL1", "BASE2", "COL2", "NX", "MID", "SPK"]
    missing_params = [p for p in required_params if not re.search(rf"\b{p}\s*=", base_cir, re.IGNORECASE)]
    if missing_params:
        print(f"INTERFACE FAIL: Missing .param(s): {missing_params}", file=sys.stderr)
        sys.exit(2)

    runner = NgSpiceRunner()
    report = []
    all_pass = True

    def record(tag, ok, detail):
        nonlocal all_pass
        if not ok:
            all_pass = False
        status = "PASS" if ok else "FAIL"
        line = f"{status:4s} | {tag:38s} | {detail}"
        report.append(line)
        print(line)

    report.append(f"=== Independent Corner Verification: {os.path.basename(args.cir)} ===")

    # Check mandatory nodes appear in OP
    op_nom = analyze_op(runner, base_cir, {"VCC": 19, "VIN_RMS": "5m", "RPSU": 0, "BF1": 255.9, "RVR1": 2}, temp=27)
    missing_nodes = [n for n in required_nodes if math.isnan(op_nom["nodes"].get(n.lower(), float("nan")))]
    record("INTERFACE_NODES", len(missing_nodes) == 0, f"missing={missing_nodes}")

    # Corner 1: VCC in {15, 19} x BF1 in {120, 255.9, 300}
    max_res_ratio = 0.0
    worst_res_desc = ""

    def check_resistors(res_list, key_ratio, label):
        nonlocal max_res_ratio, worst_res_desc
        bad = []
        for r in res_list:
            if r["is_load"]:
                continue
            if r[key_ratio] > max_res_ratio:
                max_res_ratio = r[key_ratio]
                p_val = r.get("p_dc", r.get("p_rms", 0.0))
                worst_res_desc = f"{r['name']}@{label}: {p_val*1e3:.1f}mW / {r['rated_w']*1e3:.0f}mW ({r[key_ratio]*100:.1f}%)"
            if r[key_ratio] > 0.50:
                p_val = r.get("p_dc", r.get("p_rms", 0.0))
                bad.append(f"{r['name']}={p_val*1e3:.1f}mW>{0.5*r['rated_w']*1e3:.0f}mW")
        return bad

    for vcc in (19, 15):
        for bf1 in (120, 255.9, 300):
            p = {"VCC": vcc, "VIN_RMS": "5m", "RPSU": 0, "BF1": bf1, "RVR1": 2}
            op = analyze_op(runner, base_cir, p, temp=27)
            tr = analyze_tran_power(runner, base_cir, p, temp=27)
            vmid = op["nodes"]["mid"]
            iq_ma = op["iq"] * 1e3
            ok_mid = abs(vmid - vcc / 2.0) <= 0.5
            ok_iq = 12.0 <= iq_ma <= 35.0 if bf1 != 255.9 else 15.0 <= iq_ma <= 30.0
            ok_pout = tr["pout_w"] >= 1.0 and tr["thd_pct"] < 3.0
            bad_dc = check_resistors(op["res_power"], "ratio_dc", f"VCC={vcc},BF1={bf1}")
            bad_tr = check_resistors(tr["res_tran"], "ratio_rms", f"VCC={vcc},BF1={bf1}_TRAN")
            ok_res = (len(bad_dc) == 0) and (len(bad_tr) == 0)
            record(
                f"CORNER_VCC{vcc}_BF{bf1}",
                ok_mid and ok_iq and ok_pout and ok_res,
                f"Vmid={vmid:.3f}V Iq={iq_ma:.2f}mA Pout={tr['pout_w']:.3f}W THD={tr['thd_pct']:.2f}% badR={bad_dc+bad_tr}",
            )

    # Corner 2: RPSU in {0, 0.5} motorboating & AC peaking < 1 dB up to 10 MHz
    for vcc in (19, 15):
        for rpsu in (0, 0.5):
            p = {"VCC": vcc, "VIN_RMS": "5m", "RPSU": rpsu, "BF1": 255.9, "RVR1": 2}
            mb = analyze_motorboating(runner, base_cir, p, temp=27)
            ac = analyze_ac(runner, base_cir, p, temp=27)
            sig = mb["signal_settled"]
            zst = mb["startup_uic_settled"]
            ok_mb = (
                sig["v(mid)"]["sub20_tone_pk"] < 0.020
                and sig["v(vcc_pre)"]["sub20_tone_pk"] < 0.020
                and sig["v(spk)"]["sub20_tone_pk"] < 0.010
                and zst["v(mid)"]["tail_pp_settled"] < 0.100
                and zst["v(vcc_pre)"]["tail_pp_settled"] < 0.150
                and zst["v(spk)"]["tail_pp_settled"] < 0.010
            )
            ok_ac = (
                ac.get("peaking_db", 99.0) < 1.0
                and ac.get("f_low", 999.0) <= 30.0
                and ac.get("f_high", 0.0) >= 20000.0
            )
            record(
                f"MOTORBOAT_AC_VCC{vcc}_RPSU{rpsu}",
                ok_mb and ok_ac,
                (
                    f"sub20_pk(MID/PRE/SPK)=({sig['v(mid)']['sub20_tone_pk']*1e3:.2f}/"
                    f"{sig['v(vcc_pre)']['sub20_tone_pk']*1e3:.2f}/{sig['v(spk)']['sub20_tone_pk']*1e3:.2f})mV "
                    f"uic_pp_SPK={zst['v(spk)']['tail_pp_settled']*1e3:.3f}mV "
                    f"Av1k={ac.get('av_1k',0):.1f} fL={ac.get('f_low',0):.1f}Hz fH={ac.get('f_high',0)/1e3:.1f}kHz "
                    f"Peak={ac.get('peaking_db',0):.3f}dB@{ac.get('peak_freq',0)/1e6:.2f}MHz"
                ),
            )

    # Corner 3: Temp in {27, 65} degC
    for vcc in (19, 15):
        iqs = {}
        for temp in (27, 65):
            p = {"VCC": vcc, "VIN_RMS": "5m", "RPSU": 0, "BF1": 255.9, "RVR1": 2}
            op = analyze_op(runner, base_cir, p, temp=temp)
            bad_dc = check_resistors(op["res_power"], "ratio_dc", f"VCC={vcc},T={temp}")
            vmid = op["nodes"]["mid"]
            iq_ma = op["iq"] * 1e3
            iqs[temp] = iq_ma
            ok_temp = (
                abs(vmid - vcc / 2.0) <= 0.5
                and 10.0 <= iq_ma <= 60.0
                and len(bad_dc) == 0
            )
            record(
                f"TEMP_{temp}C_VCC{vcc}",
                ok_temp,
                f"Vmid={vmid:.3f}V Iq={iq_ma:.2f}mA badR={bad_dc}",
            )
        ok_runaway = iqs[65] < 2.5 * max(iqs[27], 0.1)
        record(
            f"THERMAL_RATIO_VCC{vcc}",
            ok_runaway,
            f"Iq(65C)/Iq(27C)={iqs[65]/max(iqs[27],0.1):.2f}x ({iqs[27]:.2f} -> {iqs[65]:.2f} mA)",
        )

    # Corner 4: VR1-open (RVR1=1000) fail-safe check
    for vcc in (19, 15):
        for temp in (27, 65):
            p = {"VCC": vcc, "VIN_RMS": "5m", "RPSU": 0, "BF1": 255.9, "RVR1": 1000}
            op = analyze_op(runner, base_cir, p, temp=temp)
            bad_dc = check_resistors(op["res_power"], "ratio_dc", f"VR1OPEN_VCC{vcc}_T{temp}")
            iq_ma = op["iq"] * 1e3
            vmid = op["nodes"]["mid"]
            p_q_max = max(
                abs(op["iq_npn"] * (vcc - vmid)),
                abs(op["iq_pnp"] * vmid),
            )
            ok_open = iq_ma < 80.0 and p_q_max < 1.5 and len(bad_dc) == 0
            record(
                f"VR1_OPEN_VCC{vcc}_T{temp}C",
                ok_open,
                f"Iq={iq_ma:.2f}mA P_Qout_q={p_q_max:.3f}W Vmid={vmid:.3f}V badR={bad_dc}",
            )

    # Nominal Zin / Zout & Stage breakdown for hand calculation cross-check
    for vcc in (19, 15):
        p = {"VCC": vcc, "VIN_RMS": "5m", "RPSU": 0, "BF1": 255.9, "RVR1": 2}
        op = analyze_op(runner, base_cir, p, temp=27)
        ac = analyze_ac(runner, base_cir, p, temp=27)
        zin, zout = analyze_zin_zout(runner, base_cir, p, temp=27)
        ok_z = zin >= 8000.0 and zout <= 1.0 and 566.0 <= ac.get("av_1k", 0.0) <= 680.0
        record(
            f"ZIN_ZOUT_AV_VCC{vcc}",
            ok_z,
            f"Zin={zin/1e3:.2f}kOhm Zout={zout:.4f}Ohm Av={ac.get('av_1k',0):.1f} Av1={ac.get('av1_1k',0):.2f} Av2={ac.get('av2_1k',0):.2f}",
        )

    summary_line = f"WORST_RESISTOR: {worst_res_desc} | OVERALL: {'ALL PASS' if all_pass else 'FAIL'}"
    report.append(summary_line)
    print(summary_line)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write("\n".join(report) + "\n")

    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
