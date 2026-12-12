#!/usr/bin/env python
"""Injection-recovery efficiency and sensitivity from work/exoplanet/results/<ds>_inj_eval.parquet
(written by 06_select.py with the frozen thresholds).

  07_efficiency.py <ds>
Outputs in work/exoplanet/results/: <ds>_eff_depth_dur.csv, <ds>_eff_mag.csv, <ds>_eff_radius_period.csv,
<ds>_depth_bias.csv, <ds>_yield.txt, <ds>_efficiency.png
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from tlib import *

RES = os.path.join(WORK, "results")
TSPAN = {"m13": {0: 17.53, 1: 16.67}, "lmc": {0: 6.88, 1: 21.21}, "s1092": {0: 15.62}}
TP = {"m13": ["m13_ms", "field"], "lmc": ["fg"], "s1092": ["field"]}


def tab(I, by, bins, val="rec"):
    g = I.groupby([pd.cut(I[b], bins[b]) for b in by], observed=False)[val]
    return g.mean().unstack() if len(by) == 2 else g.agg(["mean", "size"])


def main():
    ds = sys.argv[1]
    I = pd.read_parquet(os.path.join(RES, f"{ds}_inj_eval.parquet"))
    thr = json.load(open(os.path.join(RES, f"{ds}_thresholds.json")))
    I = I[I.ok].copy()
    I["T"] = I.date.map(TSPAN[ds])
    I["single"] = I.inj_ntr == 1
    I["snr_pt"] = I.inj_depth / I.sigma0
    I["rp_rj"] = I.inj_k * I.rstar * RSUN_RJ
    I["p_win"] = np.minimum(1.0, I["T"] / (I.inj_P * 24.0))           # a mid-transit falls inside the series
    I["p_tr"] = np.clip((1 + I.inj_k) / a_over_rs(I.inj_P, I.inj_rho), 0, 1)
    out = []
    pr = lambda s: (print(s), out.append(s))
    pr(f"{ds}: {len(I)} injections on stars passing the star-level cuts; thresholds S >= {thr['sthr']}, S_bls >= {thr['bthr']}")
    pd.set_option("display.width", 250)
    bins = dict(inj_depth=[0.001, 0.002, 0.004, 0.008, 0.015, 0.03, 0.06, 0.12], inj_dur=[0, 0.5, 1, 1.5, 2, 3, 4, 8],
                snr_pt=[0, 0.5, 1, 1.5, 2, 3, 5, 10, 1e3], mag=[15.5, 17, 18, 19, 20, 21, 22, 23, 24.5],
                inj_P=[0.12, 0.3, 0.7, 1.5, 3, 6, 12], rp_rj=[0.2, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0, 3.0])
    for pop in TP[ds]:
        Q = I[I.tpop == pop]
        if len(Q) < 200: pr(f"\n[{pop}] too few injections ({len(Q)})"); continue
        pr(f"\n=== population {pop}: {len(Q)} injections ===")
        s = Q[Q.single]
        pr("Single-transit injections (P longer than the remaining series; mid-transit inside the series): recovered fraction")
        pr("rows: injected depth / per-exposure scatter; columns: injected total duration (h)")
        t1 = tab(s, ["snr_pt", "inj_dur"], bins, "se_rec"); pr(t1.round(2).to_string())
        t1.to_csv(os.path.join(RES, f"{ds}_{pop}_eff_snr_dur_single.csv"))
        pr("rows: injected depth; columns: magnitude")
        t2 = tab(s, ["inj_depth", "mag"], bins, "se_rec"); pr(t2.round(2).to_string())
        t2.to_csv(os.path.join(RES, f"{ds}_{pop}_eff_depth_mag_single.csv"))
        pr("box versus limb-darkened (depth/scatter > 3, duration 1-3 h): " +
           ", ".join(f"{'limb-darkened' if k else 'box'} {v:.2f}" for k, v in s[(s.snr_pt > 3) & (s.inj_dur > 1) & (s.inj_dur < 3)].groupby("inj_ld").se_rec.mean().items()))
        pr("which cut loses injected single transits with depth/scatter > 3, duration 1-3 h, matched in time (fraction passing each cut alone):")
        q = s[(s.snr_pt > 3) & (s.inj_dur > 1) & (s.inj_dur < 3)]
        pr(f"  time-matched {q.se_match.mean():.2f}; " + ", ".join(f"{c[5:]} {q[q.se_match][c].mean():.2f}" for c in q.columns if c.startswith("pass_S")))
        m = Q[~Q.single]
        pr("Multi-transit injections (>= 2 mid-transits in the series): recovered by the periodic search / by either search")
        t3 = tab(m, ["snr_pt", "inj_P"], bins, "bls_rec"); pr(t3.round(2).to_string())
        t3b = tab(m, ["snr_pt", "inj_P"], bins, "rec"); pr(t3b.round(2).to_string())
        # depth bias (how much depth the pipeline eats): matched single events, clear of the 8-sigma clip
        q = s[s.se_match & (s.se_dip_S > 6) & (s.snr_pt < 6) & ~s.inj_ld]
        pr("Depth recovered / injected for box-shaped single transits detected at S > 6 (median; detrending + local baseline + box mismatch):")
        db = q.groupby(pd.cut(q.inj_dur, bins["inj_dur"]), observed=False).apply(lambda x: pd.Series(dict(ratio=np.median(x.se_depth / x.inj_depth), n=len(x))))
        pr(db.round(3).to_string()); db.to_csv(os.path.join(RES, f"{ds}_{pop}_depth_bias.csv"))
        if Q.rp_rj.notna().sum() > 500:
            pr("Efficiency versus companion radius (RJ, from each star's radius) and period (d), given a mid-transit inside the series:")
            t4 = tab(Q[Q.rp_rj.notna()], ["rp_rj", "inj_P"], bins, "rec"); pr(t4.round(2).to_string())
            t4.to_csv(os.path.join(RES, f"{ds}_{pop}_eff_radius_period.csv"))
            Q2 = Q[Q.rp_rj.notna()].copy(); Q2["w"] = Q2.rec * Q2.p_win
            pr("... times the probability that a transit falls in the series (per transiting companion, per date):")
            t5 = tab(Q2, ["rp_rj", "inj_P"], bins, "w"); pr(t5.round(3).to_string())
            t5.to_csv(os.path.join(RES, f"{ds}_{pop}_eff_radius_period_window.csv"))
            Q2["w3"] = Q2.w * Q2.p_tr
            pr("... times the geometric transit probability (per companion of random inclination, per date):")
            t6 = tab(Q2, ["rp_rj", "inj_P"], bins, "w3"); pr(t6.round(4).to_string())
            nst = thr["n_star_ok"].get(pop, 0)
            hj = Q2[(Q2.rp_rj >= 0.8) & (Q2.rp_rj < 2.0) & (Q2.inj_P >= 1) & (Q2.inj_P < 10)]
            w = hj.w3.mean(); ew = hj.w3.std() / np.sqrt(len(hj))
            pr(f"Hot-Jupiter yield factor (0.8-2 RJ, P 1-10 d log-uniform): mean detection probability per star-date = {w:.5f} +- {ew:.5f} "
               f"(from {len(hj)} injections); light curves in population = {nst}")
            pr(f"  expected detections = {nst * w:.2f} x (fraction of stars with such a companion / 1.0); e.g. 0.5 percent -> {0.005 * nst * w:.2f}; "
               f"zero detections give a 95 percent upper limit on that fraction of {3.0 / (nst * w) * 100:.2f} percent")
    open(os.path.join(RES, f"{ds}_efficiency.txt"), "w").write("\n".join(str(o) for o in out) + "\n")


if __name__ == "__main__":
    main()
