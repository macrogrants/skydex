#!/usr/bin/env python
"""Step 5 (LMC): searched stars, star-hours and the efficiency of selection E from the catalogue-level
injections (point-lens events added to the raw catalogue fluxes of all three flux types of randomly chosen
quality stars before detrending, then trigger, cut metrics and cuts).

Denominator: injections on stars that pass the star-quality cut E1 before injection (the searched sample).
"Recovered" = passes E and the fitted peak time is consistent with the injected one.
Efficiency against Einstein time uses impact parameters uniform in [0, 1] (the injections are log-uniform in
u0 and are weighted by u0); the rate limit is for events with u0 <= 1.
Outputs (work/lmcshort/results/): star_counts.csv, eff_E_*.csv, eff_E_star_hours.csv, efficiency.txt
"""
import os, sys, glob, json, importlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
sel = importlib.import_module("04_select")
from common import *
RES = sel.RES; C = sel.CUTS
pd.set_option("display.width", 250)
out = open(os.path.join(RES, "efficiency.txt"), "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.write(s + "\n")

DN = {0: "dateA", 1: "dateB"}
TE = np.array([0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 4, 8, 16, 30]); MG = np.array([15.5, 19, 20, 21, 22, 25])
lab = lambda e, unit="": [f"{e[i]:g}-{e[i + 1]:g}{unit}" for i in range(len(e) - 1)]
# ------------------------------------------------------------------ star counts and spans
rows = []
for f in sorted(glob.glob(os.path.join(sel.SEARCH, "*_stars.parquet"))):
    st = pd.read_parquet(f); det, date = st.det.iloc[0], int(st.date.iloc[0])
    ep = pd.read_csv(f.replace("_stars.parquet", "_epochs.csv"))
    q = sel.quality(st, C) & st.qual.values
    dt = np.median(np.diff(ep.t_h.values))
    rows.append(dict(det=det, date=date, n_ref=len(st), n_quality=int(st.qual.sum()), n_searched=int(q.sum()), n_exp=len(ep), n_exp_rejected=int(ep.bad.sum()),
                     span_h=float(ep.t_h.max() - ep.t_h.min() + dt), mag_p01=float(st.mag[q].quantile(0.01)), mag_p50=float(st.mag[q].median()), mag_p99=float(st.mag[q].quantile(0.99)),
                     sig_eff_p50=float(st.sig_eff[q].median())))
SC = pd.DataFrame(rows); SC["star_hours"] = SC.n_searched * SC.span_h
SC.to_csv(os.path.join(RES, "star_counts.csv"), index=False)
NS = SC.set_index(["det", "date"]).n_searched
say(f"sets: {len(SC)}; searched light curves: date A {int(SC[SC.date == 0].n_searched.sum())}, date B {int(SC[SC.date == 1].n_searched.sum())}; "
    f"raw exposure {SC.star_hours.sum():.4g} star-hours ({SC[SC.date == 0].star_hours.sum():.4g} + {SC[SC.date == 1].star_hours.sum():.4g}) = {SC.star_hours.sum() / 8766:.0f} star-years")
say(SC.groupby("date").agg(n_searched=("n_searched", "sum"), span_h=("span_h", "median"), n_exp=("n_exp", "median"), rejected=("n_exp_rejected", "median"), mag_p50=("mag_p50", "median"),
                           sig_eff_p50=("sig_eff_p50", "median")).round(3).to_string())
# ------------------------------------------------------------------ injections
raw = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(sel.SEARCH, "*_inj.parquet")))], ignore_index=True)
inj = sel.need(sel.load_inj("inj").reset_index(drop=True), sel.ECOLS)
inj["searched"] = sel.quality(raw.assign(mag=raw.mag0), C)
cE = sel.sel_E(inj, "S_inj", ref="none"); _, mE = sel.flow(cE)
inj["t_fit"] = sel.t_of_i(inj)
inj["rec"] = mE & (np.abs(inj.t_fit - inj.t0_h) <= np.maximum(0.07, 2 * inj.hwhm.fillna(0) * CADENCE_S / 3600))
inj["exc"] = inj.A0 - 1; inj["peak_snr"] = inj.exc / inj.sig_eff0
g_ = inj[inj.searched].groupby(["det", "date"]).size()
w = np.array([NS.get((d, k), 0) / max(g_.get((d, k), 1), 1) for d, k in zip(inj.det.values, inj.date.values)], "f8")
inj["w_set"] = w / np.mean(w[inj.searched.values])
g0 = inj[inj.searched]
say(f"\nPSPL injections: {len(inj)} on quality stars, {len(g0)} on searched stars; triggered {int((g0.S_inj >= C['E']['S_trig']).sum())}; pass E {int(mE[inj.searched.values].sum())}; "
    f"pass E with the fitted peak time consistent {int(g0.rec.sum())}")


def grid(df, xcol, xe, ycol, ye, pcol, wcol="w_set", nmin=15):
    tab = np.full((len(xe) - 1, len(ye) - 1), np.nan)
    for i in range(len(xe) - 1):
        for j in range(len(ye) - 1):
            b = df[(df[xcol] >= xe[i]) & (df[xcol] < xe[i + 1]) & (df[ycol] >= ye[j]) & (df[ycol] < ye[j + 1])]
            if len(b) >= nmin: tab[i, j] = (b[pcol] * b[wcol]).sum() / max(b[wcol].sum(), 1e-12)
    return tab


FW = np.array([0.03, 0.06, 0.1, 0.17, 0.33, 0.67, 1.33, 2.67, 5.33, 10.7, 60]); SN = np.array([0, 3, 6, 12, 25, 50, 100, 1e9])
for d in (0, 1):
    g = g0[g0.date == d]
    df = pd.DataFrame(grid(g, "fwhm_h", FW, "peak_snr", SN, "rec"), lab(FW, " h"), ["peak/sigma " + x for x in lab(SN)]); df.to_csv(os.path.join(RES, f"eff_E_fwhm_snr_{DN[d]}.csv"))
    say(f"\nSelection E efficiency versus FWHM and peak excess in units of the per-exposure scatter, {DN[d]}:"); say(df.round(2).to_string())
g0 = g0.assign(w_u=g0.u0_inj * (g0.u0_inj <= 1.0) * g0.w_set)
effE = {}
for d in (0, 1):
    g = g0[g0.date == d]
    df = pd.DataFrame(grid(g, "tE_h", TE, "mag0", MG, "rec", "w_u"), lab(TE, " h"), ["F146 " + x for x in lab(MG)])
    bs = [g[(g.tE_h >= TE[i]) & (g.tE_h < TE[i + 1])] for i in range(len(TE) - 1)]
    df["all mags"] = [(b.rec * b.w_u).sum() / max(b.w_u.sum(), 1e-12) for b in bs]
    # binomial error with the effective number of injections
    df["err"] = [np.sqrt(max(p * (1 - p), 1e-6) / max(b.w_u.sum() ** 2 / max((b.w_u ** 2).sum(), 1e-12), 1)) for p, b in zip(df["all mags"], bs)]
    df["n_inj"] = [int((b.u0_inj <= 1).sum()) for b in bs]
    df.to_csv(os.path.join(RES, f"eff_E_tE_mag_{DN[d]}.csv")); effE[d] = df
    say(f"\nSelection E efficiency versus Einstein time and magnitude, impact parameter uniform in [0,1], {DN[d]}:"); say(df.round(3).to_string())
n_obs = 0
fsv = os.path.join(RES, "candidates_final.csv")
rows = []
for i in range(len(TE) - 1):
    r = dict(tE_h=lab(TE)[i]); tot = 0
    for d in (0, 1):
        sc = SC[SC.date == d]; e = effE[d]["all mags"].values[i]
        r[f"eff_{DN[d]}"] = e; r[f"n_stars_{DN[d]}"] = int(sc.n_searched.sum()); tot += e * sc.star_hours.sum()
    r["eff_star_hours"] = tot
    r["rate_per_star_per_yr_95"] = 3.0 / tot * 8766 if tot > 0 else np.nan       # zero events observed: 3.0 expected events excluded at 95 percent
    rows.append(r)
sh = pd.DataFrame(rows); sh.to_csv(os.path.join(RES, "eff_E_star_hours.csv"), index=False)
say("\nEfficiency-weighted star-hours and the event rate (u0 <= 1, per star per year) that gives 3.0 expected detections (95 percent limit for zero events):"); say(sh.round(4).to_string())
out.close()
