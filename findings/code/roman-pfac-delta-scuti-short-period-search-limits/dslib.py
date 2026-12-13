"""Shared helpers for muse_deltasct. Entry scripts set thread env vars BEFORE
importing numpy or this module. Processing copied exactly from muse_deepvar
02_search.py (offsets, jitter); wild cells from RULES sec.3."""
import numpy as np, pandas as pd
from astropy.timeseries import LombScargle

ROOT = "."
DV = f"{ROOT}/work/muse_deepvar/results"
OUT = f"{ROOT}/work/muse_deltasct/results"

WILD_CELLS = {
    (61772, "2026-10-07", "f158"), (61772, "2026-10-14", "f087"), (61772, "2026-12-06", "f087"),
    (72628, "2026-10-10", "f158"), (72628, "2026-10-14", "f184"), (72628, "2026-10-29", "f184"),
    (99675, "2026-10-14", "f184"), (99675, "2026-10-29", "f184"), (99675, "2026-11-06", "f184"),
    (134116, "2026-10-07", "f158"), (134116, "2026-10-10", "f158"),
}
NEVER_CLAIM = {61772, 78397, 819559}

def load_processed():
    """Return per-point dataframe with y, dyt, primary flag (wild cells out)."""
    lc = pd.read_parquet(f"{DV}/lightcurves.parquet")
    off = pd.read_csv(f"{DV}/ensemble_offsets.csv")
    corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
    lc["offcorr"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
    lc["fluxc"] = lc.flux.values / (1 + lc.offcorr.values)
    lc["errc"] = lc.err.values / (1 + lc.offcorr.values)
    med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
    lc["medfilt"] = med.values
    lc["y"] = lc.fluxc.values / med.values - 1.0
    lc["dy"] = lc.errc.values / med.values
    # uncorrected normalised series for offset sensitivity (sec.5 rule 6)
    medu = lc.groupby(["rid", "filt"], observed=True)["flux"].transform("median")
    lc["y_uncorr"] = lc.flux.values / medu.values - 1.0
    lc["dy_uncorr"] = lc.err.values / medu.values
    jit = pd.read_csv(f"{DV}/jitter.csv").set_index("filt")["jitter"].to_dict()
    lc["jit"] = [jit[x] for x in lc.filt.values]
    lc["dyt"] = np.sqrt(lc.dy.values**2 + lc.jit.values**2)
    lc["dyt_uncorr"] = np.sqrt(lc.dy_uncorr.values**2 + lc.jit.values**2)
    key = list(zip(lc.rid.values.astype(int), lc.date.values, lc.filt.values))
    lc["wild_cell"] = [k in WILD_CELLS for k in key]
    lc["primary"] = ~lc["wild_cell"]
    return lc

def freq_grid(tmin, tmax):
    T = float(tmax - tmin)
    return np.arange(1/0.30, 1/0.02, 1.0/(10*T))

def ls_best(t, y, dy, freq):
    ls = LombScargle(t, y, dy, fit_mean=True, center_data=True, normalization="standard")
    pwr = ls.power(freq, method="auto")
    k = int(np.argmax(pwr)); fb = float(freq[k]); pb = float(pwr[k])
    try:
        fap = float(ls.false_alarm_probability(pb, method="baluev"))
    except Exception:
        fap = np.nan
    far = np.abs(freq - fb) > 0.05 * fb
    p2 = float(pwr[far].max()) if far.any() else np.nan
    model_s = ls.model(t, fb)
    A = float((model_s.max() - model_s.min()) / 2)
    tg = np.linspace(0, 1.0/fb, 200, endpoint=False)
    mf = ls.model(tg + t.min(), fb)
    A_full = float((mf.max() - mf.min()) / 2)
    phase = (t * fb) % 1.0
    pcov = float(len(np.unique(np.minimum((phase*10).astype(int), 9))) / 10.0)
    sigA = float(np.sqrt(2.0 / np.sum(1.0/dy**2)))
    return dict(P_best=1.0/fb, freq_best=fb, power=pb, power2=p2, fap_baluev=fap,
                amp=A, amp_full=A_full, sig_amp=sigA, phase_cov=pcov)

def screen_pass(r):
    if not np.isfinite(r.get("amp", np.nan)):
        return 0
    return int((r["power"] >= 0.30) and (r["fap_baluev"] <= 1e-4)
               and (r["amp"] >= 0.04) and (r["amp"]/max(r["sig_amp"], 1e-12) >= 6))

def sine_fit_fixed(t, y, dy, P):
    """Weighted y = a + b sin + c cos at fixed P. Returns amp, peak phase (cycles), sigA."""
    th = 2*np.pi*t/P
    X = np.column_stack([np.ones_like(t), np.sin(th), np.cos(th)])
    w = 1.0/dy**2
    XtW = X.T * w
    try:
        beta = np.linalg.solve(XtW @ X, XtW @ y)
    except np.linalg.LinAlgError:
        return dict(amp=np.nan, phase=np.nan, sigA=np.nan, b=np.nan, c=np.nan)
    b, c = float(beta[1]), float(beta[2])
    amp = float(np.hypot(b, c))
    phase = float((np.arctan2(b, c)/(2*np.pi)) % 1.0)
    sigA = float(np.sqrt(2.0/np.sum(w)))
    return dict(amp=amp, phase=phase, sigA=sigA, b=b, c=c)

def circ_diff(p1, p2):
    d = abs(p1-p2) % 1.0
    return min(d, 1.0-d)

def segment_replication(g, Pbest):
    """g: primary points of one star (columns mjd,date,filt,y,dyt).
    Frozen RULES sec.5 rule 2. Returns summary dict + per-segment rows."""
    gf = sine_fit_fixed(g.mjd.values, g.y.values, g.dyt.values, Pbest)
    rows = []
    nights, filts = set(), set()
    for (date, filt), gs in g.groupby(["date", "filt"], observed=True):
        n = len(gs); span = float(gs.mjd.max()-gs.mjd.min()) if n else 0.0
        grade = int(n >= 6 and span >= 0.30*Pbest)
        rec = dict(date=date, filt=filt, n=n, span=span, grade=grade,
                   A_seg=np.nan, phase_seg=np.nan, sigA_seg=np.nan, dphase=np.nan, replicates=0)
        if grade and np.isfinite(gf["amp"]):
            sf = sine_fit_fixed(gs.mjd.values, gs.y.values, gs.dyt.values, Pbest)
            rec.update(A_seg=sf["amp"], phase_seg=sf["phase"], sigA_seg=sf["sigA"],
                       dphase=circ_diff(sf["phase"], gf["phase"]))
            ok = int(np.isfinite(sf["amp"]) and sf["amp"] >= 0.02
                     and sf["amp"] >= 0.5*gf["amp"] and rec["dphase"] <= 0.25
                     and sf["amp"]/max(sf["sigA"], 1e-12) >= 3)
            rec["replicates"] = ok
            if ok:
                nights.add(date); filts.add(filt)
        rows.append(rec)
    return (dict(A_global_sine=gf["amp"], phase_global=gf["phase"],
                 n_seg_grade=sum(r["grade"] for r in rows),
                 n_nights_rep=len(nights), n_filts_rep=len(filts),
                 rep_nights=";".join(sorted(nights)), rep_filts=";".join(sorted(filts)),
                 replication_pass=int(len(nights) >= 2 or len(filts) >= 2)), rows)
