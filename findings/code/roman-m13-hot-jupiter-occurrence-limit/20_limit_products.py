#!/usr/bin/env python
"""Tables and plot series for the M13 hot-Jupiter occurrence limit (null-result entry).

  20_limit_products.py <out dir>
From work/exoplanet/results/m13_inj_eval.parquet (injections evaluated with the frozen thresholds) and the
light curves that pass the star-level cuts:
  efficiency_radius_period.csv   recovered fraction given a mid-transit in the series, with binomial errors and counts
  limit_vs_period.csv            star-weighted expected detections per unit occurrence and 95 percent limits per period bin
  shape_dependence.json          efficiency of box against limb-darkened injections and against impact parameter
  plot_series.json               efficiency against period for five radius bins (the entry's plot)
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, glob, importlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from tlib import *
sel = importlib.import_module("06_select")
RES = os.path.join(WORK, "results"); OUT = sys.argv[1]
TSPAN = {0: 17.53, 1: 16.67}
I = pd.read_parquet(os.path.join(RES, "m13_inj_eval.parquet")); I = I[I.ok & (I.tpop == "m13_ms")].copy()
d = sel.load("m13"); ne = {}
for f in glob.glob(os.path.join(WORK, "search", "m13", "*.done")):
    b = os.path.basename(f)[:-5]; ne[(b[:5], int(b[7]))] = json.load(open(f))["ne"]
d = d[sel.star_ok(d, ne) & (d.tpop == "m13_ms")]
I["T"] = I.date.map(TSPAN); I["rp_rj"] = I.inj_k * I.rstar * RSUN_RJ
I["p_win"] = np.minimum(1.0, I["T"] / (I.inj_P * 24.0)); I["p_tr"] = np.clip((1 + I.inj_k) / a_over_rs(I.inj_P, I.inj_rho), 0, 1)
I["p"] = I.rec * I.p_win * I.p_tr
pb = [0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 4.5, 6.0, 8.0, 10.0]; rb = [0.35, 0.5, 0.7, 1.0, 1.4, 2.0]
rows = []
for i in range(len(rb) - 1):
    for j in range(len(pb) - 1):
        q = I[(I.rp_rj >= rb[i]) & (I.rp_rj < rb[i + 1]) & (I.inj_P >= pb[j]) & (I.inj_P < pb[j + 1])]
        n = len(q); e = q.rec.mean() if n else np.nan
        rows.append(dict(r_lo_rj=rb[i], r_hi_rj=rb[i + 1], p_lo_d=pb[j], p_hi_d=pb[j + 1], p_mid_d=round(float(np.sqrt(pb[j] * pb[j + 1])), 3), n_inj=n,
                         efficiency=round(float(e), 4), err=round(float(np.sqrt(max(e * (1 - e), 1e-4) / max(n, 1))), 4),
                         mean_p_window=round(float(q.p_win.mean()), 4), mean_p_transit=round(float(q.p_tr.mean()), 4)))
E1 = pd.DataFrame(rows); E1.to_csv(os.path.join(OUT, "efficiency_radius_period.csv"), index=False)
mb = np.arange(15.0, 25.01, 0.5); nD = d.groupby(["date", pd.cut(d.mag, mb)], observed=False).size()


def Y(q):
    gp = q.groupby(["date", pd.cut(q.mag, mb)], observed=False).p.agg(["mean", "size"])
    m = gp["mean"].reindex(nD.index).where(gp["size"].reindex(nD.index).fillna(0) >= 5, q.p.mean())
    return float((m * nD).sum())


rows = []
for plo, phi in [(pb[j], pb[j + 1]) for j in range(len(pb) - 1)] + [(1, 10), (1, 3), (3, 10), (0.4, 1)]:
    q = I[(I.rp_rj >= 0.8) & (I.rp_rj < 2.0) & (I.inj_P >= plo) & (I.inj_P < phi)]
    y = Y(q); rng = np.random.default_rng(2); ys = [Y(q.iloc[rng.integers(0, len(q), len(q))]) for _ in range(100)]
    rows.append(dict(p_lo_d=plo, p_hi_d=phi, n_inj=len(q), efficiency_given_transit=round(float(q.rec.mean()), 3), mean_p_window=round(float(q.p_win.mean()), 4),
                     mean_p_transit=round(float(q.p_tr.mean()), 4), expected_detections_per_unit_occurrence=round(y, 1), err=round(float(np.std(ys)), 1),
                     limit95_zero_detections_percent=round(300.0 / y, 4), limit95_one_detection_percent=round(474.0 / y, 4)))
L = pd.DataFrame(rows); L.to_csv(os.path.join(OUT, "limit_vs_period.csv"), index=False)
hj = I[(I.rp_rj >= 0.8) & (I.rp_rj < 2.0) & (I.inj_P >= 1) & (I.inj_P < 10)]
sh = dict(n=int(len(hj)), box_efficiency=float(hj[~hj.inj_ld].rec.mean()), limb_darkened_efficiency=float(hj[hj.inj_ld].rec.mean()),
          limb_darkened_by_impact={f"{a:.1f}-{b:.1f}": [float(hj[hj.inj_ld & (hj.inj_b >= a) & (hj.inj_b < b)].rec.mean()), int((hj.inj_ld & (hj.inj_b >= a) & (hj.inj_b < b)).sum())]
                                   for a, b in ((0, 0.3), (0.3, 0.6), (0.6, 0.8), (0.8, 0.9))},
          fraction_of_transiting_orientations_with_b_above_0p9=float(((1 + hj.inj_k - 0.9) / (1 + hj.inj_k)).mean()),
          by_date={str(k): [float(v.rec.mean()), int(len(v))] for k, v in hj.groupby("date")},
          light_curves={str(k): int(v) for k, v in d.groupby("date").size().items()},
          unique_stars_note="light curves, not unique stars; a star seen on both dates counts twice because each date is an independent chance to catch a transit")
json.dump(sh, open(os.path.join(OUT, "shape_dependence.json"), "w"), indent=1)
col = ["#94a3b8", "#60a5fa", "#2563eb", "#f97316", "#dc2626"]; series = []
for i in range(len(rb) - 1):
    g = E1[(E1.r_lo_rj == rb[i])]
    series.append(dict(label=f"{rb[i]:g} to {rb[i + 1]:g} Jupiter radii", color=col[i], style="line+points",
                       points=[[float(r.p_mid_d), float(r.efficiency), float(r.err)] for _, r in g.iterrows() if r.n_inj >= 20]))
json.dump(series, open(os.path.join(OUT, "plot_series.json"), "w"))
pd.set_option("display.width", 250)
print(E1.pivot(index="r_lo_rj", columns="p_lo_d", values="efficiency").round(2).to_string()); print(E1.pivot(index="r_lo_rj", columns="p_lo_d", values="n_inj").to_string())
print(L.to_string()); print(json.dumps(sh, indent=0))
