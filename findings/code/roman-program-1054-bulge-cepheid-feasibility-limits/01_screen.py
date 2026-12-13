"""Trend stats + Stage-S screen (P=1-5 d) for one mode, all fields.
Usage: 01_screen.py --mode real|scrambled|inverted"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, time
import numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import cep_lib as R
W = os.path.join(ROOT, "work/muse_bulgeceph")
FMIN, FMAX = 0.20, 1.00  # P=1-5 d, frozen in RULES

def transform(Y, DY, MASK, YAP, seg, mode, field):
    if mode == "real":
        return Y, DY, MASK, YAP
    if mode == "inverted":
        return -Y, DY, MASK, -YAP
    rng = np.random.default_rng(20261212 + field)
    perms = {}
    for sg in (0, 1):
        cols = np.nonzero(seg == sg)[0]
        perms[sg] = (cols, np.argsort(rng.random((len(Y), len(cols))), axis=1))
    out = []
    for arr in (Y, DY, MASK, YAP):
        a = arr.copy()
        for sg, (cols, perm) in perms.items():
            a[:, cols] = np.take_along_axis(arr[:, cols], perm, axis=1)
        out.append(a)
    return tuple(out)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", required=True,
            choices=["real", "scrambled", "inverted"])
    a = ap.parse_args(); t00 = time.time()
    os.makedirs(os.path.join(W, "results"), exist_ok=True)
    scr_rows = []; trend_rows = []
    for F in range(6):
        d = np.load(os.path.join(ROOT, f"work/muse_bulgerrl/joined/f{F}_triggered.npz"))
        Y = np.array(d["Y"], "f8"); DY = np.array(d["DY"], "f8"); MASK = np.array(d["MASK"]); YAP = np.array(d["YAP"], "f8")
        t = np.array(d["t"], "f8"); seg = np.array(d["seg"])
        Y, DY, MASK, YAP = transform(Y, DY, MASK, YAP, seg, a.mode, F)
        tb = float(t.max() - t.min()); df = 1.0 / (8.0 * tb)
        freqs = np.arange(FMIN, FMAX + 0.5 * df, df)
        bf, bd, ba, chi0 = R.screen_batch(Y, DY, MASK, t, seg, freqs)
        base = dict(field=F, idx=np.arange(len(Y)), ra=d["ra"], dec=d["dec"], mag=d["mag"],
                    unit2=d["unit2"], sid2=d["sid2"], unit1=d["unit1"], sid1=d["sid1"],
                    vchi2=d["vchi2"], sindchi=d["sindchi"])
        scr = pd.DataFrame(base); scr["mode"] = a.mode
        scr["best_freq"] = bf; scr["best_period"] = 1.0 / bf; scr["S_screen"] = bd
        scr["sine_semiamp_frac"] = ba; scr["chi0"] = chi0; scr["nv"] = MASK.sum(1)
        scr_rows.append(scr)
        for i in range(len(Y)):
            ts = R.trend_stats(Y[i], DY[i], MASK[i], t, seg)
            trend_rows.append(dict(field=F, idx=i, unit2=int(d["unit2"][i]), sid2=int(d["sid2"][i]),
                                   ra=float(d["ra"][i]), dec=float(d["dec"][i]), mag=float(d["mag"][i]), **ts))
        print(f"f{F} {a.mode} n={len(Y)} S med={np.median(bd):.1f} p99={np.percentile(bd,99):.1f} max={bd.max():.1f} {time.time()-t00:.0f}s", flush=True)
    pd.concat(scr_rows).to_csv(os.path.join(W, f"results/screen_{a.mode}.csv"), index=False)
    pd.DataFrame(trend_rows).to_csv(os.path.join(W, f"results/trend_{a.mode}.csv"), index=False)
    print(a.mode, "done", f"{time.time()-t00:.0f}s", flush=True)

if __name__ == "__main__":
    main()
