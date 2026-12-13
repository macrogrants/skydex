"""Stage-H 2-harmonic refit (P=1-5 d) + frozen K cuts. Usage: 03_harmonic.py --mode real|scrambled|inverted"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, json, time
import numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import cep_lib as R
W = os.path.join(ROOT, "work/muse_bulgeceph")
FMIN, FMAX = 0.20, 1.00

def eval_cuts_K(S, m, S_min):
    P = m["period_best"]; A = m["amp_mag"]
    K1 = bool(S >= S_min and m["dchi_harm"] >= 100)
    K2 = bool(np.isfinite(A) and 0.10 <= A <= 1.00 and 1.0 <= P <= 5.0)
    K3 = bool(np.isfinite(m["alias_margin"]) and m["alias_margin"] >= 12)
    K4 = bool(m["nbins"] >= 7 and m["nbins_n1"] >= 1 and m["nbins_n2"] >= 3)
    K5 = bool(np.isfinite(m["amp_ap"]) and np.isfinite(A) and A > 0 and 0.4 <= m["amp_ap"] / A <= 2.5
              and np.isfinite(m["dchi_ap"]) and m["dchi_ap"] >= 0.3 * m["dchi_harm"])
    K5b = bool(np.isfinite(m["loo_ratio"]) and m["loo_ratio"] >= 0.5)
    return dict(K1=int(K1), K2=int(K2), K3=int(K3), K4=int(K4), K5=int(K5), K5b=int(K5b),
                passK1K6=int(K1 and K2 and K3 and K4 and K5 and K5b))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", required=True,
            choices=["real", "scrambled", "inverted"])
    a = ap.parse_args(); t00 = time.time()
    S_min = json.load(open(os.path.join(W, "results/threshold.json")))["S_min"]
    scr = pd.read_csv(os.path.join(W, f"results/screen_{a.mode}.csv"))
    sel = scr[scr.S_screen >= S_min]
    rows = []
    for F in range(6):
        sub = sel[sel.field == F]
        if len(sub) == 0:
            print(f"f{F} {a.mode} no screen passers", flush=True); continue
        d = np.load(os.path.join(ROOT, f"work/muse_bulgerrl/joined/f{F}_triggered.npz"))
        Y = np.array(d["Y"], "f8"); DY = np.array(d["DY"], "f8"); MASK = np.array(d["MASK"]); YAP = np.array(d["YAP"], "f8")
        t = np.array(d["t"], "f8"); seg = np.array(d["seg"])
        if a.mode == "inverted":
            Y = -Y; YAP = -YAP
        elif a.mode == "scrambled":
            rng = np.random.default_rng(20261212 + F)
            perms = {}
            for sg in (0, 1):
                cols = np.nonzero(seg == sg)[0]
                perms[sg] = (cols, np.argsort(rng.random((len(Y), len(cols))), axis=1))
            def apply(arr, perms=perms):
                o = arr.copy()
                for sg, (cols, perm) in perms.items():
                    o[:, cols] = np.take_along_axis(arr[:, cols], perm, axis=1)
                return o
            # same perms sequence as 01_screen scrambled (seed 20261212+field)
            Y, DY, MASK, YAP = apply(Y), apply(DY), apply(MASK), apply(YAP)
        tb = float(t.max() - t.min()); df = 1.0 / (8.0 * tb)
        freqs = np.arange(FMIN, FMAX + 0.5 * df, df)
        for _, r in sub.iterrows():
            i = int(r.idx)
            m = R.harm_metrics(Y[i], DY[i], MASK[i], YAP[i], t, seg, freqs)
            c = eval_cuts_K(float(r.S_screen), m, S_min)
            base = dict(field=F, mode=a.mode, idx=i, ra=float(r.ra), dec=float(r.dec), mag=float(r.mag),
                        unit2=int(r.unit2), sid2=int(r.sid2), unit1=int(r.unit1), sid1=int(r.sid1),
                        S_screen=float(r.S_screen), sine_semiamp_frac=float(r.sine_semiamp_frac))
            base.update(m); base.update(c); rows.append(base)
        print(f"f{F} {a.mode} harmonic {len(sub)} cum {len(rows)} {time.time()-t00:.0f}s", flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(W, f"results/harmonic_{a.mode}.csv"), index=False)
    if len(out):
        print(a.mode, "n_harm", len(out), "passK1K6", int(out.passK1K6.sum()))

if __name__ == "__main__":
    main()
