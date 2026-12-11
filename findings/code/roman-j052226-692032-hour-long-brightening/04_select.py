#!/usr/bin/env python
"""Step 4: apply the selection cuts (cuts.json) to the real, flux-inverted and
time-scrambled samples and write the side-by-side cut-flows.

Three selections are tabulated, always for real / inverted / scrambled side by side:
  frozen   the pre-registered cuts C1-C11 exactly as frozen before unblinding
  refined  frozen + P1-P3 (added after unblinding, see cuts.json "posthoc")
  E        amplitude-scaled versions of C6-C8 (E6-E8, added after unblinding because the injection
           test showed the frozen C7/C8 reject strong true events; cuts.json "posthoc_E") + P1-P3
plus a supplementary 'E_noC11' (E without the date-A drift cut).

  04_select.py [--dets wfi01,wfi02]
Outputs (work/lmc/results/): cutflow.csv, cutflow_by_date.csv (frozen + P), cutflow_E.csv,
cutflow_E_by_date.csv, cutflow_by_duration.csv, survivors_frozen_{mode}.csv,
survivors_refined_{mode}.csv, survivors_E_{mode}.csv, survivors_EnoC11_{mode}.csv,
evaluated_{mode}.parquet (all pre-triggers with every cut flag).
"""
import os, sys, glob, json, argparse
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SEARCH = os.path.join(WORK, "search")
RES = os.path.join(WORK, "results")
LCDIR = os.path.join(WORK, "lc")
CUTS = json.load(open(os.path.join(os.path.dirname(__file__), "cuts.json")))
STRIG = {"real": "S_pos", "inv": "S_neg", "scr": "S_scr"}
DT_H = 1.9466 / 60
_aff = {}


def drift_pix(df):
    """Predicted motion (pixels) of the star between epochs i0-hwhm and i0+hwhm from the
    per-exposure affine alignment (meaningful for the first date, where the drift is smooth)."""
    out = np.full(len(df), np.nan)
    for (det, date), g in df.groupby(["det", "date"]):
        key = (det, date)
        if key not in _aff:
            _aff[key] = pd.read_csv(os.path.join(LCDIR, f"{det}_d{date}_exposures.csv"))
        inf = _aff[key]; ne = len(inf); ii = np.arange(ne)
        ok = np.isfinite(g.i0.values) & np.isfinite(g.hwhm.values)
        x = g.x.values - 2044; y = g.y.values - 2044
        pos = []
        for sgn in (-1, 1):
            e = np.clip(np.nan_to_num(g.i0.values + sgn * g.hwhm.values), 0, ne - 1)
            f = lambda c: np.interp(e, ii, inf[c].values)
            X = f("sx") + f("axx") * x + f("axy") * y; Y = f("sy") + f("ayx") * x + f("ayy") * y
            pos.append((X, Y))
        d = np.hypot(pos[1][0] - pos[0][0], pos[1][1] - pos[0][1])
        d[~ok] = np.nan
        out[df.index.get_indexer(g.index)] = d
    return out


def cluster_count(df, mask, tol, hwr, ref=None, refmask=None):
    """For each row of df: number of OTHER rows of `ref[refmask]` (default: df[mask]) in the same
    detector/date with |i0 - i0'| <= tol and HWHM within a factor hwr, > 5 arcsec away."""
    if ref is None: ref, refmask = df, mask
    n = np.zeros(len(df), int)
    R = ref[refmask]
    for (det, date), g in df[mask].groupby(["det", "date"]):
        r = R[(R.det == det) & (R.date == date)]
        if not len(r): continue
        for idx, row in g.iterrows():
            sep = np.hypot((r.ra.values - row.ra) * np.cos(np.radians(row.dec)), r.dec.values - row.dec) * 3600
            hr = np.maximum(r.hwhm.values, 1e-3) / max(row.hwhm, 1e-3)
            c = (np.abs(r.i0.values - row.i0) <= tol) & (hr <= hwr) & (hr >= 1 / hwr) & (sep > 5.0)
            n[df.index.get_loc(idx)] = int(c.sum())
    return n


def apply_cuts(df, strig, C=CUTS, ref=None, refmask=None, variant="frozen", use_c11=True):
    """Return (ordered dict name -> boolean array, drift, cluster count).  df needs RangeIndex.
    variant 'frozen': pre-registered C1-C11.  variant 'E': C6-C8 replaced by E6-E8."""
    f = lambda s: np.asarray(s.fillna(False) if hasattr(s, "fillna") else s, bool)
    E = C["posthoc_E"]; S = df[strig]
    c = {}
    c["C1 quality (mag, edge, saturation)"] = f((df.mag >= C["mag_min"]) & (df.sat_frac <= C["sat_frac_max"]) &
        (df.x > C["edge_pix"]) & (df.x < 4088 - C["edge_pix"]) & (df.y > C["edge_pix"]) & (df.y < 4088 - C["edge_pix"]))
    c["C2 trigger S>=%g" % C["S_trig"]] = f(S >= C["S_trig"])
    c["C3 PSPL fit, delta-chi2"] = f(df.fit_ok.fillna(False).astype(bool) & (df.dchi2 >= C["dchi2_min"]))
    c["C4 run of consecutive bins / not few points"] = f((df.n_run >= C["n_run_min"]) & (df.n_in >= C["n_in_min"]) &
        (df.dchi2_drop2 >= C["drop2_frac_min"] * df.dchi2) & (df.dchi2_dropphase >= C["dropphase_frac_min"] * df.dchi2_lin))
    c["C5 baseline before and after"] = f((df.n_before >= C["n_base_min"]) & (df.n_after >= C["n_base_min"]))
    if variant == "frozen":
        c["C6 flat baseline"] = f((df.mad_out <= C["mad_out_max"]) & (df.base_step.abs() <= C["base_step_max"]) &
            (df.S_res_pos < C["S_res_max"]) & (df.S_res_neg < C["S_res_max"]))
        c["C7 in-event fit quality"] = f(df.chi2_in_red <= C["chi2_in_red_max"])
        c["C8 symmetric, not flare-like"] = f((df.asym.abs() <= C["asym_max"]) & (df.dchi2_flare_minus_pspl >= C["flare_dchi2_min"]))
    else:
        smax = np.maximum(C["S_res_max"], E["sres_frac"] * S)
        c["E6 flat baseline (residual trigger scaled)"] = f((df.mad_out <= C["mad_out_max"]) & (df.base_step.abs() <= C["base_step_max"]) &
            (df.S_res_pos < smax) & (df.S_res_neg < smax))
        c["E7 in-event fit quality (scaled)"] = f(df.chi2_in_red <= C["chi2_in_red_max"] + (E["chi2in_frac"] * df.a) ** 2)
        c["E8 symmetric (residual-based), not flare-like"] = f((df.dchi2_flare_minus_pspl >= C["flare_dchi2_min"]) &
            (df.asym_res.abs() <= np.maximum(C["asym_max"], E["asymres_frac"] * S)) & (df.dchi2_skew <= E["skew_dchi2_max"]))
    c["C9 aperture-flux confirmation"] = f((df.ap_snr >= C["ap_snr_min"]) & (df.ap_ratio >= C["ap_ratio_min"]) & (df.ap_ratio <= C["ap_ratio_max"]))
    drift = drift_pix(df)
    if use_c11:
        c["C11 (date A) drift across FWHM"] = f((df.date.values != 0) | (drift <= C["drift_max_pix"]))
    m = np.ones(len(df), bool)
    for v in c.values(): m &= v
    ncl = cluster_count(df, m, C["cluster_tol_exp"], C["cluster_hw_ratio"], ref, refmask)
    c["C10 simultaneous-cluster veto"] = ncl < C["n_cluster_max"]
    return c, drift, ncl


def posthoc_cuts(df, strig, C=CUTS):
    """Cuts added after unblinding (see cuts.json 'posthoc'); reported separately."""
    P = C["posthoc"]
    f = lambda s: np.asarray(s.fillna(False) if hasattr(s, "fillna") else s, bool)
    p = {}
    p["P1 peak >= %g sigma" % P["a_min"]] = f(df.a >= P["a_min"])
    p["P2 PSPL better than 6th-order polynomial"] = f((df.chi2_poly6 - df.chi2) > P["dpoly6_min"])
    p["P3 uniqueness S/S_res_sim >= %g" % P["uniq_min"]] = f((df[strig] / df.S_res_sim) >= P["uniq_min"])
    return p


def select_all(df, strig, ref=None):
    """Adds pass_frozen, pass_refined, pass_E, pass_EnoC11 and per-cut flags to df; returns the
    cut-flow dicts {selection: {cut name: (mask cumulative)}}.  `ref` (evaluated real sample with
    the same pass_* columns) is used for the cluster veto of injected samples."""
    flows = {}
    P = posthoc_cuts(df, strig)
    for sel, variant, c11 in (("frozen", "frozen", True), ("E", "E", True), ("EnoC11", "E", False)):
        rm = None
        if ref is not None: rm = ref["pass_frozen" if sel == "frozen" else "pass_" + sel + "_noP"].values
        cuts, drift, ncl = apply_cuts(df, strig, ref=ref, refmask=rm, variant=variant, use_c11=c11)
        m = np.ones(len(df), bool); fl = {}
        for name, mask in cuts.items():
            m = m & mask; fl[name] = m.copy()
            if sel != "EnoC11": df["ok_" + name.split()[0]] = mask
        if sel == "frozen":
            df["drift_pix"] = drift; df["n_cluster"] = ncl; df["pass_frozen"] = m.copy()
        else:
            df["pass_" + sel + "_noP"] = m.copy()
        fl["--- post-unblinding additions ---"] = None
        for name, mask in P.items():
            m = m & mask; fl[name] = m.copy(); df["ok_" + name.split()[0]] = mask
        df["pass_refined" if sel == "frozen" else "pass_" + sel] = m.copy()
        flows[sel] = fl
    df["pass_all"] = df.pass_frozen
    return flows


def load(mode, dets=None):
    fs = sorted(glob.glob(os.path.join(SEARCH, f"*_{mode}.parquet")))
    if dets: fs = [f for f in fs if os.path.basename(f).split("_")[0] in dets]
    dfs = [pd.read_parquet(f) for f in fs]
    dfs = [d for d in dfs if len(d)]
    df = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
    return df, len(fs)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dets", default="")
    a = ap.parse_args()
    dets = a.dets.split(",") if a.dets else None
    os.makedirs(RES, exist_ok=True)
    tabs = {s: {} for s in ("frozen", "E", "EnoC11")}; tabs_d = {s: {} for s in ("frozen", "E", "EnoC11")}
    for mode in ("real", "inv", "scr"):
        df, nsets = load(mode, dets)
        if not len(df): continue
        flows = select_all(df, STRIG[mode])
        for sel, fl in flows.items():
            col = {"C0 pre-trigger (quality stars, S>=8)": len(df)}
            cold = {d: {"C0 pre-trigger (quality stars, S>=8)": int((df.date == d).sum())} for d in (0, 1)}
            for name, m in fl.items():
                col[name] = "" if m is None else int(m.sum())
                for d in (0, 1): cold[d][name] = "" if m is None else int((m & (df.date.values == d)).sum())
            tabs[sel][mode] = col
            for d in (0, 1): tabs_d[sel][(mode, "date A" if d == 0 else "date B")] = cold[d]
        df["peak_excess"] = df.a * df.sigma
        df["fwhm_h"] = 2 * df.hwhm * DT_H
        for nm, colm in (("frozen", "pass_frozen"), ("refined", "pass_refined"), ("E", "pass_E"), ("EnoC11", "pass_EnoC11")):
            df[df[colm]].to_csv(os.path.join(RES, f"survivors_{nm}_{mode}.csv"), index=False)
        df.to_parquet(os.path.join(RES, f"evaluated_{mode}.parquet"))
        print(mode, "sets:", nsets)
    # survivors by fitted duration, real vs controls
    rows = []
    HB = [0, 5, 14, 48, 400]
    for mode in tabs["frozen"]:
        df = pd.read_parquet(os.path.join(RES, f"evaluated_{mode}.parquet"))
        for date in (0, 1):
            for i in range(len(HB) - 1):
                g = df[(df.date == date) & (df.hwhm >= HB[i]) & (df.hwhm < HB[i + 1])]
                rows.append(dict(mode=mode, date="A" if date == 0 else "B", fwhm_range_h=f"{2 * HB[i] * DT_H:.2f}-{2 * HB[i + 1] * DT_H:.2f}",
                                 n_frozen=int(g.pass_frozen.sum()), n_refined=int(g.pass_refined.sum()), n_E=int(g.pass_E.sum()), n_EnoC11=int(g.pass_EnoC11.sum())))
    bd = pd.DataFrame(rows)
    if len(bd):
        bd = bd.pivot_table(index=["date", "fwhm_range_h"], columns="mode", values=["n_frozen", "n_refined", "n_E", "n_EnoC11"], sort=False)
        bd.to_csv(os.path.join(RES, "cutflow_by_duration.csv")); print(bd.astype(int).to_string())
    for sel, fn in (("frozen", "cutflow"), ("E", "cutflow_E"), ("EnoC11", "cutflow_EnoC11")):
        fl = pd.DataFrame(tabs[sel]); fl.to_csv(os.path.join(RES, fn + ".csv"))
        fd = pd.DataFrame(tabs_d[sel]); fd.to_csv(os.path.join(RES, fn + "_by_date.csv"))
        print(f"\n===== selection: {sel} ====="); print(fl.to_string()); print(fd.to_string())
