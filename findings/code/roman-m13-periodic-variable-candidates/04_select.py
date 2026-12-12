#!/usr/bin/env python
"""Step 4: apply the selections of cuts.json and write cut-flows, real versus controls.

Selections (thresholds in cuts.json):
  E   symmetric brightening (point-lens-like).  Sample: PSPL matched-filter pre-triggers.
      Controls: flux-inverted (inv; contains real eclipses) and time-scrambled (scr).
  D   symmetric dip (eclipse-like) = selection E applied to the flux-inverted sample.  Its
      "control" is the positive side (real) and scr.
  F   flare (fast rise, slower decay).  Sample: flare matched-filter pre-triggers.
      Controls: time-reversed series (rev: slow rise, sudden drop) and time-scrambled (fscr).

  04_select.py --tune      cut-flows of the CONTROL and INJECTED samples only (no real pre-trigger is read)
  04_select.py             everything (only after cuts.json is frozen)
Outputs (work/m13/results/): cutflow_E.csv, cutflow_F.csv, cutflow_*_by_date.csv, evaluated_{mode}.parquet,
survivors_{E,D,F}_{mode}.csv, tune_*.txt
"""
import os, sys, glob, json, argparse
from collections import OrderedDict
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SEARCH = os.path.join(WORK, "search"); RES = os.path.join(WORK, "results")
CUTS = json.load(open(os.path.join(os.path.dirname(__file__), "cuts.json")))
STRIG = {"real": "S_pos", "inv": "S_neg", "scr": "S_scr", "flr": "S_flr", "rev": "S_rev", "fscr": "S_fscr"}
B = lambda s: np.asarray(s.fillna(False) if hasattr(s, "fillna") else s, bool)


def cluster_count(df, mask, icol, wcol, tol, wr, ref=None, refmask=None):
    """For each row in df[mask]: number of OTHER rows of ref[refmask] (default df[mask]) of the same
    detector/date with |i - i'| <= tol and width within a factor wr, more than 5 arcsec away."""
    if ref is None: ref, refmask = df, mask
    if isinstance(ref, str) and ref == "none": return np.zeros(len(df), int)     # injected samples: no veto among the injections themselves
    n = np.zeros(len(df), int)
    R = ref[np.asarray(refmask, bool)]
    for (det, date), g in df[np.asarray(mask, bool)].groupby(["det", "date"]):
        r = R[(R.det == det) & (R.date == date)]
        if not len(r): continue
        for idx, row in g.iterrows():
            sep = np.hypot((r.ra.values - row.ra) * np.cos(np.radians(row.dec)), r.dec.values - row.dec) * 3600
            hr = np.maximum(r[wcol].values, 1e-3) / max(row[wcol], 1e-3)
            c = (np.abs(r[icol].values - row[icol]) <= tol) & (hr <= wr) & (hr >= 1 / wr) & (sep > 5.0)
            n[df.index.get_loc(idx)] = int(c.sum())
    return n


def quality(df, C):
    return B((df.mag >= C["mag_min"]) & (df.mag <= C["mag_max"]) & (df.iso_frac <= C["iso_frac_max"]) & df.has_sec.astype(bool) &
             (df.x > C["edge_pix"]) & (df.x < 4088 - C["edge_pix"]) & (df.y > C["edge_pix"]) & (df.y < 4088 - C["edge_pix"]))


def sel_E(df, strig, C=CUTS, ref=None, refmask=None):
    """Symmetric-event selection.  df needs a RangeIndex.  Returns OrderedDict(cut name -> mask)."""
    E = C["E"]; S = df[strig]
    c = OrderedDict()
    c["E1 star quality"] = quality(df, C)
    c["E2 trigger S>=%g" % E["S_trig"]] = B(S >= E["S_trig"])
    c["E3 PSPL fit delta-chi2, peak height"] = B(df.fit_ok.fillna(False).astype(bool) & (df.dchi2 >= E["dchi2_min"]) & (df.a >= E["a_min"]))
    c["E4 resolved: run of bins, not few points, not one dither phase"] = B((df.n_run >= E["n_run_min"]) & (df.n_in >= E["n_in_min"]) &
        (df.dchi2_drop2 >= E["drop2_frac_min"] * df.dchi2) & (df.dchi2_dropphase >= E["dropphase_frac_min"] * df.dchi2_lin))
    c["E5 baseline before and after"] = B((df.n_before >= E["n_base_min"]) & (df.n_after >= E["n_base_min"]))
    smax = np.maximum(E["S_res_max"], E["sres_frac"] * S)
    c["E6 flat baseline (scaled residual trigger)"] = B((df.mad_out <= E["mad_out_max"]) & (df.base_step.abs() <= np.maximum(E["base_step_max"], E["base_step_frac"] * S)) &
        (df.S_res_pos < smax) & (df.S_res_neg < smax))
    c["E7 in-event fit quality (scaled)"] = B(df.chi2_in_red <= E["chi2_in_red_max"] + (E["chi2in_frac"] * df.a) ** 2)
    c["E8 symmetric, not flare-like (scaled)"] = B((df.dchi2_flare_minus_pspl >= E["flare_dchi2_min"]) &
        (df.asym_res.abs() <= np.maximum(E["asym_max"], E["asymres_frac"] * S)) & (df.dchi2_skew <= np.maximum(E["skew_dchi2_max"], E["skew_frac"] * df.dchi2)))
    c["E9 confirmed in second flux type"] = B((df.ap_snr >= E["ap_snr_min"]) & (df.ap_ratio >= E["ap_ratio_min"]) & (df.ap_ratio <= E["ap_ratio_max"]))
    c["E10 localised bump, unique"] = B(((df.chi2_poly6 - df.chi2) > E["dpoly6_min"]) & ((S / df.S_res_sim) >= E["uniq_min"]))
    m = np.ones(len(df), bool)
    for v in c.values(): m &= v
    ncl = cluster_count(df, m, "i0", "hwhm", E["cluster_tol_exp"], E["cluster_hw_ratio"], ref, refmask)
    c["E11 simultaneous-cluster veto"] = ncl < E["n_cluster_max"]
    return c


def sel_DL(df, strig, C=CUTS):
    """Loose dip list for the eclipse by-catch (applied to the flux-inverted sample): significant, resolved,
    confirmed in the second flux type.  No flat-baseline or uniqueness requirement, so repeating eclipses pass."""
    E = C["E"]; D = C["DL"]; S = df[strig]
    c = OrderedDict()
    c["DL1 star quality"] = quality(df, C)
    c["DL2 trigger S>=%g" % D["S_trig"]] = B(S >= D["S_trig"])
    c["DL3 fit delta-chi2, depth"] = B(df.fit_ok.fillna(False).astype(bool) & (df.dchi2 >= D["dchi2_min"]) & (df.a >= E["a_min"]))
    c["DL4 resolved: run of bins, not few points, not one dither phase"] = B((df.n_run >= E["n_run_min"]) & (df.n_in >= E["n_in_min"]) &
        (df.dchi2_drop2 >= E["drop2_frac_min"] * df.dchi2) & (df.dchi2_dropphase >= E["dropphase_frac_min"] * df.dchi2_lin))
    c["DL5 confirmed in second flux type"] = B((df.ap_snr >= E["ap_snr_min"]) & (df.ap_ratio >= E["ap_ratio_min"]) & (df.ap_ratio <= E["ap_ratio_max"]))
    c["DL6 noise outside the dip"] = B(df.mad_out <= D["mad_out_max"])
    return c


def sel_F(df, strig, C=CUTS, ref=None, refmask=None):
    """Flare selection."""
    F = C["F"]; S = df[strig]
    c = OrderedDict()
    c["F1 star quality"] = quality(df, C)
    c["F2 flare trigger S>=%g" % F["S_trig"]] = B(S >= F["S_trig"])
    c["F3 flare fit delta-chi2, peak height"] = B(df.fl_ok.fillna(False).astype(bool) & (df.fl_dchi2 >= F["dchi2_min"]) & (df.fl_a >= F["a_min"]))
    c["F4 resolved: consecutive points, not one point"] = B((df.fl_run2 >= F["run2_min"]) & (df.fl_dchi2_drop1 >= F["drop1_frac_min"] * df.fl_dchi2))
    c["F5 fast rise, slow decay (beats time-reversed and symmetric shapes)"] = B((df.fl_dchi2_rev_minus_flare >= np.maximum(F["rev_dchi2_min"], F["rev_frac"] * df.fl_dchi2)) &
        ((df.chi2 - df.fl_chi2) >= F["sym_dchi2_min"]))
    c["F6 baseline before and after, quiet"] = B((df.fl_n_before >= F["n_base_min"]) & (df.fl_n_after >= F["n_base_min"]) & (df.fl_mad_out <= F["mad_out_max"]))
    c["F7 confirmed in second flux type"] = B((df.fl_ap_snr >= F["ap_snr_min"]) & (df.fl_ap_ratio >= F["ap_ratio_min"]) & (df.fl_ap_ratio <= F["ap_ratio_max"]))
    m = np.ones(len(df), bool)
    for v in c.values(): m &= v
    ncl = cluster_count(df, m, "fl_i1", "fl_tau", F["cluster_tol_exp"], 1e9, ref, refmask)
    c["F8 simultaneous-cluster veto"] = ncl < F["n_cluster_max"]
    return c


def flow(cuts):
    m = None; out = OrderedDict()
    for k, v in cuts.items():
        m = v.copy() if m is None else (m & v); out[k] = m.copy()
    return out, m


def load(mode, dets=None):
    fs = sorted(glob.glob(os.path.join(SEARCH, f"*_{mode}.parquet")))
    dfs = [pd.read_parquet(f) for f in fs]
    dfs = [d for d in dfs if len(d)]
    return (pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()), len(fs)


def load_inj(kind):
    """Injected samples in the column layout of the evaluated tables."""
    fs = sorted(glob.glob(os.path.join(SEARCH, f"*_{kind}.parquet")))
    df = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    df["mag"] = df.mag0
    df["iso_frac"] = df.iso_frac_inj
    return df


def t_of_i(df):
    """Fitted peak time in hours from the exposure index (cadence is not strictly uniform)."""
    out = np.full(len(df), np.nan); cache = {}
    for (det, date), g in df.groupby(["det", "date"]):
        if (det, date) not in cache: cache[(det, date)] = pd.read_csv(os.path.join(SEARCH, f"{det}_d{date}_epochs.csv")).t_h.values
        t = cache[(det, date)]
        for col in ("i0",):
            out[df.index.get_indexer(g.index)] = np.interp(g[col].values, np.arange(len(t)), t)
    return out


def need(df, cols):
    for c in cols:
        if c not in df: df[c] = np.nan
    return df


ECOLS = ["fit_ok", "dchi2", "a", "n_run", "n_in", "dchi2_drop2", "dchi2_dropphase", "dchi2_lin", "n_before", "n_after", "mad_out", "base_step", "S_res_pos",
         "S_res_neg", "chi2_in_red", "dchi2_flare_minus_pspl", "asym_res", "dchi2_skew", "ap_snr", "ap_ratio", "chi2_poly6", "chi2", "S_res_sim", "i0", "hwhm"]
FCOLS = ["fl_ok", "fl_dchi2", "fl_a", "fl_run2", "fl_dchi2_drop1", "fl_dchi2_rev_minus_flare", "chi2", "fl_chi2", "fl_n_before", "fl_n_after", "fl_mad_out",
         "fl_ap_snr", "fl_ap_ratio", "fl_i1", "fl_tau"]


def print_flow(title, tabs, out=None):
    df = pd.DataFrame(tabs)
    s = f"\n===== {title} =====\n" + df.to_string()
    print(s, flush=True)
    if out: df.to_csv(out)
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--tune", action="store_true"); a = ap.parse_args()
    os.makedirs(RES, exist_ok=True)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70)
    emodes = ("inv", "scr") if a.tune else ("real", "inv", "scr")
    fmodes = ("rev", "fscr") if a.tune else ("flr", "rev", "fscr")
    tabs = {}; tabs_d = {}; ev = {}
    for mode in emodes:
        df, ns = load(mode)
        if not len(df): continue
        need(df, ECOLS)
        fl, m = flow(sel_E(df, STRIG[mode]))
        df["pass_E"] = m
        tabs[mode] = OrderedDict([("pre-trigger", len(df))] + [(k, int(v.sum())) for k, v in fl.items()])
        for d in (0, 1):
            tabs_d[(mode, f"date{d}")] = OrderedDict([("pre-trigger", int((df.date == d).sum()))] + [(k, int((v & (df.date.values == d)).sum())) for k, v in fl.items()])
        df["t0_h"] = t_of_i(df); df["peak_frac"] = df.a * df.sigma / df.dil; df["fwhm_h"] = 2 * df.hwhm * CADENCE_S / 3600 * 1.07
        ev[mode] = df
        if not a.tune:
            df.to_parquet(os.path.join(RES, f"evaluated_{mode}.parquet"))
            df[df.pass_E].to_csv(os.path.join(RES, f"survivors_{'E' if mode == 'real' else ('D' if mode == 'inv' else 'Escr')}_{mode}.csv"), index=False)
    print_flow("selection E (symmetric events): real / inverted / scrambled" if not a.tune else "selection E: CONTROLS ONLY", tabs,
               None if a.tune else os.path.join(RES, "cutflow_E.csv"))
    print_flow("selection E by date", tabs_d, None if a.tune else os.path.join(RES, "cutflow_E_by_date.csv"))
    # loose dip list DL (eclipse by-catch): sample = inverted; comparisons = positive side (real) and scrambled
    tabs = {}
    for mode in (("scr",) if a.tune else ("inv", "real", "scr")):
        if mode not in ev: continue
        df = ev[mode]
        fl, m = flow(sel_DL(df, STRIG[mode]))
        df["pass_DL"] = m
        tabs[mode] = OrderedDict([("pre-trigger", len(df))] + [(k, int(v.sum())) for k, v in fl.items()])
        if not a.tune:
            df.to_parquet(os.path.join(RES, f"evaluated_{mode}.parquet"))
            if mode == "inv": df[df.pass_DL].to_csv(os.path.join(RES, "survivors_DL_inv.csv"), index=False)
    print_flow("loose dip list DL: inverted (sample) / positive side / scrambled" if not a.tune else "loose dip list DL: SCRAMBLED CONTROL ONLY", tabs,
               None if a.tune else os.path.join(RES, "cutflow_DL.csv"))
    tabs = {}; tabs_d = {}
    for mode in fmodes:
        df, ns = load(mode)
        if not len(df): continue
        need(df, FCOLS + ECOLS)
        fl, m = flow(sel_F(df, STRIG[mode]))
        df["pass_F"] = m
        tabs[mode] = OrderedDict([("pre-trigger", len(df))] + [(k, int(v.sum())) for k, v in fl.items()])
        for d in (0, 1):
            tabs_d[(mode, f"date{d}")] = OrderedDict([("pre-trigger", int((df.date == d).sum()))] + [(k, int((v & (df.date.values == d)).sum())) for k, v in fl.items()])
        df["peak_frac"] = df.fl_a * df.sigma / df.dil
        ev[mode] = df
        if not a.tune:
            df.to_parquet(os.path.join(RES, f"evaluated_{mode}.parquet"))
            df[df.pass_F].to_csv(os.path.join(RES, f"survivors_F_{mode}.csv"), index=False)
    print_flow("selection F (flares): real / time-reversed / scrambled" if not a.tune else "selection F: CONTROLS ONLY", tabs,
               None if a.tune else os.path.join(RES, "cutflow_F.csv"))
    print_flow("selection F by date", tabs_d, None if a.tune else os.path.join(RES, "cutflow_F_by_date.csv"))
    # ---------------- injections: pass fraction of each cut for events that triggered, in bins of trigger S/N
    inj = need(load_inj("inj"), ECOLS)
    fl, m = flow(sel_E(inj, "S_inj", ref="none"))
    inj["pass_E"] = m
    trig = (inj.S_inj >= CUTS["E"]["S_trig"]).values
    rows = OrderedDict()
    for lo, hi in ((8, 15), (15, 30), (30, 60), (60, 120), (120, 1e9)):
        b = trig & (inj.S_inj >= lo).values & (inj.S_inj < hi).values
        rows[f"S {lo}-{hi:g}"] = OrderedDict([("n triggered", int(b.sum()))] + [(k, round(float(v[b].mean()), 3)) for k, v in sel_E(inj, "S_inj", ref="none").items()] + [("ALL", round(float(m[b].mean()), 3))])
    print_flow("PSPL injections: fraction passing EACH cut individually, by trigger S/N", rows)
    flr = load_inj("flare")
    f2 = flr[[c for c in flr.columns if not c.startswith("f_")]].copy()
    for c in flr.columns:
        if c.startswith("f_"): f2[c[2:]] = flr[c]
    f2 = need(f2, FCOLS + ECOLS)
    cF = sel_F(f2, "S_flr_inj", ref="none"); _, mF = flow(cF)
    trig = (f2.S_flr_inj >= CUTS["F"]["S_trig"]).values
    rows = OrderedDict()
    for lo, hi in ((8, 15), (15, 30), (30, 60), (60, 120), (120, 1e9)):
        b = trig & (f2.S_flr_inj >= lo).values & (f2.S_flr_inj < hi).values
        rows[f"S {lo}-{hi:g}"] = OrderedDict([("n triggered", int(b.sum()))] + [(k, round(float(v[b].mean()), 3)) for k, v in cF.items()] + [("ALL", round(float(mF[b].mean()), 3))])
    print_flow("flare injections: fraction passing EACH flare cut individually, by flare trigger S/N", rows)
    # leakage: flares passing E, PSPL events passing F
    fE = need(flr.copy(), ECOLS); _, mEf = flow(sel_E(fE, "S_inj", ref="none"))
    print(f"\nflare injections passing selection E: {int(mEf.sum())} of {len(flr)} ({int((flr.S_inj >= CUTS['E']['S_trig']).sum())} PSPL-triggered)")
    pf = inj[[c for c in inj.columns if not c.startswith("f_")]].copy()
    for c in inj.columns:
        if c.startswith("f_"): pf[c[2:]] = inj[c]
    pf = need(pf, FCOLS + ECOLS); _, mFp = flow(sel_F(pf, "S_flr_inj", ref="none"))
    print(f"PSPL injections passing selection F: {int(mFp.sum())} of {len(inj)} ({int((inj.S_flr_inj >= CUTS['F']['S_trig']).sum())} flare-triggered)")
    ecl = need(load_inj("ecl"), ECOLS); _, mD = flow(sel_E(ecl, "S_neg_inj", ref="none"))
    print(f"eclipse injections passing selection D (= E on inverted flux): {int(mD.sum())} of {len(ecl)} ({int((ecl.S_neg_inj >= CUTS['E']['S_trig']).sum())} triggered)")
    _, mDL = flow(sel_DL(ecl, "S_neg_inj"))
    print(f"eclipse injections passing the loose dip list DL: {int(mDL.sum())} of {len(ecl)} ({int((ecl.S_neg_inj >= CUTS['DL']['S_trig']).sum())} triggered at the DL threshold)")
