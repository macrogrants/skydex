#!/usr/bin/env python
"""Positive controls: known eclipsing binaries and variables recovered blind by the transit search.

  10_known.py lmc     OGLE-IV eclipsing binaries: eclipses predicted from the OGLE ephemerides inside the Roman
                      series versus single-event dips found (no OGLE information is used by the search)
  10_known.py m13     known variables of the M13 field (list compiled by the M13 agent, read-only)
  10_known.py s1092   the ten candidates of the Skydex entry roman-1092-stare-variables and its catalogue
Outputs: work/exoplanet/results/<ds>_known.csv, <ds>_known.txt
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from tlib import *
import importlib
sel = importlib.import_module("06_select")
tg4 = importlib.import_module("04_targets")
RES = os.path.join(WORK, "results")


def hjd_minus_mjd_utc():
    return 2400000.5      # heliocentric correction (< 8.3 min) neglected: eclipses last hours; stated in the report


def lmc():
    d = sel.load("lmc")
    thr = json.load(open(os.path.join(RES, "lmc_thresholds.json")))
    ecl = pd.read_csv(os.path.join(ROOT, "work", "lmc", "ext", "ogle", "ecl_ecl.dat"), sep=r"\s+", header=None, usecols=range(7),
                      names=["ogle_ecl", "I", "V", "P", "T0", "d1", "d2"], dtype=str)
    for c in ("I", "V", "P", "T0", "d1", "d2"): ecl[c] = pd.to_numeric(ecl[c], errors="coerce")
    ecl = ecl[np.isfinite(ecl.P) & np.isfinite(ecl.T0)]
    idn = pd.read_csv(os.path.join(ROOT, "work", "lmc", "ext", "ogle", "ecl_ident.dat"), sep=r"\s+", header=None, usecols=[0, 1], names=["ogle_ecl", "sub"], dtype=str)
    ecl = ecl.merge(idn, on="ogle_ecl", how="left")
    k = d[(d.ogle_ecl.fillna("") != "")].merge(ecl, on="ogle_ecl", how="inner")
    out = []
    rows = []
    for date in (0, 1):
        kk = k[k.date == date]
        if not len(kk): continue
        z = np.load(sorted(__import__("glob").glob(os.path.join(WORK, "search", "lmc", f"*_d{date}_sys.npz")))[0])
        mjd = z["mjd"]; t = z["t"]; T = t.max()
        jd0 = mjd.min() + hjd_minus_mjd_utc()
        for _, r in kk.iterrows():
            best = None
            for which, off, dep in (("primary", 0.0, r.d1), ("secondary", 0.5, r.d2)):
                n0 = np.ceil((jd0 - r.T0) / r.P - off); tm = (r.T0 + (n0 + off) * r.P - jd0) * 24.0
                while tm < T:
                    # predicted minimum well inside the series (the search needs both flanks: 2.2 h margin)
                    if 2.2 < tm < T - 2.2:
                        rows.append(dict(ogle=r.ogle_ecl, sub=r["sub"], det=r.det, date=date, sid=r.sid, mag=r.mag, I=r.I, P=r.P, which=which, depth_I=dep,
                                         t_pred=tm, se_S=r.se_dip_S, se_t0=r.se_dip_t0, se_D=r.se_dip_D, se_depth=r.se_dip_dip * r.sigma, se_S2=r.se_dip2_S,
                                         se_t02=r.se_dip2_t0, bls_S=r.bls_dip_S, bls_P=r.bls_dip_P / 24.0))
                    tm += r.P * 24.0
    E = pd.DataFrame(rows)
    tol = np.maximum(1.0, 0.04 * E.P * 24.0)
    E["found"] = ((E.se_S >= thr["sthr"]) & (np.abs(E.se_t0 - E.t_pred) < tol)) | ((E.se_S2 >= thr["sthr"]) & (np.abs(E.se_t02 - E.t_pred) < tol))
    E["found7"] = ((E.se_S >= 7) & (np.abs(E.se_t0 - E.t_pred) < tol)) | ((E.se_S2 >= 7) & (np.abs(E.se_t02 - E.t_pred) < tol))
    E.to_csv(os.path.join(RES, "lmc_known.csv"), index=False)
    pr = lambda s: (print(s), out.append(s))
    pr(f"OGLE-IV eclipsing binaries matched to searched LMC light curves: {k.ogle_ecl.nunique()} systems ({len(k)} light curves on two dates)")
    pr(f"eclipses predicted (OGLE period and epoch; heliocentric correction neglected) at least 2.2 h inside a Roman series: {len(E)} "
       f"({E.ogle.nunique()} systems); single-event threshold S >= {thr['sthr']}")
    for sub in ("NC", "C"):
        for lo, hi in ((0, 0.05), (0.05, 0.1), (0.1, 0.2), (0.2, 0.5), (0.5, 9)):
            q = E[(E["sub"] == sub) & (E.depth_I >= lo) & (E.depth_I < hi)]
            if len(q): pr(f"  {sub:3s} OGLE I-band depth {lo}-{hi} mag: predicted {len(q):4d}, dip found at the predicted time {int(q.found.sum()):4d} ({q.found.mean():.2f}); at S >= 7: {q.found7.mean():.2f}")
    # period recovery by BLS for short-period systems
    kk = k[(k.P < 0.8) & (k.date == 1)]
    pr_ = kk.bls_dip_P / 24.0 / kk.P
    okp = (np.abs(pr_ - 1) < 0.03) | (np.abs(pr_ - 0.5) < 0.015) | (np.abs(pr_ - 2) < 0.06)
    pr(f"OGLE systems with P < 0.8 d on date 1: {len(kk)}; periodic search S >= {thr['bthr']}: {int((kk.bls_dip_S >= thr['bthr']).sum())}; "
       f"BLS period equal to the OGLE period, half or twice it: {int((okp & (kk.bls_dip_S >= thr['bthr'])).sum())}")
    open(os.path.join(RES, "lmc_known.txt"), "w").write("\n".join(out) + "\n")


def generic(ds, K, name_col="name"):
    d = sel.load(ds)
    thr = json.load(open(os.path.join(RES, f"{ds}_thresholds.json")))
    ra0, dec0 = d.ra.median(), d.dec.median()
    j, sep = tg4.match(K.ra.values, K.dec.values, d.ra.values, d.dec.values, ra0, dec0, 0.6)
    rows = []
    for i in range(len(K)):
        # a star may have light curves on two dates / detectors: take all within 0.6 arcsec
        dd = np.hypot(*(tg4.tangent(d.ra.values, d.dec.values, K.ra.values[i], K.dec.values[i]).T))
        for q in np.flatnonzero(dd < 0.6):
            r = d.iloc[q]
            rows.append(dict(known=K[name_col].values[i], src=K.src.values[i] if "src" in K else "", type=K.type.values[i] if "type" in K else "",
                             period_d=K.period_d.values[i] if "period_d" in K else np.nan, det=r.det, date=r.date, sid=r.sid, sep=dd[q], mag=r.mag,
                             sigma=r.sigma, se_dip_S=r.se_dip_S, se_dip_t0=r.se_dip_t0, se_dip_D=r.se_dip_D, se_depth=r.se_dip_dip * r.sigma, se_pos_S=r.se_pos_S,
                             se_rn=r.se_dip_rn, bls_dip_S=r.bls_dip_S, bls_dip_P_d=r.bls_dip_P / 24.0, bls_pos_S=r.bls_pos_S, bls_pos_P_d=r.bls_pos_P / 24.0,
                             bls_ntr_sig=r.bls_dip_ntr_sig, bls_oddeven=r.bls_dip_oddeven, bls_S_sec=r.bls_dip_S_sec))
    E = pd.DataFrame(rows)
    E["flag_dip"] = E.se_dip_S >= thr["sthr"]; E["flag_bls"] = E.bls_dip_S >= thr["bthr"]
    E["flag_any"] = (np.maximum(E.se_dip_S, E.se_pos_S) >= thr["sthr"]) | (np.maximum(E.bls_dip_S, E.bls_pos_S) >= thr["bthr"])
    pr_ = E.bls_dip_P_d / E.period_d
    E["period_ok"] = (np.abs(pr_ - 1) < 0.03) | (np.abs(pr_ - 0.5) < 0.015) | (np.abs(pr_ - 2) < 0.06)
    E.to_csv(os.path.join(RES, f"{ds}_known.csv"), index=False)
    out = []
    pr = lambda s: (print(s), out.append(s))
    pr(f"{ds}: {len(K)} known objects in the list; {E.known.nunique() if len(E) else 0} have a searched light curve within 0.6 arcsec ({len(E)} light curves)")
    if len(E):
        g = E.groupby("type").agg(n=("known", "nunique"), lc=("known", "size"), any_signal=("flag_any", "mean"), dip=("flag_dip", "mean"), periodic_dip=("flag_bls", "mean"),
                                  period_ok=("period_ok", "mean"))
        pr(g.round(2).to_string())
    open(os.path.join(RES, f"{ds}_known.txt"), "w").write("\n".join(out) + "\n")
    return E


def m13():
    K = pd.read_csv(os.path.join(ROOT, "work", "m13", "ext", "known_all.csv"))
    K["type"] = K.type.fillna("?").astype(str)
    generic("m13", K)


def s1092():
    K = pd.read_csv(os.path.join(ROOT, "skydex_repo", "findings", "code", "roman-1092-stare-variables", "catalog.csv"))
    K = K.rename(columns={"ra_deg": "ra", "dec_deg": "dec", "designation": "name"})
    K["src"] = "skydex roman-1092-stare-variables"
    E = generic("s1092", K)
    if len(E):
        m = E.merge(K[["name", "star", "amp_or_depth_pct", "T14_h", "F184_AB_mean", "epoch_min_bjd_tdb"]], left_on="known", right_on="name")
        print(m[["star", "type", "period_d", "amp_or_depth_pct", "T14_h", "mag", "se_dip_S", "se_depth", "se_dip_D", "se_dip_t0", "bls_dip_S", "bls_dip_P_d", "bls_pos_S"]].round(3).to_string())
        m.to_csv(os.path.join(RES, "s1092_known.csv"), index=False)


if __name__ == "__main__":
    {"lmc": lmc, "m13": m13, "s1092": s1092}[sys.argv[1]]()
