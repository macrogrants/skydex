"""Cepheid-template injections into quiet joined stars at real cadence.
Usage: 04_inject.py  (headline feasibility experiment, RULES frozen)"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, time
import numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import cep_lib as R
W = os.path.join(ROOT, "work/muse_bulgeceph")
PERIODS = [1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0]
AMPS = [0.15, 0.30, 0.60]
NPER_FIELD = 7  # per cell per field -> 42 per cell pooled, 1008 total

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

def harm_pass_noS(m):
    P = m["period_best"]; A = m["amp_mag"]
    K2 = bool(np.isfinite(A) and 0.10 <= A <= 1.00 and 1.0 <= P <= 5.0)
    K3 = bool(np.isfinite(m["alias_margin"]) and m["alias_margin"] >= 12)
    K4 = bool(m["nbins"] >= 7 and m["nbins_n1"] >= 1 and m["nbins_n2"] >= 3)
    K5 = bool(np.isfinite(m["amp_ap"]) and np.isfinite(A) and A > 0 and 0.4 <= m["amp_ap"] / A <= 2.5
              and np.isfinite(m["dchi_ap"]) and m["dchi_ap"] >= 0.3 * m["dchi_harm"])
    K5b = bool(np.isfinite(m["loo_ratio"]) and m["loo_ratio"] >= 0.5)
    K1h = bool(m["dchi_harm"] >= 100)
    return int(K1h and K2 and K3 and K4 and K5 and K5b), int(K1h and K2)

def main():
    t00 = time.time()
    th = json.load(open(os.path.join(ROOT, "work/muse_bulgerrl/results/varindex_thresholds.json")))
    S_min = json.load(open(os.path.join(W, "results/threshold.json")))["S_min"]
    rng = np.random.default_rng(20261212)
    rows = []
    for F in range(6):
        d = np.load(os.path.join(ROOT, f"work/muse_bulgerrl/joined/f{F}_quiet.npz"))
        Y = np.array(d["Y"], "f8"); YAP = np.array(d["YAP"], "f8")
        DY = np.array(d["DY"], "f8"); MASK = np.array(d["MASK"])
        t = np.array(d["t"], "f8"); seg = np.array(d["seg"]); mag = np.array(d["mag"])
        tb = float(t.max() - t.min()); df = 1.0 / (8.0 * tb)
        freqs = np.arange(0.02, 1.00 + 0.5 * df, df)  # P=1-50 d wide grid
        ncells = len(PERIODS) * len(AMPS)
        used = rng.choice(len(Y), size=min(len(Y), ncells * NPER_FIELD), replace=False)
        rng.shuffle(used); ptr = 0
        for P in PERIODS:
            for A in AMPS:
                idxs = used[ptr:ptr + NPER_FIELD]; ptr += NPER_FIELD
                if len(idxs) == 0:
                    continue
                ph0s = rng.random(len(idxs))
                Yi = []; YApi = []
                for k, i in enumerate(idxs):
                    yi, api = R.inject_cep_series(Y[i], YAP[i], MASK[i], t, seg, P, A, float(ph0s[k]))
                    Yi.append(yi); YApi.append(api)
                Yi = np.array(Yi); YApi = np.array(YApi)
                bf, bd, ba, chi0 = R.screen_batch(Yi, DY[idxs], MASK[idxs], t, seg, freqs)
                for k, i in enumerate(idxs):
                    m = R.harm_metrics(Yi[k], DY[i], MASK[i], YApi[k], t, seg, freqs)
                    ts = R.trend_stats(Yi[k], DY[i], MASK[i], t, seg)
                    tp = trigger_proxy(Yi[k], DY[i], MASK[i], t, seg)
                    pk, pk2 = harm_pass_noS(m)
                    ferr = abs(m["f_best"] - 1.0 / P)
                    det = int((np.isfinite(ts["z_dm"]) and abs(ts["z_dm"]) >= 5) or
                              (np.isfinite(ts["z_slope2"]) and abs(ts["z_slope2"]) >= 5))
                    rows.append(dict(field=F, P_inj=P, amp_inj=A, mag=float(mag[i]), quiet_idx=int(i),
                                     phase0=float(ph0s[k]), S_screen_wide=float(bd[k]),
                                     S_ge_Smin_P15=float(bd[k] >= S_min),
                                     trig_proxy=float(tp), trig_proxy_pass=int(tp > th["T99_vchi2"]),
                                     detectable=det, z_dm=ts["z_dm"], z_slope2=ts["z_slope2"], dm_mag=ts["dm_mag"],
                                     alias_ok=int(ferr <= 1.5 / tb),
                                     exact_ok=int(abs(m["period_best"] - P) / P <= 0.01),
                                     pass_harm_noS=pk, pass_K1hK2=pk2,
                                     period_best=float(m["period_best"]), dchi_harm=float(m["dchi_harm"]),
                                     amp_mag=float(m["amp_mag"]), alias_margin=float(m["alias_margin"]),
                                     nbins=int(m["nbins"]), loo_ratio=float(m["loo_ratio"])))
                print(f"f{F} P={P} A={A} done {time.time()-t00:.0f}s", flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(W, "results/injections.csv"), index=False)
    g = out.groupby(["P_inj", "amp_inj"]).agg(n=("detectable", "size"), det=("detectable", "mean"),
        trig=("trig_proxy_pass", "mean"), exact=("exact_ok", "mean"), alias=("alias_ok", "mean"),
        passh=("pass_harm_noS", "mean"))
    print(g.to_string()); print("total", len(out), f"{time.time()-t00:.0f}s")

if __name__ == "__main__":
    main()
