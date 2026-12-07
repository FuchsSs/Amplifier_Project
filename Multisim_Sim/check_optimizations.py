import ctypes, tempfile, os, math
lib = ctypes.CDLL("/usr/lib/x86_64-linux-gnu/libngspice.so.0")
lines = []
@ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
def cb(msg, i, u):
    if msg:
        t = msg.decode("utf-8", "replace")
        for p in ("stdout ", "stderr "):
            if t.startswith(p): t = t[len(p):]; break
        lines.append(t)
    return 0
@ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
def bg(f, a, b, i, u): return 0
lib.ngSpice_Init(cb, None, None, None, None, bg, None)
BASE = open("/home/fuchs/Documents/Amplifier_Project/Multisim_Sim/amp_classAB_v2_opt.cir").read()

def run(cir, cmds):
    lines.clear()
    with tempfile.NamedTemporaryFile("w", suffix=".cir", delete=False) as f:
        f.write(cir); p = f.name
    lib.ngSpice_Command(f"source {p}".encode())
    for c in cmds: lib.ngSpice_Command(c.encode())
    lib.ngSpice_Command(b"destroy all"); os.unlink(p)
    return list(lines)

def variant(ce_node="E1A", ce="47u", rf=None, vr1=2, re34="0.47"):
    c = BASE.replace("Ce E1B 0 47u", f"Ce {ce_node} 0 {ce}").replace(".param RVR1=2", f".param RVR1={vr1}")
    c = c.replace("Re3 EN MID 0.47", f"Re3 EN MID {re34}").replace("Re4 MID EP 0.47", f"Re4 MID EP {re34}")
    if rf: c = c.replace("RL SPK 0 8", f"RL SPK 0 8\nRf SPK FB {rf}\nCf FB E1 100u")
    return c

def thd_pt(c, v):
    c = c.replace(".param VAMP=0.2", f".param VAMP={v}")
    out = run(c, ["tran 20u 40m 30m 20u", "fourier 1k v(spk)"])
    fund, thd = 0.0, float("nan")
    for ln in out:
        if "THD:" in ln:
            try: thd = float(ln.split("THD:")[-1].split("%")[0])
            except: pass
        p = ln.split()
        if len(p) >= 3 and p[0] == "1":
            try:
                if abs(float(p[1]) - 1000) < 10: fund = float(p[2])
            except: pass
    return fund, thd

def bw(c):
    out = run(c, ["ac dec 40 5 200k", "print frequency mag(v(spk))"])
    fr, mg = [], []
    for ln in out:
        p = ln.split()
        if len(p) >= 3 and p[0].isdigit():
            try: fr.append(float(p[1])); mg.append(float(p[2]))
            except: pass
    i = min(range(len(fr)), key=lambda k: abs(fr[k]-1000))
    th = mg[i]/math.sqrt(2)
    band = [fr[k] for k in range(len(fr)) if mg[k] >= th]
    return mg[i], band[0], band[-1]

tests = [
 ("B  Ce=47u  (hien tai)",        variant("E1A","47u")),
 ("B  Ce=220u",                   variant("E1A","220u")),
 ("B  Ce=470u",                   variant("E1A","470u")),
 ("A  Ce=470u",                   variant("E1B","470u")),
 ("B  Ce=470u + NFB Rf=470",      variant("E1A","470u", rf=470)),
 ("B  Ce=470u + NFB Rf=220",      variant("E1A","470u", rf=220)),
 ("B  Ce=470u + NFB Rf=100",      variant("E1A","470u", rf=100)),
 ("B  Ce=470u, Re3/4=0.22",       variant("E1A","470u", re34="0.22")),
]
for name, c in tests:
    g, lo, hi = bw(c)
    row = []
    for v in (0.1, 0.2, 0.4, 0.8):
        f, t = thd_pt(c, v)
        row.append(f"Vin={v}: {f*f/16*1000:6.1f}mW/{t:5.1f}%")
    print(f"{name:28s} Av={g:5.2f} f_low={lo:6.1f}Hz f_high={hi/1000:5.0f}k | " + " | ".join(row))

print("---- NFB dung huong: SPK -> Rf -> Cf -> BASE1 ----")
def variant_b(rf, ce="470u"):
    c = variant("E1A", ce)
    return c.replace("RL SPK 0 8", f"RL SPK 0 8\nRf SPK FB {rf}\nCf FB BASE1 100u")
for rf in ("4.7k", "10k", "22k", "47k"):
    c = variant_b(rf)
    g, lo, hi = bw(c)
    row = []
    for v in (0.1, 0.2, 0.4, 0.8):
        f, t = thd_pt(c, v)
        row.append(f"Vin={v}: {f*f/16*1000:6.1f}mW/{t:5.1f}%")
    print(f"B Ce=470u NFB->base Rf={rf:5s} Av={g:5.2f} f_low={lo:6.1f}Hz f_high={hi/1000:5.0f}k | " + " | ".join(row))
# Mode A with NFB too
for rf in ("22k",):
    c = variant_b(rf).replace("Ce E1A 0 470u", "Ce E1B 0 470u")
    g, lo, hi = bw(c)
    row = []
    for v in (0.2, 0.4, 0.8, 1.2):
        f, t = thd_pt(c, v)
        row.append(f"Vin={v}: {f*f/16*1000:6.1f}mW/{t:5.1f}%")
    print(f"A Ce=470u NFB->base Rf={rf:5s} Av={g:5.2f} f_low={lo:6.1f}Hz f_high={hi/1000:5.0f}k | " + " | ".join(row))
