"""Shared light-curve preparation + group statistics for muse_wdpuls (RULES sec.2-3).
Deepvar offsets/jitter REUSED from deepvar results files (not recomputed)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd
from scipy import stats

JIT = None
def load_prepared():
    global JIT
    lc = pd.read_parquet("work/muse_deepvar/results/lightcurves.parquet")
    off = pd.read_csv("work/muse_deepvar/results/ensemble_offsets.csv")
    corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples() if pd.notna(r.offset)}
    lc["off"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
    lc["fluxc"] = lc.flux.values / (1 + lc.off.values)
    lc["errc"] = lc.err.values / (1 + lc.off.values)
    jitf = pd.read_csv("work/muse_deepvar/results/jitter.csv")
    JIT = {r.filt: float(r.jitter) for r in jitf.itertuples()}
    # med_ref per point: (rid,date,filt) median if subgroup n>=2 else (rid,filt) overall median
    g = lc.groupby(["rid", "date", "filt"], observed=True)["fluxc"]
    med_fast = g.transform("median"); n_fast = g.transform("size")
    med_all = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
    lc["med_ref"] = np.where(n_fast.values >= 2, med_fast.values, med_all.values)
    lc["med_all"] = med_all.values
    lc["y"] = lc.fluxc.values / lc.med_ref.values - 1.0
    lc["dy"] = lc.errc.values / lc.med_ref.values
    lc["dyt"] = np.sqrt(lc.dy.values ** 2 + np.array([JIT[x] for x in lc.filt.values]) ** 2)
    # uncorrected variant
    lc["yu"] = lc.flux.values / lc.med_ref.values - 1.0
    lc["dytu"] = np.sqrt((lc.err.values / lc.med_ref.values) ** 2 + np.array([JIT[x] for x in lc.filt.values]) ** 2)
    return lc

def ls_stats(t, y, dy):
    """Within-visit LS per RULES sec.3: P in [0.02,0.5] d, df=1/(10*span) capped 2000 freqs."""
    from astropy.timeseries import LombScargle
    t = np.asarray(t, float); y = np.asarray(y, float); dy = np.asarray(dy, float)
    span = float(t.max() - t.min()) if len(t) > 1 else 0.0
    if len(t) < 6 or span <= 0:
        return dict(ls_P=np.nan, ls_power=np.nan, ls_fap=np.nan, ls_amp=np.nan, ls_phase_cov=np.nan, ls_nfreq=0)
    df = 1.0 / (10.0 * span)
    freq = np.arange(1 / 0.5, 1 / 0.02 + df, df)
    if len(freq) > 2000:
        freq = np.linspace(freq.min(), freq.max(), 2000)
    ls = LombScargle(t, y, dy, fit_mean=True, center_data=True, normalization="standard")
    pwr = ls.power(freq, method="auto")
    k = int(np.argmax(pwr)); fb = float(freq[k]); pb = float(pwr[k])
    try: fap = float(ls.false_alarm_probability(pb, method="baluev"))
    except Exception: fap = np.nan
    model_s = ls.model(t, fb)
    amp = float((model_s.max() - model_s.min()) / 2)
    phase = (t * fb) % 1.0
    pcov = float(len(np.unique(np.minimum((phase * 10).astype(int), 9))) / 10.0)
    return dict(ls_P=1.0 / fb, ls_power=pb, ls_fap=fap, ls_amp=amp, ls_phase_cov=pcov, ls_nfreq=int(len(freq)))

def group_stats(g, ycol="y", dycol="dyt", do_ls=False):
    """g: dataframe subset for one group, sorted by mjd. Returns dict."""
    y = g[ycol].values.astype(float); dy = g[dycol].values.astype(float); t = g.mjd.values.astype(float)
    n = len(g)
    if n == 0: return dict(n=0)
    w = 1.0 / np.maximum(dy, 1e-12) ** 2
    wm = float(np.sum(w * y) / np.sum(w)) if np.sum(w) > 0 else float(np.mean(y))
    chi2 = float(np.sum(((y - wm) / dy) ** 2))
    dof = max(n - 1, 1)
    p = float(stats.chi2.sf(chi2, dof)) if n >= 2 else np.nan
    dev = (y - wm) / dy
    sgn = 1 if np.sum(dev) >= 0 else -1
    n35_same = int(np.sum(dev * sgn > 3.5))
    imax = int(np.argmax(np.abs(dev)))
    out = dict(n=n, span_d=float(t.max() - t.min()) if n > 1 else 0.0,
               med_dt_min=float(np.median(np.diff(np.sort(t))) * 1440) if n > 1 else np.nan,
               chi2=chi2, chi2dof=chi2 / dof, chi2_p=p, semi_range=float((y.max() - y.min()) / 2),
               max_dev_sigma=float(dev[imax]), max_dev_sign=int(sgn), n_dev35_same=n35_same,
               n_filt=int(g.filt.nunique()) if "filt" in g else np.nan)
    if do_ls:
        out.update(ls_stats(t, y, dy))
    return out

def primary_pass(st, kind):
    if kind == "pooled":
        return bool(st.get("n", 0) >= 6 and np.isfinite(st.get("chi2_p", np.nan)) and st["chi2_p"] < 1e-4
                    and st.get("semi_range", 0) >= 0.15 and st.get("n_dev35_same", 0) >= 2)
    else:
        return bool(st.get("n", 0) >= 4 and np.isfinite(st.get("chi2_p", np.nan)) and st["chi2_p"] < 1e-4
                    and st.get("semi_range", 0) >= 0.15 and st.get("n_dev35_same", 0) >= 2)

def secondary_pass(st):
    return bool(st.get("n", 0) >= 3 and np.isfinite(st.get("chi2_p", np.nan)) and st["chi2_p"] < 1e-5
                and st.get("semi_range", 0) >= 0.15 and abs(st.get("max_dev_sigma", 0)) > 4)
