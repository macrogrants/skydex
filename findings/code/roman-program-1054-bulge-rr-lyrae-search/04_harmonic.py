"""Stage H harmonic refit for screen passers. Usage: 04_harmonic.py --mode real|scrambled (all fields)"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, json, time
import numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import rr_lib as R
W = os.path.join(ROOT, "work/muse_bulgerrl")


def eval_cuts(S, m, S_min):
    P = m["period_best"]; A = m["amp_mag"]
    C1 = bool(S >= S_min and m["dchi_harm"] >= 100)
    C2 = bool(np.isfinite(A) and A <= 1.20 and ((0.38 <= P <= 1.05 and A >= 0.22) or (0.18 <= P <= 0.45 and 0.12 <= A <= 0.60)))
    C3 = bool(np.isfinite(m["alias_margin"]) and m["alias_margin"] >= 12)
    C4 = bool(m["nbins"] >= 7 and m["nbins_n1"] >= 1 and m["nbins_n2"] >= 3)  # Amendment A3
    C5 = bool(np.isfinite(m["amp_ap"]) and np.isfinite(A) and A > 0 and 0.4 <= m["amp_ap"] / A <= 2.5 and np.isfinite(m["dchi_ap"]) and m["dchi_ap"] >= 0.3 * m["dchi_harm"])
    C5b = bool(np.isfinite(m["loo_ratio"]) and m["loo_ratio"] >= 0.5)
    sub = "RRab" if (0.38 <= P <= 1.05 and A >= 0.22) else ("RRc" if (0.18 <= P <= 0.45 and 0.12 <= A <= 0.60) else "")
    return dict(C1=int(C1), C2=int(C2), C3=int(C3), C4=int(C4), C5=int(C5), C5b=int(C5b),
                passC1C6=int(C1 and C2 and C3 and C4 and C5 and C5b), subclass=sub)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", choices=["real", "scrambled"], required=True)
    a = ap.parse_args(); t0 = time.time()
    S_min = json.load(open(os.path.join(W, "results/threshold.json")))["S_min"]
    rows = []
    for F in range(6):
        scr = pd.read_csv(os.path.join(W, f"results/screen_f{F}_{a.mode}.csv"))
        sel = scr[scr.S_screen >= S_min]
        if len(sel) == 0:
            print(f"f{F} {a.mode} no screen passers"); continue
        d = np.load(os.path.join(W, "joined", f"f{F}_triggered.npz"))
        Y = np.array(d["Y"], "f8"); YAP = np.array(d["YAP"], "f8")
        DY = np.array(d["DY"], "f8"); MASK = np.array(d["MASK"])
        t = np.array(d["t"], "f8"); seg = np.array(d["seg"])
        if a.mode == "scrambled":
            rng = np.random.default_rng(20261212 + F)
            for arr_name in ("Y", "DY", "MASK", "YAP"):
                pass  # permutations regenerated below in the same order as 02_screen
            rng = np.random.default_rng(20261212 + F)
            perms = {}
            for sg in (0, 1):
                cols = np.nonzero(seg == sg)[0]
                perms[sg] = (cols, np.argsort(rng.random((len(Y), len(cols))), axis=1))
            def apply(arr):
                out = arr.copy()
                for sg, (cols, perm) in perms.items():
                    out[:, cols] = np.take_along_axis(arr[:, cols], perm, axis=1)
                return out
            Y, DY, MASK, YAP = apply(Y), apply(DY), apply(MASK), apply(YAP)
        freqs, tb = R.freq_grid(t)
        for _, r in sel.iterrows():
            i = int(r.idx)
            m = R.harm_metrics(Y[i], DY[i], MASK[i], YAP[i], t, seg, freqs)
            c = eval_cuts(float(r.S_screen), m, S_min)
            base = dict(field=F, mode=a.mode, idx=i, ra=float(r.ra), dec=float(r.dec), mag=float(r.mag),
                        unit2=int(r.unit2), sid2=int(r.sid2), unit1=int(r.unit1), sid1=int(r.sid1),
                        S_screen=float(r.S_screen), sine_semiamp_frac=float(r.sine_semiamp_frac))
            base.update(m); base.update(c); rows.append(base)
        print(f"f{F} {a.mode} harmonic {len(sel)} stars, cum {len(rows)} {time.time()-t0:.0f}s", flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(W, f"results/harmonic_{a.mode}.csv"), index=False)
    if len(out):
        print(a.mode, "n_harm", len(out), "passC1C6", int(out.passC1C6.sum()),
              "C1", int(out.C1.sum()), "C2", int(out.C2.sum()))


if __name__ == "__main__":
    main()
