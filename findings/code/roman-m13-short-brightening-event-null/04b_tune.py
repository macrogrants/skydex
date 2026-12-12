#!/usr/bin/env python
"""Step 4b: tuning aid, CONTROLS AND INJECTIONS ONLY (never reads the real / flr pre-trigger tables).
For every cut of selections E (and F): N-1 table = how many control events and what fraction of the
injected events pass all OTHER cuts, and how many of those this cut removes.  Injections are binned by
trigger S/N and by duration so that a cut that removes strong or long/short events is visible.
Output: work/m13/results/tune_{utc}.txt
"""
import os, sys, json, time
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import importlib
sel = importlib.import_module("04_select")
from common import *
RES = sel.RES
pd.set_option("display.width", 250)
out = open(os.path.join(RES, "tune_%s.txt" % time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())), "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.write(s + "\n")
say("cuts:", json.dumps(sel.CUTS))

def nm1(cuts):
    names = list(cuts); allm = np.ones(len(next(iter(cuts.values()))), bool)
    for v in cuts.values(): allm &= v
    res = {}
    for k in names:
        o = np.ones(len(allm), bool)
        for k2 in names:
            if k2 != k: o &= cuts[k2]
        res[k] = (int(o.sum()), int(allm.sum()))
    return res, allm

# ---------- E
for mode in ("inv", "scr"):
    df, nf = sel.load(mode)
    df = sel.need(df, sel.ECOLS).reset_index(drop=True)
    c = sel.sel_E(df, sel.STRIG[mode]); r, allm = nm1(c)
    say(f"\nE control {mode}: {len(df)} pre-triggers from {nf} sets; pass all: {int(allm.sum())}")
    for k, (o, a_) in r.items(): say(f"   {k:68s} others pass {o:5d}   this cut removes {o - a_:5d}")
inj = sel.load_inj("inj").reset_index(drop=True); inj = sel.need(inj, sel.ECOLS)
inj["t_fit"] = sel.t_of_i(inj)
span = inj.groupby(["det", "date"]).t0_h.transform("max")
c = sel.sel_E(inj, "S_inj", ref="none"); r, allm = nm1(c)
inj["pass"] = allm & (np.abs(inj.t_fit - inj.t0_h) <= np.maximum(0.07, 2 * inj.hwhm.fillna(0) * 0.0228))
inwin = (inj.t0_h > 1.0) & (inj.t0_h < span - 1.0)
say(f"\nPSPL injections: {len(inj)}; quality after injection {int(inj.qual_inj.sum())}; triggered S>=8 {int((inj.S_inj >= 8).sum())}; pass all {int(allm.sum())}; with correct time {int(inj['pass'].sum())}")
trig = inj.S_inj >= sel.CUTS["E"]["S_trig"]
for lab, m in (("all triggered", trig), ("triggered, peak >1 h inside the window, FWHM 0.15-6 h", trig & inwin & (inj.fwhm_h > 0.15) & (inj.fwhm_h < 6))):
    say(f"\n  N-1 on injections [{lab}] n={int(m.sum())}: fraction passing all others / all")
    for k in c:
        o = np.ones(len(inj), bool)
        for k2 in c:
            if k2 != k: o &= c[k2]
        say(f"   {k:68s} {o[m].mean():.3f} -> {allm[m].mean():.3f}   (alone {c[k][m].mean():.3f})")
SB = [8, 12, 20, 40, 100, 1e9]; FW = [0, 0.05, 0.1, 0.2, 0.5, 1, 2, 4, 8, 100]
tab = np.full((len(FW) - 1, len(SB) - 1), np.nan); ntab = np.zeros_like(tab)
for i in range(len(FW) - 1):
    for j in range(len(SB) - 1):
        m = trig & inwin & (inj.fwhm_h >= FW[i]) & (inj.fwhm_h < FW[i + 1]) & (inj.S_inj >= SB[j]) & (inj.S_inj < SB[j + 1])
        ntab[i, j] = m.sum(); tab[i, j] = inj["pass"][m].mean() if m.sum() >= 10 else np.nan
idx = [f"FWHM {FW[i]:g}-{FW[i + 1]:g} h" for i in range(len(FW) - 1)]; cols = [f"S {SB[j]:g}-{SB[j + 1]:g}" for j in range(len(SB) - 1)]
say("\n  pass fraction of triggered in-window PSPL injections (rows FWHM, columns trigger S/N):"); say(pd.DataFrame(tab, idx, cols).round(2).to_string())
say("  n:"); say(pd.DataFrame(ntab.astype(int), idx, cols).to_string())
# which cut kills strong well-sampled events
m = trig & inwin & (inj.fwhm_h > 0.3) & (inj.fwhm_h < 4) & (inj.S_inj > 20) & inj.qual_inj
say(f"\n  strong (S>20), FWHM 0.3-4 h, in-window injections: n={int(m.sum())}, pass {inj['pass'][m].mean():.3f}; failing fraction per cut:")
for k in c: say(f"   {k:68s} {1 - c[k][m].mean():.3f}")
# ---------- D (eclipses through inverted E)
ecl = sel.load_inj("ecl").reset_index(drop=True); ecl = sel.need(ecl, sel.ECOLS)
cD = sel.sel_E(ecl, "S_neg_inj", ref="none"); _, mD = sel.flow(cD)
ecl["pass"] = mD; ecl["dsn"] = ecl.depth_inj / ecl.sig_eff0
say(f"\neclipse injections: {len(ecl)}, with >=1 primary eclipse in window {int((ecl.n_in_primary > 0).sum())}, triggered {int((ecl.S_neg_inj >= 8).sum())}, pass D {int(mD.sum())}")
m = (ecl.S_neg_inj >= 8)
for k in cD: say(f"   {k:68s} alone {cD[k][m].mean():.3f}")
# ---------- F
for mode in ("rev", "fscr"):
    df, nf = sel.load(mode)
    df = sel.need(df, sel.FCOLS).reset_index(drop=True)
    c = sel.sel_F(df, sel.STRIG[mode]); r, allm = nm1(c)
    say(f"\nF control {mode}: {len(df)} pre-triggers from {nf} sets; pass all: {int(allm.sum())}")
    for k, (o, a_) in r.items(): say(f"   {k:68s} others pass {o:5d}   this cut removes {o - a_:5d}")
fl = sel.load_inj("flare")
f2 = fl[[c_ for c_ in fl.columns if not c_.startswith("f_")]].copy()
for c_ in fl.columns:
    if c_.startswith("f_"): f2[c_[2:]] = fl[c_].values
f2 = sel.need(f2.reset_index(drop=True), sel.FCOLS)
cF = sel.sel_F(f2, "S_flr_inj", ref="none"); r, allm = nm1(cF)
tr = f2.S_flr_inj >= sel.CUTS["F"]["S_trig"]
spanf = f2.groupby(["det", "date"]).t1_h.transform("max")
inw = (f2.t1_h > 0.5) & (f2.t1_h < spanf - 1.0)
say(f"\nflare injections: {len(f2)}; triggered {int(tr.sum())}; pass all {int(allm.sum())}")
for lab, m in (("all triggered", tr), ("triggered, in window, tau >= 3 min", tr & inw & (f2.tau_h * 60 >= 3))):
    say(f"\n  N-1 on flare injections [{lab}] n={int(m.sum())}")
    for k in cF:
        o = np.ones(len(f2), bool)
        for k2 in cF:
            if k2 != k: o &= cF[k2]
        say(f"   {k:68s} {o[m].mean():.3f} -> {allm[m].mean():.3f}   (alone {cF[k][m].mean():.3f})")
TB = [0, 2, 4, 8, 15, 30, 60, 200]
tab = np.full((len(TB) - 1, len(SB) - 1), np.nan)
for i in range(len(TB) - 1):
    for j in range(len(SB) - 1):
        m = tr & inw & (f2.tau_h * 60 >= TB[i]) & (f2.tau_h * 60 < TB[i + 1]) & (f2.S_flr_inj >= SB[j]) & (f2.S_flr_inj < SB[j + 1])
        tab[i, j] = allm[m].mean() if m.sum() >= 10 else np.nan
say("\n  pass fraction of triggered in-window flare injections (rows decay e-fold minutes, columns trigger S/N):")
say(pd.DataFrame(tab, [f"tau {TB[i]}-{TB[i + 1]} min" for i in range(len(TB) - 1)], cols).round(2).to_string())
out.close()
