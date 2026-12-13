"""Stage S screen for one field. Usage: 02_screen.py --field F --mode real|scrambled"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, time
import numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import rr_lib as R
WOUT = os.path.join(ROOT, "work/muse_bulgerrl")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--field", type=int, required=True)
    ap.add_argument("--mode", choices=["real", "scrambled"], required=True)
    a = ap.parse_args()
    t0 = time.time()
    d = np.load(os.path.join(WOUT, "joined", f"f{a.field}_triggered.npz"))
    Y = np.array(d["Y"], "f8"); DY = np.array(d["DY"], "f8"); MASK = np.array(d["MASK"])
    t = np.array(d["t"], "f8"); seg = np.array(d["seg"])
    if a.mode == "scrambled":
        rng = np.random.default_rng(20261212 + a.field)
        Y2 = Y.copy(); DY2 = DY.copy(); M2 = MASK.copy()
        for sg in (0, 1):
            cols = np.nonzero(seg == sg)[0]
            perm = np.argsort(rng.random((len(Y), len(cols))), axis=1)
            Y2[:, cols] = np.take_along_axis(Y[:, cols], perm, axis=1)
            DY2[:, cols] = np.take_along_axis(DY[:, cols], perm, axis=1)
            M2[:, cols] = np.take_along_axis(MASK[:, cols], perm, axis=1)
        Y, DY, MASK = Y2, DY2, M2
    freqs, tb = R.freq_grid(t)
    bf, bd, ba, chi0 = R.screen_batch(Y, DY, MASK, t, seg, freqs)
    out = pd.DataFrame(dict(field=a.field, idx=np.arange(len(Y)), mode=a.mode,
                            ra=d["ra"], dec=d["dec"], mag=d["mag"], unit2=d["unit2"], sid2=d["sid2"],
                            unit1=d["unit1"], sid1=d["sid1"], vchi2=d["vchi2"], sindchi=d["sindchi"],
                            best_freq=bf, best_period=1.0 / bf, S_screen=bd, sine_semiamp_frac=ba,
                            chi0=chi0, nv=MASK.sum(1)))
    od = os.path.join(WOUT, "results"); os.makedirs(od, exist_ok=True)
    out.to_csv(os.path.join(od, f"screen_f{a.field}_{a.mode}.csv"), index=False)
    print(f"f{a.field} {a.mode} n={len(out)} S median={np.median(bd):.1f} "
          f"p99={np.percentile(bd, 99):.1f} max={bd.max():.1f} {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
