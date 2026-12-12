#!/usr/bin/env python
"""Step 5b: detection efficiency from the injections (injected into the raw fluxes of all flux types of
randomly chosen quality stars before detrending, then passed through trigger, evaluation and cuts).

  PSPL events   -> selection E      efficiency versus FWHM duration and peak excess, and versus Einstein time
                                    and magnitude with u0 uniform in [0,1]
  flares        -> selection F      versus decay e-fold time and peak excess
  sinusoids     -> periodogram      versus period and semi-amplitude, at the PS (single date) threshold and at
                                    the PR (replicated) threshold; PR efficiency = product of the two dates
  eclipses      -> dip list DL, selection D and periodogram, versus depth and duration
Denominator: all injections on stars that pass the star-quality cut E1 BEFORE injection (the searched sample).
Outputs (work/m13/results/): eff_*.csv, efficiency.png, efficiency.txt
"""
import os, sys, json, importlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
sel = importlib.import_module("04_select")
from common import *
RES = sel.RES; C = sel.CUTS
pd.set_option("display.width", 250)
out = open(os.path.join(RES, "efficiency.txt"), "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.write(s + "\n")

def searched0(df):
    """star-quality cut with the pre-injection isolated-outlier fraction"""
    d = df.copy(); d["iso_frac"] = df["iso_frac"] if "iso_frac_inj" not in df else df["iso_frac"]
    return sel.quality(d, C)

_ST = pd.read_parquet(os.path.join(RES, "startable.parquet"))
_NS = _ST[sel.quality(_ST, C) & _ST.qual].groupby(["det", "date"]).size()


def setw(df):
    """Weight of each injection = searched stars of its set / injections on searched stars of that set, so that
    pooled efficiencies are averages over the searched stars (the sets received different numbers of injections)."""
    g = df[df.searched].groupby(["det", "date"]).size()
    w = np.array([_NS.get((d, k), 0) / max(g.get((d, k), 1), 1) for d, k in zip(df.det.values, df.date.values)], "f8")
    return w / np.mean(w[df.searched.values]) if df.searched.any() else w


def grid(df, xcol, xe, ycol, ye, pcol, wcol="w_set", nmin=15):
    tab = np.full((len(xe) - 1, len(ye) - 1), np.nan); n = np.zeros_like(tab, dtype=int)
    for i in range(len(xe) - 1):
        for j in range(len(ye) - 1):
            b = df[(df[xcol] >= xe[i]) & (df[xcol] < xe[i + 1]) & (df[ycol] >= ye[j]) & (df[ycol] < ye[j + 1])]
            n[i, j] = len(b)
            if len(b) >= nmin:
                tab[i, j] = b[pcol].mean() if wcol is None else (b[pcol] * b[wcol]).sum() / max(b[wcol].sum(), 1e-12)
    return tab, n

def lab(e, unit="", f=1.0):
    return [f"{e[i] * f:g}-{e[i + 1] * f:g}{unit}" for i in range(len(e) - 1)]

DN = {0: "date0", 1: "date1"}
# ------------------------------------------------------------------ PSPL -> E
raw = pd.concat([pd.read_parquet(f) for f in sorted(sel.glob.glob(os.path.join(sel.SEARCH, "*_inj.parquet")))], ignore_index=True)
inj = sel.need(sel.load_inj("inj").reset_index(drop=True), sel.ECOLS)
inj["searched"] = sel.quality(raw.assign(mag=raw.mag0), C)
cE = sel.sel_E(inj, "S_inj", ref="none"); _, mE = sel.flow(cE)
inj["t_fit"] = sel.t_of_i(inj)
inj["rec"] = mE & (np.abs(inj.t_fit - inj.t0_h) <= np.maximum(0.07, 2 * inj.hwhm.fillna(0) * CADENCE_S / 3600))
inj["exc"] = inj.A0 - 1
inj["peak_snr"] = inj.exc / inj.sig_eff0
inj["w_set"] = setw(inj)
g0 = inj[inj.searched]
say(f"PSPL injections: {len(inj)} on quality stars, {len(g0)} on searched stars (E1 before injection); triggered {int((g0.S_inj >= C['E']['S_trig']).sum())}; pass E {int(mE[inj.searched.values].sum())}; pass E with the fitted peak time consistent {int(g0.rec.sum())}")
FW = np.array([0.03, 0.06, 0.1, 0.17, 0.33, 0.67, 1.33, 2.67, 5.33, 10.7, 60]); EX = np.array([0.01, 0.03, 0.1, 0.3, 1, 3, 10, 100])
SN = np.array([0, 3, 6, 12, 25, 50, 100, 1e9])
for d in (0, 1):
    g = g0[g0.date == d]
    t, n = grid(g, "fwhm_h", FW, "exc", EX, "rec")
    df = pd.DataFrame(t, lab(FW, " h"), ["A0-1 " + x for x in lab(EX)]); df.to_csv(os.path.join(RES, f"eff_E_fwhm_excess_{DN[d]}.csv"))
    say(f"\nSelection E efficiency versus FWHM and peak excess (fraction of the star's flux), {DN[d]}:"); say(df.round(2).to_string())
    t, n = grid(g, "fwhm_h", FW, "peak_snr", SN, "rec")
    df = pd.DataFrame(t, lab(FW, " h"), ["peak/sigma " + x for x in lab(SN)]); df.to_csv(os.path.join(RES, f"eff_E_fwhm_snr_{DN[d]}.csv"))
    say(f"\nSelection E efficiency versus FWHM and peak excess in units of the per-exposure scatter, {DN[d]}:"); say(df.round(2).to_string())
TE = np.array([0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 4, 8, 16, 30]); MG = np.array([15.5, 17, 19, 21, 23, 25])
g0 = g0.assign(w_u=g0.u0_inj * (g0.u0_inj <= 1.0) * g0.w_set)
effE = {}
for d in (0, 1):
    g = g0[g0.date == d]
    t, n = grid(g, "tE_h", TE, "mag0", MG, "rec", "w_u")
    df = pd.DataFrame(t, lab(TE, " h"), ["F146 " + x for x in lab(MG)])
    df["all mags"] = [(b.rec * b.w_u).sum() / max(b.w_u.sum(), 1e-12) for b in (g[(g.tE_h >= TE[i]) & (g.tE_h < TE[i + 1])] for i in range(len(TE) - 1))]
    df.to_csv(os.path.join(RES, f"eff_E_tE_mag_{DN[d]}.csv")); effE[d] = df
    say(f"\nSelection E efficiency versus Einstein time and magnitude, impact parameter uniform in [0,1], {DN[d]}:"); say(df.round(3).to_string())
# star-hours
st = pd.read_parquet(os.path.join(RES, "startable.parquet")) if os.path.exists(os.path.join(RES, "startable.parquet")) else None
if st is not None:
    q = st[sel.quality(st, C) & st.qual]
    span = {0: 17.53, 1: 16.68}
    rows = []
    for i in range(len(TE) - 1):
        r = dict(tE_h=lab(TE)[i])
        tot = 0
        for d in (0, 1):
            n_ = int((q.date == d).sum()); e = effE[d]["all mags"].values[i]; r[f"eff_{DN[d]}"] = e; r[f"n_stars_{DN[d]}"] = n_; tot += e * n_ * span[d]
        r["eff_star_hours"] = tot
        # rate of events with u0<=1 per star needed for 3 expected detections: N = Gamma * eff_star_hours
        r["rate_per_star_per_yr_for_3_events"] = 3.0 / tot * 8766 if tot > 0 else np.nan
        rows.append(r)
    sh = pd.DataFrame(rows); sh.to_csv(os.path.join(RES, "eff_E_star_hours.csv"), index=False)
    say("\nEfficiency-weighted star-hours and the event rate (u0<=1, per star per year) that would give 3 expected detections:"); say(sh.round(4).to_string())
# ------------------------------------------------------------------ flares -> F
fl = sel.load_inj("flare").reset_index(drop=True)
rawf = pd.concat([pd.read_parquet(f) for f in sorted(sel.glob.glob(os.path.join(sel.SEARCH, "*_flare.parquet")))], ignore_index=True)
f2 = fl[[c for c in fl.columns if not c.startswith("f_")]].copy()
for c in fl.columns:
    if c.startswith("f_"): f2[c[2:]] = fl[c]
f2 = sel.need(f2, sel.FCOLS + sel.ECOLS)
cF = sel.sel_F(f2, "S_flr_inj", ref="none"); _, mF = sel.flow(cF)
f2["searched"] = sel.quality(rawf.assign(mag=rawf.mag0), C)
ep_cache = {}
def t_of(df, col):
    o = np.full(len(df), np.nan)
    for (det, date), g in df.groupby(["det", "date"]):
        if (det, date) not in ep_cache: ep_cache[(det, date)] = pd.read_csv(os.path.join(sel.SEARCH, f"{det}_d{date}_epochs.csv")).t_h.values
        t = ep_cache[(det, date)]; o[df.index.get_indexer(g.index)] = np.interp(g[col].values, np.arange(len(t)), t)
    return o
f2["t_fit"] = t_of(f2, "fl_i1")
f2["rec"] = mF & (np.abs(f2.t_fit - f2.t1_h) <= np.maximum(0.1, 1.0 * f2.tau_h))
f2["tau_min"] = f2.tau_h * 60; f2["w_set"] = setw(f2)
_, mEf = sel.flow(sel.sel_E(sel.need(fl.copy(), sel.ECOLS), "S_inj", ref="none")); f2["passE"] = mEf
gf = f2[f2.searched]
say(f"\nflare injections: {len(f2)}, on searched stars {len(gf)}, triggered {int((gf.S_flr_inj >= C['F']['S_trig']).sum())}, pass F {int(gf.rec.sum())}; of the same injections {int(gf.passE.sum())} pass selection E")
TA = np.array([1, 2, 4, 8, 15, 30, 60, 180]); AM = np.array([0.01, 0.03, 0.1, 0.3, 1, 3, 10.01])
for d in (0, 1):
    g = gf[gf.date == d]
    t, n = grid(g, "tau_min", TA, "amp_inj", AM, "rec")
    df = pd.DataFrame(t, lab(TA, " min"), ["peak " + x for x in lab(AM)]); df.to_csv(os.path.join(RES, f"eff_F_tau_amp_{DN[d]}.csv"))
    say(f"\nSelection F efficiency versus decay e-fold time and peak excess (fraction of the star's flux), {DN[d]}:"); say(df.round(2).to_string())
    g = g.assign(peak_snr=g.amp_inj / g.sig_eff0)
    t, n = grid(g, "tau_min", TA, "peak_snr", SN, "rec")
    df = pd.DataFrame(t, lab(TA, " min"), ["peak/sigma " + x for x in lab(SN)]); df.to_csv(os.path.join(RES, f"eff_F_tau_snr_{DN[d]}.csv"))
    say(f"\nSelection F efficiency versus decay time and peak excess in units of the per-exposure scatter, {DN[d]}:"); say(df.round(2).to_string())
# ------------------------------------------------------------------ sinusoids -> periodogram
sn = pd.concat([pd.read_parquet(f) for f in sorted(sel.glob.glob(os.path.join(sel.SEARCH, "*_sin.parquet")))], ignore_index=True)
V = C["V"]
sn["searched"] = sel.quality(sn.assign(mag=sn.mag0, iso_frac=sn.iso_frac, has_sec=sn.has_sec), dict(C, iso_frac_max=V["iso_frac_max"]))
f_inj = 24.0 / sn.per_h
thr_pr = None
ftab = os.path.join(RES, "var_PR_threshold.csv")
if os.path.exists(ftab):
    tt = pd.read_csv(ftab); thr_pr = {}
    for band, (flo, fhi) in V["PR"]["bands"].items():
        g_ = tt[(tt.band == band)]
        thr_pr[band] = float(g_[g_.chosen].p_thr.iloc[0]) if g_.chosen.any() else float(g_.p_thr.max())
def lsrec(df, thr, tol):
    """thr: array of per-row thresholds"""
    ok = np.zeros(len(df), bool)
    for k in (1, 2, 3):
        ok |= ((df[f"ls_f{k}_inj"] - 24.0 / df.per_h).abs() <= tol).values & (df[f"ls_p{k}_inj"].values >= thr)
    return ok
thr_ps = np.where(f_inj >= V["PS"]["f_split_cpd"], V["PS"]["p_single"], V["PS"]["p_single_low"])
sn["rec_PS"] = lsrec(sn, thr_ps, V["PR"]["f_tol_cpd"]) & (f_inj >= V["PS"]["f_min_cpd"]).values
if thr_pr is not None:
    thr_row = np.full(len(sn), np.inf)
    for band, (flo, fhi) in V["PR"]["bands"].items(): thr_row[(f_inj >= flo) & (f_inj < fhi)] = thr_pr[band]
    sn["rec_PRdate"] = lsrec(sn, thr_row, V["PR"]["f_tol_cpd"])
sn["amp_snr"] = sn.amp_inj / sn.sig_eff0; sn["w_set"] = setw(sn)
gs = sn[sn.searched]
PE = np.array([5 / 60, 10 / 60, 0.33, 0.67, 1.33, 2.67, 5.33, 10.7, 24.01]); AS = np.array([0.001, 0.003, 0.01, 0.03, 0.1, 0.301]); AR = np.array([0, 0.1, 0.2, 0.4, 0.8, 1.6, 1e9])
say(f"\nsinusoid injections: {len(sn)}, on searched stars {len(gs)}; PS thresholds {V['PS']['p_single']} (f >= {V['PS']['f_split_cpd']} c/d) / {V['PS']['p_single_low']}; PR thresholds per band {thr_pr}")
tabs = {}
for d in (0, 1):
    g = gs[gs.date == d]
    for col in ["rec_PS"] + (["rec_PRdate"] if thr_pr is not None else []):
        t, n = grid(g, "per_h", PE, "amp_inj", AS, col)
        df = pd.DataFrame(t, lab(PE, " h"), ["semi-amp " + x for x in lab(AS)]); df.to_csv(os.path.join(RES, f"eff_{col}_period_amp_{DN[d]}.csv"))
        say(f"\nPeriodogram recovery ({col}) versus period and semi-amplitude (fraction of flux), {DN[d]}:"); say(df.round(2).to_string())
        t, n = grid(g, "per_h", PE, "amp_snr", AR, col)
        df = pd.DataFrame(t, lab(PE, " h"), ["amp/sigma " + x for x in lab(AR)]); df.to_csv(os.path.join(RES, f"eff_{col}_period_snr_{DN[d]}.csv")); tabs[(col, d)] = df
        say(f"\nPeriodogram recovery ({col}) versus period and semi-amplitude in units of the per-exposure scatter, {DN[d]}:"); say(df.round(2).to_string())
if thr_pr is not None:
    pr = tabs[("rec_PRdate", 0)] * tabs[("rec_PRdate", 1)]
    pr.to_csv(os.path.join(RES, "eff_PR_product_period_snr.csv"))
    say("\nPR (replicated on both dates) efficiency = product of the two per-date tables, for the same amp/sigma on both dates:"); say(pr.round(2).to_string())
# ------------------------------------------------------------------ eclipses -> DL, D, periodogram
ec = sel.need(sel.load_inj("ecl").reset_index(drop=True), sel.ECOLS)
rawe = pd.concat([pd.read_parquet(f) for f in sorted(sel.glob.glob(os.path.join(sel.SEARCH, "*_ecl.parquet")))], ignore_index=True)
ec["searched"] = sel.quality(rawe.assign(mag=rawe.mag0), C)
_, mD = sel.flow(sel.sel_E(ec, "S_neg_inj", ref="none")); _, mDL = sel.flow(sel.sel_DL(ec, "S_neg_inj"))
ec["rec_D"] = mD; ec["rec_DL"] = mDL
fe = 24.0 / ec.per_h; okls = np.zeros(len(ec), bool)
for k in (1, 2, 3):
    for h in (1, 2, 3, 4):            # eclipses put power in harmonics of the orbital frequency
        okls |= ((ec[f"ls_f{k}_inj"] - h * fe).abs() <= V["PR"]["f_tol_cpd"]) & (ec[f"ls_p{k}_inj"] >= V["PS"]["p_single"])
ec["rec_LS"] = okls; ec["rec_any"] = ec.rec_DL | ec.rec_LS; ec["w_set"] = setw(ec)
ge = ec[ec.searched & (ec.n_in_primary >= 3)]
say(f"\neclipse injections: {len(ec)}, on searched stars with >= 3 exposures in a primary eclipse {len(ge)}: pass D {int(ge.rec_D.sum())}, DL {int(ge.rec_DL.sum())}, periodogram {int(ge.rec_LS.sum())}, DL or periodogram {int(ge.rec_any.sum())}")
DE = np.array([0.01, 0.03, 0.1, 0.2, 0.4, 0.601]); DU = np.array([0.2, 0.5, 1, 2, 4.01])
ge = ge.assign(depth_snr=ge.depth_inj / ge.sig_eff0)
for d in (0, 1):
    g = ge[ge.date == d]
    for col in ("rec_DL", "rec_any"):
        t, n = grid(g, "dur_h", DU, "depth_inj", DE, col)
        df = pd.DataFrame(t, lab(DU, " h"), ["depth " + x for x in lab(DE)]); df.to_csv(os.path.join(RES, f"eff_ecl_{col}_{DN[d]}.csv"))
        say(f"\nEclipse recovery ({col}) versus eclipse duration and depth (fraction of flux), {DN[d]}:"); say(df.round(2).to_string())
    t, n = grid(g, "dur_h", DU, "depth_snr", SN, "rec_any")
    df = pd.DataFrame(t, lab(DU, " h"), ["depth/sigma " + x for x in lab(SN)]); df.to_csv(os.path.join(RES, f"eff_ecl_any_snr_{DN[d]}.csv"))
    say(f"\nEclipse recovery (DL or periodogram) versus duration and depth in units of the per-exposure scatter, {DN[d]}:"); say(df.round(2).to_string())
# ------------------------------------------------------------------ figure
try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(16, 4.4))
    ramp = ["#b9d7f8", "#86b9f2", "#4d97e8", "#257de0", "#1a5aa8", "#0f3a70", "#081f3d"]
    for ax, (df_, xe, col, ye, ttl, xl, yl) in zip(axs, ((g0, FW, "peak_snr", SN, "symmetric (point-lens) events, selection E", "FWHM duration (hours)", "peak / per-exposure scatter"),
                                                        (gf.assign(peak_snr=gf.amp_inj / gf.sig_eff0), TA, "peak_snr", SN, "flares, selection F", "decay e-fold time (minutes)", "peak / per-exposure scatter"),
                                                        (gs, PE, "amp_snr", AR, "sinusoids, single-date periodogram (PS)", "period (hours)", "semi-amplitude / per-exposure scatter"))):
        xcol = {"E": "fwhm_h", "F": "tau_min", "P": "per_h"}["E" if "point" in ttl else ("F" if "flares" in ttl else "P")]
        pcol = "rec" if "rec" in df_ else "rec_PS"
        t, n = grid(df_, xcol, xe, col, ye, pcol)
        xc = np.sqrt(xe[:-1] * xe[1:])
        for j in range(len(ye) - 1):
            ax.plot(xc, t[:, j], "o-", ms=3, lw=1.4, color=ramp[min(j, len(ramp) - 1)], label=f"{ye[j]:g}-{ye[j + 1]:g}" if ye[j + 1] < 1e8 else f">{ye[j]:g}")
        ax.set_xscale("log"); ax.set_ylim(-0.03, 1.03); ax.set_xlabel(xl); ax.set_title(ttl + " (both dates)", fontsize=10); ax.grid(alpha=0.3)
        ax.legend(fontsize=7, title=yl, title_fontsize=7)
    axs[0].set_ylabel("fraction of injected events recovered")
    fig.tight_layout(); fig.savefig(os.path.join(RES, "efficiency.png"), dpi=110)
except Exception as ex:
    say("figure failed:", repr(ex))
out.close()
