"""RR injections into quiet joined stars at real cadence. Usage: 06_inject.py"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, time
import numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import rr_lib as R
from rr_lib import template_mag_curve
sys.path.insert(0, here)
import importlib.util
spec = importlib.util.spec_from_file_location("harm04", os.path.join(here, "04_harmonic.py"))
h04 = importlib.util.module_from_spec(spec); spec.loader.exec_module(h04)
W = os.path.join(ROOT, "work/muse_bulgerrl")
PERIODS = [0.25, 0.32, 0.45, 0.55, 0.70, 0.90]
AMPS = [0.20, 0.35, 0.50]
NPER = 10  # per field per cell -> 60 per cell pooled


def trigger_proxy(y, dy, mask, t, seg):
    cols = np.nonzero(seg == 1)[0]
    tt = t[cols]; yy = y[cols]; mm = mask[cols]; dd = dy[cols]
    vid = np.zeros(len(tt), int)
    if len(tt) > 1:
        vid[1:] = np.cumsum(np.diff(tt) > 0.01)
    sig = np.nanmedian(dd[mm]) if mm.any() else np.nan
    chi = 0.0
    for v in np.unique(vid):
        s = (vid == v) & mm
        if s.sum() >= 1 and np.isfinite(sig) and sig > 0:
            chi += (np.nanmean(yy[s]) / (sig / np.sqrt(s.sum()))) ** 2
    return float(chi)


def main():
    t00 = time.time()
    th = json.load(open(os.path.join(W, "results/varindex_thresholds.json")))
    S_min = json.load(open(os.path.join(W, "results/threshold.json")))["S_min"]
    rng = np.random.default_rng(20261212)
    rows = []
    for F in range(6):
        d = np.load(os.path.join(W, "joined", f"f{F}_quiet.npz"))
        Y = np.array(d["Y"], "f8"); YAP = np.array(d["YAP"], "f8")
        DY = np.array(d["DY"], "f8"); MASK = np.array(d["MASK"])
        t = np.array(d["t"], "f8"); seg = np.array(d["seg"]); mag = np.array(d["mag"])
        freqs, tb = R.freq_grid(t)
        used = rng.choice(len(Y), size=min(len(Y), 36 * 2 * NPER), replace=False)
        rng.shuffle(used); ptr = 0
        for typ in ("RRab", "RRc"):
            for P in PERIODS:
                for A in AMPS:
                    idxs = used[ptr:ptr + NPER]; ptr += NPER
                    if len(idxs) == 0:
                        continue
                    Yi = []; YApi = []
                    ph0s = rng.random(len(idxs))
                    for k, i in enumerate(idxs):
                        yi, api = R.inject_series(Y[i], YAP[i], MASK[i], t, seg, P, A, typ, float(ph0s[k]))
                        Yi.append(yi); YApi.append(api)
                    Yi = np.array(Yi); YApi = np.array(YApi)
                    bf, bd, ba, chi0 = R.screen_batch(Yi, DY[idxs], MASK[idxs], t, seg, freqs)
                    for k, i in enumerate(idxs):
                        m = R.harm_metrics(Yi[k], DY[i], MASK[i], YApi[k], t, seg, freqs)
                        c = h04.eval_cuts(float(bd[k]), m, S_min)
                        ferr = abs(m["f_best"] - 1.0 / P)
                        rows.append(dict(field=F, typ=typ, P_inj=P, amp_inj=A, mag=float(mag[i]),
                                         quiet_idx=int(i), S_screen=float(bd[k]),
                                         trig_proxy=trigger_proxy(Yi[k], DY[i], MASK[i], t, seg),
                                         trig_proxy_pass=int(trigger_proxy(Yi[k], DY[i], MASK[i], t, seg) > th["T99_vchi2"]),
                                         alias_ok=int(ferr <= 1.5 / tb), exact_ok=int(abs(m["period_best"] - P) / P <= 0.01),
                                         passC1C6=c["passC1C6"], **{kk: m[kk] for kk in
                                            ("period_best", "dchi_harm", "amp_mag", "alias_margin", "nbins", "loo_ratio")}))
                    print(f"f{F} {typ} P={P} A={A} done {time.time()-t00:.0f}s", flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(W, "results/injections.csv"), index=False)
    g = out.groupby(["typ", "P_inj", "amp_inj"]).agg(n=("passC1C6", "size"),
        rec=("passC1C6", lambda s: float(s.mean())), alias=("alias_ok", "mean"),
        trig=("trig_proxy_pass", "mean"))
    print(g.to_string())
    print("total", len(out), f"{time.time()-t00:.0f}s")


if __name__ == "__main__":
    main()
