#!/usr/bin/env python
"""Star-weighted expected number of detections per unit occurrence, from the injection evaluation.

  15_yield.py <ds>
For each target population: injections are weighted so that every (date, 0.5-mag bin) cell carries the number of
light curves that pass the star-level cuts in that cell. The detection probability of one injection is
recovered x P(mid-transit in the series) x geometric transit probability. Radius range 0.8-2 RJ (as injected:
radius ratio drawn by 05_search.py), several period ranges. Also prints the per-exposure scatter versus magnitude.
Output: work/exoplanet/results/<ds>_yield.txt
"""
import os, sys, json, importlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from tlib import *
sel = importlib.import_module("06_select")
RES = os.path.join(WORK, "results")
TSPAN = {"m13": {0: 17.53, 1: 16.67}, "lmc": {0: 6.88, 1: 21.21}, "s1092": {0: 15.62}}
TP = {"m13": ["m13_ms", "field"], "lmc": ["fg"], "s1092": ["field"]}
ds = sys.argv[1]
I = pd.read_parquet(os.path.join(RES, f"{ds}_inj_eval.parquet")); I = I[I.ok].copy()
d = sel.load(ds)
ne = {}
import glob
for f in glob.glob(os.path.join(WORK, "search", ds, "*.done")):
    b = os.path.basename(f)[:-5]; ne[(b[:5], int(b[7]))] = json.load(open(f))["ne"]
d = d[sel.star_ok(d, ne)]
I["T"] = I.date.map(TSPAN[ds]); I["rp_rj"] = I.inj_k * I.rstar * RSUN_RJ
I["p"] = I.rec * np.minimum(1.0, I["T"] / (I.inj_P * 24.0)) * np.clip((1 + I.inj_k) / a_over_rs(I.inj_P, I.inj_rho), 0, 1)
mb = np.arange(15.0, 25.01, 0.5)
out = []
pr = lambda s: (print(s), out.append(s))
for pop in TP[ds]:
    D = d[d.tpop == pop]; Q = I[I.tpop == pop]
    pr(f"=== {ds} {pop}: {len(D)} light curves pass the star-level cuts ({D.groupby('date').size().to_dict()}); {len(Q)} injections")
    g = D.groupby(pd.cut(D.mag, [15.5, 17, 18, 19, 20, 21, 22, 23, 24, 24.5]), observed=True)
    pr("per-exposure scatter (median, percent) and number of light curves by magnitude: " +
       "; ".join(f"{k.left:g}-{k.right:g}: {100 * v.sigma.median():.2f} ({len(v)})" for k, v in g))
    if "rstar" in D:
        pr("  depth of a 1 RJ companion (percent, median) by magnitude: " + "; ".join(f"{k.left:g}-{k.right:g}: {100 * np.nanmedian((1 / (v.rstar * RSUN_RJ)) ** 2):.2f}" for k, v in g))
    nD = D.groupby(["date", pd.cut(D.mag, mb)], observed=False).size()
    for rlo, rhi in ((0.8, 2.0), (0.5, 0.8)):
        for plo, phi in ((1, 10), (1, 3), (3, 10), (0.4, 1), (0.3, 10)):
            q = Q[(Q.rp_rj >= rlo) & (Q.rp_rj < rhi) & (Q.inj_P >= plo) & (Q.inj_P < phi)]
            if len(q) < 30: pr(f"  R {rlo}-{rhi} RJ, P {plo}-{phi} d: too few injections ({len(q)})"); continue
            gp = q.groupby(["date", pd.cut(q.mag, mb)], observed=False).p.agg(["mean", "size"])
            m = gp["mean"].reindex(nD.index); n = gp["size"].reindex(nD.index).fillna(0)
            cov = nD[n >= 5].sum() / max(nD.sum(), 1)
            # cells with fewer than 5 injections take the population mean
            m = m.where(n >= 5, q.p.mean())
            Y = float((m * nD).sum())
            # bootstrap error
            rng = np.random.default_rng(1); ys = []
            for _ in range(200):
                qb = q.iloc[rng.integers(0, len(q), len(q))]
                gb = qb.groupby(["date", pd.cut(qb.mag, mb)], observed=False).p.agg(["mean", "size"])
                mm = gb["mean"].reindex(nD.index).where(gb["size"].reindex(nD.index).fillna(0) >= 5, qb.p.mean())
                ys.append(float((mm * nD).sum()))
            pr(f"  R {rlo}-{rhi} RJ, P {plo}-{phi} d: {len(q)} injections; unweighted mean probability {q.p.mean():.5f}; star-weighted expected detections "
               f"per unit occurrence Y = {Y:.0f} +- {np.std(ys):.0f} (cells with >= 5 injections hold {100 * cov:.0f} percent of the light curves); "
               f"95 percent upper limit on occurrence: {100 * 3.0 / Y:.3f} percent for 0 detections, {100 * 4.74 / Y:.3f} percent for 1")
open(os.path.join(RES, f"{ds}_yield.txt"), "w").write("\n".join(out) + "\n")
