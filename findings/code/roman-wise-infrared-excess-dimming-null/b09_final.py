#!/usr/bin/env python
"""Channel B step 9: final tables.  Applies classification step V7 (Amendment 1 of the cuts file) to flagged dips of
the real, inverted and scrambled samples and to the injections; star counts and star-hours; sensitivity tables.
  b09_final.py [lmc|m13]
Outputs (results[_m13]/): final_cutflow.csv, final_flagged_{real,inv,scr}.csv, final_eff.csv, final_summary.txt
"""
import os, sys, glob, json, re
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FIELD = "m13" if "m13" in sys.argv[1:] else "lmc"; SFX = "" if FIELD == "lmc" else "_m13"
SR = os.path.join(ROOT, "work", "dyson", "chanB", "search" + SFX); RES = os.path.join(ROOT, "work", "dyson", "chanB", "results" + SFX)
CAD_H = (1.9466 if FIELD == "lmc" else 1.3677) / 60
NE = {0: 216, 1: 648} if FIELD == "lmc" else {0: 720, 1: 728}
SIG_RATIO_MAX = 2.0; LS_POWER_MAX = 0.5
PULS = re.compile(r"^(rrlyr|rrl|rr|cep|acep|t2cep|dsct|ds|lpv|lp|dcep|cc|cw|sr|mira|mi|pu|wv|m$|l$)", re.I)   # prefixes of the type string of each matched catalogue row (pulsating classes)
out = open(os.path.join(RES, "final_summary.txt"), "w")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.write(s + "\n")


# ---- sigma(mag) reference per set, star counts
sigref = {}; counts = []
for f in sorted(glob.glob(os.path.join(SR, "*_stars.parquet"))):
    s = pd.read_parquet(f); det, date = s.det.iloc[0], int(s.date.iloc[0])
    q = s[s.qual & np.isfinite(s.mag) & np.isfinite(s.sigma)]
    bins = np.arange(15.0, 24.01, 0.25); k = np.digitize(q.mag, bins)
    med = q.groupby(k).sigma.median(); cen = bins[np.clip(med.index.values - 1, 0, len(bins) - 1)] + 0.125
    ok = q.groupby(k).size().values >= 20
    sigref[(det, date)] = (cen[ok], med.values[ok])
    d0 = q[(q.mag >= 16.0) & (q.sat_frac <= 0.1) & (q.x > 20) & (q.x < 4068) & (q.y > 20) & (q.y < 4068)]
    ep = pd.read_csv(os.path.join(SR, f"{det}_d{date}_epochs.csv")); span = ep.t_h.max() - ep.t_h.min() + CAD_H
    counts.append(dict(det=det, date=date, n_ref=len(s), n_quality=len(q), n_searched=len(d0), span_h=span, star_hours=len(d0) * span,
                       mag_p05=d0.mag.quantile(.05), mag_p50=d0.mag.median(), mag_p95=d0.mag.quantile(.95), sigma_p50=d0.sigma.median()))
counts = pd.DataFrame(counts); counts.to_csv(os.path.join(RES, "final_star_counts.csv"), index=False)
P(f"FIELD {FIELD}: sets {len(counts)}")
for date, g in counts.groupby("date"):
    P(f"  date {'AB'[date]}: light curves searched (D0) {int(g.n_searched.sum())}, span {g.span_h.iloc[0]:.2f} h, star-hours {g.star_hours.sum():.3e}, "
      f"F146 5/50/95% {g.mag_p05.mean():.2f}/{g.mag_p50.mean():.2f}/{g.mag_p95.mean():.2f}, median per-point sigma {g.sigma_p50.mean():.4f}")


def sig_ratio(df, sigcol="sigma"):
    r = np.full(len(df), np.nan)
    for (det, date), g in df.groupby(["det", "date"]):
        if (det, int(date)) not in sigref: continue
        c, m = sigref[(det, int(date))]
        r[df.index.get_indexer(g.index)] = g[sigcol].values / np.interp(g.mag.values, c, m)
    return r


_lc = {}


def ls_out(row, sign=1):
    from astropy.timeseries import LombScargle
    key = (row.det, int(row.date))
    if key not in _lc: _lc[key] = dict(np.load(os.path.join(SR, f"{row.det}_d{int(row.date)}_lc.npz")))
    L = _lc[key]; j = np.where(L["sid"] == row.sid)[0]
    if not len(j) or not np.isfinite(row.t1): return np.nan, np.nan
    y = sign * L["r"][j[0]].astype("f8"); i = np.arange(len(y)); t = i * CAD_H
    m = np.isfinite(y) & ((i < row.t1 - 2) | (i > row.t4 + 2))
    if m.sum() < 50: return np.nan, np.nan
    f = np.linspace(1 / 20.0, 1 / 0.5, 3000); p = LombScargle(t[m], y[m]).power(f); k = int(np.argmax(p))
    return float(p[k]), float(1 / f[k])


ext = None
if FIELD == "lmc":
    ext = pd.read_parquet(os.path.join(ROOT, "work", "lmcvar", "ext", "ext_all.parquet"))
rows = {}
for mode in ("real", "inv", "scr"):
    f = os.path.join(RES, f"evaluated_{mode}.parquet")
    if not os.path.exists(f): continue
    df = pd.read_parquet(f).reset_index(drop=True)
    df["sig_ratio"] = sig_ratio(df)
    fl = df[df.pass_noD9 & (df.A1b | df.A2 | df.A3)].copy()
    lsp = [ls_out(r, 1 if mode == "real" else -1) if mode != "scr" else (np.nan, np.nan) for r in fl.itertuples()]
    fl["ls_power_out"] = [x[0] for x in lsp]; fl["ls_P_h_out"] = [x[1] for x in lsp]
    known = []; puls = []
    for r in fl.itertuples():
        if ext is None or mode != "real": known.append(""); puls.append(False); continue
        sep = np.hypot((ext.ra.values - r.ra) * np.cos(np.radians(r.dec)), ext.dec.values - r.dec) * 3600; k = np.where(sep < 1.5)[0]
        known.append("; ".join(f"{ext.cat[i]}:{ext.name[i]} [{ext.vtype[i]}] P={ext.period[i]}" for i in k[np.argsort(sep[k])][:5]))
        puls.append(any(bool(PULS.search(str(ext.vtype[i]))) for i in k))
    fl["known"] = known
    if FIELD == "lmc" and mode == "real":      # positional OGLE match of the LMC search (0.3 arcsec, by detector/date/star id)
        om = pd.read_csv(os.path.join(ROOT, "work", "lmc", "results", "ogle_match.csv"))[["det", "date", "sid", "ogle_id", "cls", "subtype", "period"]]
        fl = fl.merge(om.drop_duplicates(["det", "date", "sid"]), on=["det", "date", "sid"], how="left")
        puls = [p_ or (isinstance(c_, str) and c_ != "ecl") for p_, c_ in zip(puls, fl.cls)]
        fl["known"] = [k if not isinstance(o, str) else f"OGLE4match:{o} [{c_}/{st}] P={pp}; " + k for k, o, c_, st, pp in zip(fl.known, fl.ogle_id, fl.cls, fl.subtype, fl.period)]
    fl["V7_i"] = fl.sig_ratio > SIG_RATIO_MAX; fl["V7_ii"] = fl.ls_power_out >= LS_POWER_MAX
    fl["V7_iii"] = puls
    fl["V7_variable"] = fl.V7_i | fl.V7_ii | fl.V7_iii
    fl["candidate"] = fl.pass_main & (fl.A1b | fl.A2) & ~fl.V7_variable
    keep = ["det", "date", "sid", "ra", "dec", "mag", "sigma", "sig_ratio", "S_box", "depth_frac", "e_depth_frac", "T14_h", "d_in", "d_flat", "d_eg", "t1", "t4", "fast_side",
            "dchi2", "dchi2_asym", "edge_ratio", "dchi2_box_a", "dchi2_box_b", "fmin_b", "f_in", "f_eg", "flat_frac", "ap_ratio", "cdx", "cdy", "nn", "drift_pix",
            "A1a", "A1b", "A1b_only", "A2", "A3", "pass_main", "pass_noD9", "ls_power_out", "ls_P_h_out", "V7_i", "V7_ii", "V7_iii", "V7_variable", "candidate", "known"]
    fl[[c for c in keep if c in fl]].sort_values(["candidate", "dchi2"], ascending=False).to_csv(os.path.join(RES, f"final_flagged_{mode}.csv"), index=False)
    for date in (0, 1):
        for variant in ("main", "noD9"):
            g = fl[(fl.date == date) & fl["pass_" + variant]]; an = g[g.A1b | g.A2]
            rows.setdefault((variant, "clean dips (D0-D9)" if variant == "main" else "clean dips (D0-D8)"), {})[(mode, "AB"[date])] = int((df["pass_" + variant] & (df.date == date)).sum())
            rows.setdefault((variant, "flagged A1b or A2"), {})[(mode, "AB"[date])] = len(an)
            rows.setdefault((variant, "  of which fast ingress (A2)"), {})[(mode, "AB"[date])] = int((an.A2 & (an.fast_side == "in")).sum())
            rows.setdefault((variant, "  of which fast egress (A2)"), {})[(mode, "AB"[date])] = int((an.A2 & (an.fast_side == "eg")).sum())
            rows.setdefault((variant, "  of which A1b only (boxy, symmetric)"), {})[(mode, "AB"[date])] = int(an.A1b_only.sum())
            rows.setdefault((variant, "V7 (i) sigma ratio > 2"), {})[(mode, "AB"[date])] = int(an.V7_i.sum())
            rows.setdefault((variant, "V7 (ii) periodic out of dip"), {})[(mode, "AB"[date])] = int(an.V7_ii.sum())
            rows.setdefault((variant, "V7 (iii) catalogued pulsator"), {})[(mode, "AB"[date])] = int(an.V7_iii.sum())
            rows.setdefault((variant, "flagged and not V7-variable"), {})[(mode, "AB"[date])] = int((~an.V7_variable).sum())
            rows.setdefault((variant, "A3 flag (deep flat single dip, not a cut)"), {})[(mode, "AB"[date])] = int(g.A3.sum())
cf = pd.DataFrame(rows).T
cf = cf.reindex(columns=[(m, d) for m in ("real", "inv", "scr") for d in "AB"]).fillna(0).astype(int)
cf.to_csv(os.path.join(RES, "final_cutflow.csv"))
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200); pd.set_option("display.max_columns", 40)
P("\nflag flow after the pre-registered cuts (columns: sample, date):"); P(cf.to_string())
# ---- injections after V7(i)
f = os.path.join(RES, "injections_all.parquet")
if os.path.exists(f):
    inj = pd.read_parquet(f).reset_index(drop=True)
    inj["sig_ratio0"] = sig_ratio(inj, "sigma0")
    inj["v7"] = inj.sig_ratio0 > SIG_RATIO_MAX
    inj["det_final"] = inj.pass_main & (inj.A1b | inj.A2) & ~inj.v7
    inj["clean_final"] = inj.pass_main
    inj["contained"] = (inj.tc_inj - 0.5 * inj.T14_inj >= 20) & (inj.tc_inj + 0.5 * inj.T14_inj <= inj.date.map(NE) - 21) & (inj.T14_inj <= 0.5 * inj.date.map(NE))
    dbin = [0.01, 0.02, 0.05, 0.10, 0.20, 0.50]; tbin = [10 / 60, 0.5, 1, 2, 4, 6.3, 10.0]
    inj["dbin"] = pd.cut(inj.depth_inj, dbin); inj["tbin"] = pd.cut(inj.T14_inj_h, tbin)
    P(f"\ninjections: {len(inj)}; fraction of injected stars with sigma ratio > 2 before injection: {inj.v7.mean():.3f}")
    allr = []
    for date in sorted(inj.date.unique(), reverse=True):
        for kind in ("box", "asym", "sphere"):
            g = inj[(inj.date == date) & (inj.kind == kind)]
            t = g.groupby(["dbin", "tbin"], observed=False).agg(n=("det_final", "size"), clean=("clean_final", "mean"), flagged=("det_final", "mean")).reset_index()
            t["date"] = "AB"[date]; t["kind"] = kind; allr.append(t)
            P(f"\n  date {'AB'[date]} kind {kind}: n={len(g)}; clean dip (D0-D9) {g.clean_final.mean():.3f}; flagged A1b|A2 and not V7 {g.det_final.mean():.3f}; "
              f"fully contained (n={int(g.contained.sum())}): clean {g.clean_final[g.contained].mean():.3f}, flagged {g.det_final[g.contained].mean():.3f}")
            P(f"   {'fraction flagged (A1b or A2, not V7)' if kind != 'sphere' else 'fraction kept as clean dip'}; rows depth, columns T14 [h]:")
            P(t.pivot(index="dbin", columns="tbin", values="flagged" if kind != "sphere" else "clean").round(2).to_string())
            if kind == "sphere":
                P(f"   sphere-shaped injections wrongly flagged: {int(g.det_final.sum())} of {int(g.clean_final.sum())} clean")
    pd.concat(allr).to_csv(os.path.join(RES, "final_eff.csv"), index=False)
out.close()
