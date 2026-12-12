#!/usr/bin/env python
"""Step 6: variable-star search and blind recovery of known variables (rules in cuts.json, block "V").

Lists (each with its control):
  PR  periodic, replicated: a star measured on BOTH dates (different detectors, dithered vs staring) whose
      periodograms show the same frequency (within f_tol) among the three strongest peaks of each date, both
      peaks above a power threshold.  Control: the same test after pairing every date-0 star with the date-1
      light curve of a DIFFERENT star of similar magnitude on the same detector (20 displacements).  The
      threshold is the smallest value of p_grid at which the mean control count is <= control_max.
  PS  periodic, single date: strongest peak above p_single, outside vetoed frequency bins (bins in which the
      strongest peaks of many stars pile up = instrument systematics).  Control: time-scrambled light curves.
  D   eclipse-like dips: flux-inverted survivors of selection E (04_select.py).
  SL  slow / long-timescale: change of the median flux between the two dates beyond dm_nsig robust sigma of
      stars of the same magnitude on the same detector pair (and >= dm_min mag).
Blind recovery: every known variable (Clement, VSX, Gaia DR3 variables, SIMBAD variable types, pulsars) is
looked up only AFTER the lists are made.

Outputs (work/m13/results/): var_PR_threshold.csv, var_PR.csv, var_PS.csv, var_SL.csv, var_freq_veto.csv,
known_recovery.csv, known_recovery_summary.csv
"""
import os, sys, glob, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SEARCH = os.path.join(WORK, "search"); RES = os.path.join(WORK, "results"); EXT = os.path.join(WORK, "ext")
CUTS = json.load(open(os.path.join(os.path.dirname(__file__), "cuts.json")))
V = CUTS["V"]
SPAN_D = {0: 17.53 / 24, 1: 16.68 / 24}


def searched(st):
    return (st.qual & (st.iso_frac <= V["iso_frac_max"]) & (st.x > CUTS["edge_pix"]) & (st.x < 4088 - CUTS["edge_pix"]) &
            (st.y > CUTS["edge_pix"]) & (st.y < 4088 - CUTS["edge_pix"])).values


def pr_match(fa, pa, fb, pb, thr, flo, fhi, tol):
    """fa, pa: (n, 3) top peaks of date 0; fb, pb: of date 1.  A match: a peak of each date in [flo, fhi), both
    powers >= thr, frequencies within tol.  Returns matched flag and the matched frequencies / powers (the pair
    with the largest minimum power)."""
    n = len(fa)
    best = np.zeros(n); f0 = np.full(n, np.nan); f1 = np.full(n, np.nan); p0 = np.full(n, np.nan); p1 = np.full(n, np.nan)
    for i in range(3):
        for j in range(3):
            ok = (pa[:, i] >= thr) & (pb[:, j] >= thr) & (fa[:, i] >= flo) & (fa[:, i] < fhi) & (fb[:, j] >= flo - tol) & (fb[:, j] < fhi + tol) & (np.abs(fa[:, i] - fb[:, j]) <= tol)
            sc = np.where(ok, np.minimum(pa[:, i], pb[:, j]), 0)
            up = sc > best
            best[up] = sc[up]; f0[up] = fa[up, i]; f1[up] = fb[up, j]; p0[up] = pa[up, i]; p1[up] = pb[up, j]
    return best > 0, f0, f1, p0, p1


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    st = pd.read_parquet(os.path.join(RES, "startable.parquet"))
    st["searched"] = searched(st)
    print("variable search: searched stars per date:", st[st.searched].groupby("date").size().to_dict())
    key = ["det", "date", "sid"]
    # ------------------------------------------------------------------ PR
    a = st[(st.date == 0) & st.searched & st.both_dates].copy()
    b = st[(st.date == 1) & st.searched][["gid", "det", "sid", "mag", "ls_f1", "ls_p1", "ls_f2", "ls_p2", "ls_f3", "ls_p3", "sig_eff", "ra", "dec"]].add_suffix("_b").rename(columns={"gid_b": "gid"})
    ab = a.merge(b, on="gid", how="inner").reset_index(drop=True)
    print("stars searched on both dates:", len(ab))
    fa = ab[["ls_f1", "ls_f2", "ls_f3"]].values; pa = ab[["ls_p1", "ls_p2", "ls_p3"]].values
    fb = ab[["ls_f1_b", "ls_f2_b", "ls_f3_b"]].values; pb = ab[["ls_p1_b", "ls_p2_b", "ls_p3_b"]].values
    tol = V["PR"]["f_tol_cpd"]
    # displaced control: within each date-1 detector, sort by magnitude and roll the partner by k places
    order = np.lexsort((ab.mag_b.values, ab.det_b.values)); rows = []
    grp = ab.det_b.values[order]
    perms = []
    for k in range(1, V["PR"]["n_displacements"] + 1):
        perm = np.empty(len(ab), int)
        for g in np.unique(grp):
            idx = order[grp == g]
            perm[idx] = np.roll(idx, k * 3 + 2)
        perms.append(perm)
    parts = []
    for band, (flo, fhi) in V["PR"]["bands"].items():      # each frequency band gets its own threshold from its own control
        chosen = None
        for thr in V["PR"]["p_grid"]:
            nreal = int(pr_match(fa, pa, fb, pb, thr, flo, fhi, tol)[0].sum())
            nc = [int(pr_match(fa, pa, fb[perm], pb[perm], thr, flo, fhi, tol)[0].sum()) for perm in perms]
            ok = np.mean(nc) <= V["PR"]["control_max"]
            if chosen is None and ok: chosen = thr
            rows.append(dict(band=band, f_lo=flo, f_hi=fhi, p_thr=thr, n_real=nreal, control_mean=float(np.mean(nc)), control_max=int(np.max(nc)), chosen=(chosen == thr)))
        if chosen is None: chosen = V["PR"]["p_grid"][-1]
        m, f0, f1, p0, p1 = pr_match(fa, pa, fb, pb, chosen, flo, fhi, tol)
        part = ab[m].copy(); part["f_d0"] = f0[m]; part["f_d1"] = f1[m]; part["p_d0"] = p0[m]; part["p_d1"] = p1[m]; part["band"] = band; part["p_thr"] = chosen
        parts.append(part)
    thrtab = pd.DataFrame(rows)
    thrtab.to_csv(os.path.join(RES, "var_PR_threshold.csv"), index=False)
    print("\nPR threshold scan (real pairs vs displaced-partner control; one threshold per frequency band):"); print(thrtab.to_string())
    pr = pd.concat(parts, ignore_index=True).sort_values("p_d1", ascending=False).drop_duplicates("gid").reset_index(drop=True)
    pr["period_h"] = 24.0 / (0.5 * (pr.f_d0 + pr.f_d1))
    pr.to_csv(os.path.join(RES, "var_PR.csv"), index=False)
    print(f"PR list: {len(pr)} stars; by band {pr.band.value_counts().to_dict()}")
    # ------------------------------------------------------------------ PS
    rows = []; veto_rows = []; rows_v = []
    for d in (0, 1):
        s = st[(st.date == d) & st.searched]
        df = 1.0 / SPAN_D[d]
        edges = np.arange(2.0, 420.0 + df, df)
        strong = s[s.ls_p1 >= V["PS"]["veto_power"]]
        h, _ = np.histogram(strong.ls_f1, bins=edges)
        medh = max(np.median(h[h > 0]) if (h > 0).any() else 1.0, 1.0)
        veto = h >= max(V["PS"]["veto_min_count"], V["PS"]["veto_factor"] * medh)
        for k in np.where(veto)[0]: veto_rows.append(dict(date=d, f_lo=edges[k], f_hi=edges[k + 1], n_peaks=int(h[k]), median_bin=float(medh)))
        bi = np.clip(np.digitize(s.ls_f1.values, edges) - 1, 0, len(h) - 1)
        thr_f = np.where(s.ls_f1.values >= V["PS"]["f_split_cpd"], V["PS"]["p_single"], V["PS"]["p_single_low"])
        okf = ~veto[bi] & (s.ls_f1.values >= V["PS"]["f_min_cpd"])
        sel = s[(s.ls_p1.values >= thr_f) & okf]
        bis = np.clip(np.digitize(s.ls_fs.values, edges) - 1, 0, len(h) - 1)
        thr_s = np.where(s.ls_fs.values >= V["PS"]["f_split_cpd"], V["PS"]["p_single"], V["PS"]["p_single_low"])
        nscr = int(((s.ls_ps.values >= thr_s) & ~veto[bis] & (s.ls_fs.values >= V["PS"]["f_min_cpd"])).sum())
        print(f"PS date {d}: {len(sel)} stars above the single-date power threshold ({V['PS']['p_single']} at f >= {V['PS']['f_split_cpd']} c/d, {V['PS']['p_single_low']} below) outside {int(veto.sum())} vetoed bins; scrambled control: {nscr}")
        rows.append(sel)
        # amendment A1 (after unblinding, see cuts.json history): by-catch list PSV = very strong peaks inside vetoed bins
        if "PSV" in V:
            rows_v.append(s[(s.ls_p1.values >= V["PSV"]["p_min"]) & veto[bi] & (s.ls_f1.values >= V["PS"]["f_min_cpd"])])
    if rows_v:
        psv = pd.concat(rows_v, ignore_index=True); psv["period_h"] = 24.0 / psv.ls_f1; psv["in_PR"] = psv.gid.isin(pr.gid)
        psv.to_csv(os.path.join(RES, "var_PSV.csv"), index=False)
        print(f"PSV by-catch list (amendment A1; power >= {V['PSV']['p_min']} inside vetoed bins): {len(psv)} stars, of which in PR: {int(psv.in_PR.sum())}")
    ps = pd.concat(rows, ignore_index=True)
    ps["period_h"] = 24.0 / ps.ls_f1
    ps["in_PR"] = ps.gid.isin(pr.gid)
    ps.to_csv(os.path.join(RES, "var_PS.csv"), index=False)
    pd.DataFrame(veto_rows).to_csv(os.path.join(RES, "var_freq_veto.csv"), index=False)
    # ------------------------------------------------------------------ SL (two-epoch flux change)
    q = st[st.qual & st.both_dates & (st.qual_other == True)]
    a0 = q[q.date == 0].copy()
    a0["dm"] = a0.mag_other - a0.mag
    a0["dm_corr"] = np.nan; a0["dm_sig"] = np.nan
    for (d0, d1), g in a0.groupby(["det", "det_other"]):
        if len(g) < 50: continue
        mb = np.clip(((g.mag - 15) // 1).astype(int), 0, 9)
        for bb in np.unique(mb):
            h = g[mb == bb]
            if len(h) < 30: h = g
            med = h.dm.median(); sg = 1.4826 * (h.dm - med).abs().median()
            sel = g.index[mb == bb]
            a0.loc[sel, "dm_corr"] = g.dm[mb == bb] - med; a0.loc[sel, "dm_sig"] = max(sg, 1e-4)
    a0["dm_nsig"] = a0.dm_corr / a0.dm_sig
    sl = a0[(a0.dm_nsig.abs() >= V["SL"]["dm_nsig"]) & (a0.dm_corr.abs() >= V["SL"]["dm_min"]) & a0.searched]
    sl.to_csv(os.path.join(RES, "var_SL.csv"), index=False)
    print(f"\nSL list: {len(sl)} of {int(a0.dm_nsig.notna().sum())} two-date stars with |dm| >= {V['SL']['dm_nsig']} sigma and >= {V['SL']['dm_min']} mag "
          f"(positive {int((sl.dm_corr > 0).sum())}, negative {int((sl.dm_corr < 0).sum())})")
    # ------------------------------------------------------------------ D (dips) and events, if selected already
    def rd(name):
        f = os.path.join(RES, name)
        return pd.read_csv(f) if os.path.exists(f) and os.path.getsize(f) > 5 else pd.DataFrame(columns=key)
    dd = rd("survivors_D_inv.csv"); ee = rd("survivors_E_real.csv"); ff = rd("survivors_F_flr.csv")
    # ------------------------------------------------------------------ blind recovery of known variables
    flag = {"PR": set(zip(pr.det, pr.date, pr.sid)) | set(zip(pr.det_b, [1] * len(pr), pr.sid_b)),
            "PS": set(zip(ps.det, ps.date, ps.sid)), "SL": set(zip(sl.det, sl.date, sl.sid)) | set(zip(sl.det_other, [1] * len(sl), sl.sid_other.astype(int))),
            "D": set(zip(dd.det, dd.date, dd.sid)), "E": set(zip(ee.det, ee.date, ee.sid)), "F": set(zip(ff.det, ff.date, ff.sid))}
    kn = pd.read_csv(os.path.join(EXT, "known_all.csv"))
    c = np.cos(np.radians(M13_DEC))
    xy = np.c_[(st.ra.values - M13_RA) * c * 3600, (st.dec.values - M13_DEC) * 3600]
    tree = cKDTree(xy)
    stk = list(zip(st.det, st.date, st.sid))
    prd = {**{(r.det, 0, r.sid): 24 / r.f_d0 for r in pr.itertuples()}, **{(r.det_b, 1, r.sid_b): 24 / r.f_d1 for r in pr.itertuples()}}
    rows = []
    for r in kn.itertuples():
        p = np.array([(r.ra - M13_RA) * c * 3600, (r.dec - M13_DEC) * 3600])
        idx = tree.query_ball_point(p, 1.0)
        row = dict(src=r.src, name=r.name, type=r.type, period_d=r.period_d, kmag=r.mag, kamp=r.amp, ra=r.ra, dec=r.dec, r_arcmin=r.r_arcmin,
                   n_ref_1as=len(idx), n_searched_1as=int(sum(st.searched.values[i] for i in idx)))
        for d in (0, 1):
            ii = [i for i in idx if st.date.values[i] == d]
            row[f"on_date{d}"] = len(ii) > 0
            row[f"searched_date{d}"] = any(st.searched.values[i] for i in ii)
            if ii:
                j = ii[int(np.argmin([np.hypot(*(xy[i] - p)) for i in ii]))]
                row[f"mag_d{d}"] = float(st.mag.values[j]); row[f"sep_d{d}"] = float(np.hypot(*(xy[j] - p)))
                row[f"ls_p1_d{d}"] = float(np.nanmax([st.ls_p1.values[i] for i in ii])); jb = ii[int(np.nanargmax([np.nan_to_num(st.ls_p1.values[i]) for i in ii]))]
                row[f"ls_per_h_d{d}"] = float(24 / st.ls_f1.values[jb]) if st.ls_f1.values[jb] > 0 else np.nan
        for nm, sset in flag.items():
            row["in_" + nm] = any(stk[i] in sset for i in idx)
        pp = [prd[stk[i]] for i in idx if stk[i] in prd]
        row["PR_period_h"] = float(pp[0]) if pp else np.nan
        row["flagged"] = any(row["in_" + nm] for nm in flag)
        rows.append(row)
    kr = pd.DataFrame(rows)
    kr["on_any"] = kr.on_date0 | kr.on_date1; kr["searched_any"] = kr.searched_date0 | kr.searched_date1; kr["searched_both"] = kr.searched_date0 & kr.searched_date1
    kr.to_csv(os.path.join(RES, "known_recovery.csv"), index=False)
    def cls(t):
        t = str(t).upper()
        if "SX" in t or "DSCT" in t or t in ("DS*", "SXP"): return "SX Phe / delta Sct"
        if t.startswith("RR"): return "RR Lyrae"
        if t in ("CW", "CWB", "CWA", "CEP", "WV*") or "CEP" in t: return "Cepheid (BL Her / W Vir)"
        if t.startswith("E") or t in ("ECL", "EB*", "SB*"): return "eclipsing / ellipsoidal"
        if t.startswith("SR") or t.startswith("L") or t in ("LPV", "LP*", "S", "VAR", "V*"): return "red giant variable / long period / unspecified"
        if "ROT" in t or t in ("BY", "RS", "BY*", "RS*", "SOLAR_LIKE"): return "rotational / spotted"
        if "MSP" in t or t == "PSR": return "millisecond pulsar"
        if t in ("X", "LXB", "CV*", "CV?", "UG"): return "X-ray source / CV"
        if t == "AGN" or t == "QSO": return "AGN"
        if t.startswith("CST"): return "constant (CST)"
        return "other"
    kr["cls"] = kr.type.map(cls)
    kr["pbin"] = pd.cut(kr.period_d, [0, 0.1, 0.35, 0.7, 3, 1e5], labels=["P<0.1d", "0.1-0.35d", "0.35-0.7d", "0.7-3d", ">3d"]).astype(str).replace("nan", "no period")
    summ = kr.groupby(["src", "cls", "pbin"]).agg(n=("name", "size"), on_detector=("on_any", "sum"), searched_any=("searched_any", "sum"), searched_both=("searched_both", "sum"),
                                                   flagged=("flagged", "sum"), in_PR=("in_PR", "sum"), in_PS=("in_PS", "sum"), in_SL=("in_SL", "sum"), in_D=("in_D", "sum")).reset_index()
    summ.to_csv(os.path.join(RES, "known_recovery_summary.csv"), index=False)
    print("\nBlind recovery of known variables (class x period; 'searched' = a searched star within 1 arcsec):")
    print(summ.to_string())
