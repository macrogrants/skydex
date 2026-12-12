#!/usr/bin/env python
"""Apply the pre-registered cuts (work/exoplanet/PREREG_2026-12-11.md, section 5) to the search output of one
data set: cut flow for real dips and for the three controls (real brightenings = inverted; scrambled dips;
scrambled brightenings), threshold from the controls, injection efficiency, and (only with --unblind) the list
of real survivors.

  06_select.py <ds> [--unblind] [--sthr X --bthr Y]
Outputs: work/exoplanet/results/<ds>_cutflow_se.csv, _cutflow_bls.csv, _thresholds.json, _controls_*.csv,
         _survivors_se.csv, _survivors_bls.csv (unblind only), _inj_eval.parquet
"""
import os, sys, glob, json, argparse
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from tlib import *

RES = os.path.join(WORK, "results")
POPS = {"m13": {"m13_ms": "M13 main sequence", "field": "field dwarfs (M13 field)"},
        "lmc": {"fg": "foreground dwarfs (LMC field)"},
        "s1092": {"field": "field stars (1092)"}}
DITHER_H = 72 * 82.0635 / 3600.0


def load(ds, kind="real"):
    fs = sorted(glob.glob(os.path.join(WORK, "search", ds, f"*_{kind}.parquet")))
    d = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    tg = pd.read_parquet(os.path.join(WORK, "targets", f"{ds}.parquet"))
    keep = [c for c in ("det", "date", "sid", "pop", "rstar", "rstar_ferr", "r_method", "rho_sun", "mstar", "r_arcmin", "source_id",
                        "phot_g_mean_mag", "bp_rp", "parallax", "parallax_error", "col", "ogle_ecl", "ogle_period", "sample") if c in tg]
    d = d.merge(tg[keep], on=["det", "date", "sid"], how="left")
    p = d["pop"].astype(str)
    if ds == "m13":
        d["tpop"] = np.where(p == "m13_ms", "m13_ms", np.where(p.isin(["field_gaia", "field_colour"]), "field", "none"))
    elif ds == "lmc":
        d["tpop"] = np.where(p.isin(["fg_gaia", "fg_colour"]), "fg", "none")
    else:
        d["tpop"] = np.where(p == "field", "field", "none")
    return d


NOEXT = False          # post-hoc variant (--noext): keep stars flagged extended in the reference catalogue


def star_ok(d, ne_by_set):
    ne = d.set_index(["det", "date"]).index.map(ne_by_set).values
    v = d.nvalid.values >= 0.85 * ne
    return v if NOEXT else (v & ~d.is_extended.values.astype(bool))


def cluster_count(d, pre, sthr=6.0, tol=0.25):
    """Number of other stars of the same set with an event of S >= sthr centred within tol hours; and the
    chance expectation N6 * 2 tol / T."""
    ncl = np.zeros(len(d), "i4"); nexp = np.zeros(len(d), "f4"); n6 = np.zeros(len(d), "i4")
    S = d[pre + "S"].values; t0 = d[pre + "t0"].values
    for (det, date), idx in d.groupby(["det", "date"]).indices.items():
        ev = idx[S[idx] >= sthr]
        te = np.sort(t0[ev])
        T = max(t0[idx].max() - t0[idx].min(), 1.0)
        c = np.searchsorted(te, t0[idx] + tol, side="right") - np.searchsorted(te, t0[idx] - tol, side="left")
        ncl[idx] = c - (S[idx] >= sthr)
        nexp[idx] = len(ev) * 2 * tol / T; n6[idx] = len(ev)
    return ncl, nexp, n6


def se_cuts(d, pre, opp, thr):
    """Boolean pass arrays for cuts S1..S10 of the single-event search.  pre: column prefix of the sample
    (e.g. 'se_dip_'), opp: prefix of the opposite-sign statistic of the same series (uniqueness)."""
    g = lambda k: d[pre + k].values
    depth = g("dip") * d.sigma.values
    with np.errstate(all="ignore"):
        ratio = g("dip_alt") / depth
    ncl, nexp, n6 = cluster_count(d, pre)
    cuts = dict(
        S1=g("S") >= thr,
        S2=g("nin") >= 8,
        S3=g("frac_low") >= 0.75,
        S4=g("S_drop2") >= 0.7 * g("Sw"),
        S5=(g("S_alt") >= 3) & (ratio >= 0.5) & (ratio <= 2.0),
        S6=g("oppfar") <= 0.6 * g("S"),
        S7=g("rn") <= 2.0,
        S8=(np.abs(g("S_dx")) < 4) & (np.abs(g("S_dy")) < 4),
        S9=np.where(n6 > 200, ncl <= 2 + 5 * nexp, ncl <= 2),
        S10=np.abs(g("slope")) <= 0.5)
    return cuts, depth, ncl


def bls_cuts(d, pre, opp, thr, ds):
    g = lambda k: d[pre + k].values
    depth = g("dip") * d.sigma.values
    with np.errstate(all="ignore"):
        ratio = g("dip_alt") / depth
    P = g("P")
    inst = np.zeros(len(d), bool)
    if ds == "m13":
        for k in range(1, 5):
            for j in range(1, 5):
                inst |= (np.abs(P / (DITHER_H * k / j) - 1) < 0.015) & (d.date.values == 0)
    # period clustering within a set
    npc = np.zeros(len(d), "i4")
    S = g("S")
    for (det, date), idx in d.groupby(["det", "date"]).indices.items():
        ev = idx[S[idx] >= 7.0]
        lp = np.sort(np.log(P[ev]))
        c = np.searchsorted(lp, np.log(P[idx]) + 0.005, side="right") - np.searchsorted(lp, np.log(P[idx]) - 0.005, side="left")
        npc[idx] = c - (S[idx] >= 7.0)
    cuts = dict(
        B1=S >= thr,
        B2=(g("ntr_sig") >= 2) & (g("dom") <= 0.8),
        B3=(g("S_alt") >= 3) & (ratio >= 0.5) & (ratio <= 2.0),
        B4=~inst & (npc <= 2),
        B5=d[opp + "S"].values <= 0.7 * S)
    return cuts, depth, npc


def flow(cuts, base, order):
    out = []; m = base.copy()
    out.append(int(m.sum()))
    for k in order:
        m &= np.nan_to_num(cuts[k]).astype(bool); out.append(int(m.sum()))
    return out, m


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("ds"); ap.add_argument("--unblind", action="store_true")
    ap.add_argument("--sthr", type=float, default=None); ap.add_argument("--bthr", type=float, default=None)
    ap.add_argument("--noext", action="store_true", help="post-hoc variant: do not apply the extended-flag star cut; outputs get the suffix _noext")
    a = ap.parse_args(); ds = a.ds
    global NOEXT, RES
    if a.noext:
        NOEXT = True; RES = os.path.join(RES, "noext")
    os.makedirs(RES, exist_ok=True)
    d = load(ds)
    ne_by_set = {}
    for f in glob.glob(os.path.join(WORK, "search", ds, "*.done")):
        b = os.path.basename(f)[:-5]; ne_by_set[(b[:5], int(b[7]))] = json.load(open(f))["ne"]
    ok = star_ok(d, ne_by_set)
    pops = list(POPS[ds])
    samples = {"real_dip": ("se_dip_", "se_pos_"), "real_brightening": ("se_pos_", "se_dip_"),
               "scr_dip": ("scr_se_dip_", "scr_se_pos_"), "scr_brightening": ("scr_se_pos_", "scr_se_dip_")}
    order = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10"]
    print(f"{ds}: {len(d)} searched light curves; star-level cuts pass {int(ok.sum())}; by target population:",
          {p: int((ok & (d.tpop == p)).sum()) for p in pops}, "non-target", int((ok & (d.tpop == "none")).sum()))
    # ---- control counts versus threshold (target populations), every other cut applied
    grid = np.arange(7.0, 12.01, 0.5)
    rows = []
    allc = {}
    for sname, (pre, opp) in samples.items():
        c, depth, ncl = se_cuts(d, pre, opp, 0.0)
        allc[sname] = (c, depth, ncl)
        others = np.ones(len(d), bool)
        for k in order[1:]: others &= np.nan_to_num(c[k]).astype(bool)
        for p in pops + ["none"]:
            base = ok & (d.tpop.values == p) & others
            for thr in grid:
                rows.append(dict(sample=sname, pop=p, thr=thr, n=int((base & (d[pre + "S"].values >= thr)).sum())))
    ct = pd.DataFrame(rows).pivot_table(index=["pop", "thr"], columns="sample", values="n").astype(int)
    ct.to_csv(os.path.join(RES, f"{ds}_controls_se.csv"))
    ctrl = ["real_brightening", "scr_dip", "scr_brightening"]
    show = (lambda x: x) if (a.unblind or a.sthr is not None) else (lambda x: x[ctrl] if isinstance(x.columns, pd.Index) and "scr_dip" in x.columns else x.loc[ctrl])
    print("\nSingle events passing S2-S10, versus S threshold (real dips are hidden until the thresholds are frozen and passed with --sthr/--bthr):")
    print(show(ct).to_string())
    istgt = np.isin(d.tpop.values, pops)
    sthr = a.sthr
    if sthr is None:
        sthr = 12.0
        for thr in grid:
            n_inv = sum(ct.loc[(p, thr), "real_brightening"] for p in pops); n_scr = sum(ct.loc[(p, thr), "scr_dip"] for p in pops)
            if n_inv <= 1 and n_scr <= 1: sthr = float(thr); break
    # ---- cut flow at the threshold
    fl = {}
    for sname, (pre, opp) in samples.items():
        c, depth, ncl = allc[sname]
        c = dict(c); c["S1"] = d[pre + "S"].values >= sthr
        for p in pops:
            fl[(sname, p)], _ = flow(c, ok & (d.tpop.values == p), order)
    cf = pd.DataFrame(fl, index=["stars"] + order).T
    cf.to_csv(os.path.join(RES, f"{ds}_cutflow_se.csv"))
    print(f"\nSingle-event cut flow at S_thr = {sthr}:"); print(show(cf).to_string())

    # ---- BLS
    bs = {"real_dip": ("bls_dip_", "bls_pos_"), "real_brightening": ("bls_pos_", "bls_dip_"),
          "scr_dip": ("scr_bls_dip_", "scr_bls_pos_"), "scr_brightening": ("scr_bls_pos_", "scr_bls_dip_")}
    border = ["B1", "B2", "B3", "B4", "B5"]
    bgrid = np.arange(8.0, 14.01, 0.5); rows = []; allb = {}
    for sname, (pre, opp) in bs.items():
        c, depth, npc = bls_cuts(d, pre, opp, 0.0, ds); allb[sname] = (c, depth, npc)
        others = np.ones(len(d), bool)
        for k in border[1:]: others &= np.nan_to_num(c[k]).astype(bool)
        for p in pops + ["none"]:
            base = ok & (d.tpop.values == p) & others
            for thr in bgrid:
                rows.append(dict(sample=sname, pop=p, thr=thr, n=int((base & (d[pre + "S"].values >= thr)).sum())))
    bt = pd.DataFrame(rows).pivot_table(index=["pop", "thr"], columns="sample", values="n").astype(int)
    bt.to_csv(os.path.join(RES, f"{ds}_controls_bls.csv"))
    print("\nPeriodic signals passing B2-B5, versus S_bls threshold:"); print(show(bt).to_string())
    bthr = a.bthr
    if bthr is None:
        bthr = 14.0
        for thr in bgrid:
            n_inv = sum(bt.loc[(p, thr), "real_brightening"] for p in pops); n_scr = sum(bt.loc[(p, thr), "scr_dip"] for p in pops)
            if n_inv <= 1 and n_scr <= 1: bthr = float(thr); break
    fl = {}
    for sname, (pre, opp) in bs.items():
        c, depth, npc = allb[sname]; c = dict(c); c["B1"] = d[pre + "S"].values >= bthr
        for p in pops:
            fl[(sname, p)], _ = flow(c, ok & (d.tpop.values == p), border)
    bf = pd.DataFrame(fl, index=["stars"] + border).T
    bf.to_csv(os.path.join(RES, f"{ds}_cutflow_bls.csv"))
    print(f"\nPeriodic cut flow at S_thr,bls = {bthr}:"); print(show(bf).to_string())
    json.dump(dict(ds=ds, sthr=sthr, bthr=bthr, n_star_ok={p: int((ok & (d.tpop == p)).sum()) for p in pops}),
              open(os.path.join(RES, f"{ds}_thresholds.json"), "w"))

    # ---- injections through the same cuts
    fi = sorted(glob.glob(os.path.join(WORK, "search", ds, "*_inj.parquet")))
    if fi:
        I = pd.concat([pd.read_parquet(f) for f in fi], ignore_index=True)
        I = I.merge(d[["det", "date", "sid", "tpop", "rstar", "rstar_ferr", "nvalid", "is_extended", "se_pos_S", "bls_pos_S"]].rename(
            columns={"se_pos_S": "real_se_pos_S", "bls_pos_S": "real_bls_pos_S"}), on=["det", "date", "sid"], how="left")
        I["ok"] = star_ok(I, ne_by_set)
        # cluster / period-cluster counts against the REAL events of the set
        c, depth, _ = se_cuts(I, "se_dip_", "se_pos_", sthr)
        S6r = d[ok & (d.se_dip_S >= 6)][["det", "date", "se_dip_t0"]]
        ncl = np.zeros(len(I), "i4")
        for (det, date), idx in I.groupby(["det", "date"]).indices.items():
            te = np.sort(S6r[(S6r.det == det) & (S6r.date == date)].se_dip_t0.values)
            ncl[idx] = np.searchsorted(te, I.se_dip_t0.values[idx] + 0.25, side="right") - np.searchsorted(te, I.se_dip_t0.values[idx] - 0.25, side="left")
        c["S9"] = ncl <= 2
        m = I.ok.values.copy()
        for k in order: m &= np.nan_to_num(c[k]).astype(bool)
        ph = (I.se_dip_t0 - I.inj_t0) / (I.inj_P * 24); dt = (ph - np.round(ph)) * I.inj_P * 24
        I["se_match"] = (np.abs(dt) < 0.5 * np.maximum(I.inj_dur, I.se_dip_D) + 0.2).values
        I["se_rec"] = m & I.se_match.values
        I["se_depth"] = depth
        for k in order: I["pass_" + k] = np.nan_to_num(c[k]).astype(bool)
        cb, depthb, _ = bls_cuts(I, "bls_dip_", "bls_pos_", bthr, ds)
        # B4 for injections: instrumental-period test as for real stars, but the same-period count is taken against the
        # REAL periodic signals of the set (injected stars must not count each other as a cluster)
        inst = np.zeros(len(I), bool)
        if ds == "m13":
            for k in range(1, 5):
                for j in range(1, 5):
                    inst |= (np.abs(I.bls_dip_P.values / (DITHER_H * k / j) - 1) < 0.015) & (I.date.values == 0)
        R7 = d[ok & (d.bls_dip_S >= 7.0)][["det", "date", "bls_dip_P"]]
        npc = np.zeros(len(I), "i4"); lpi = np.log(I.bls_dip_P.values)
        for (det, date), idx in I.groupby(["det", "date"]).indices.items():
            lp = np.sort(np.log(R7[(R7.det == det) & (R7.date == date)].bls_dip_P.values))
            npc[idx] = np.searchsorted(lp, lpi[idx] + 0.005, side="right") - np.searchsorted(lp, lpi[idx] - 0.005, side="left")
        cb["B4"] = ~inst & (npc <= 2)
        for k in border: I["pass_" + k] = np.nan_to_num(cb[k]).astype(bool)
        mb = I.ok.values.copy()
        for k in border: mb &= np.nan_to_num(cb[k]).astype(bool)
        pr = I.bls_dip_P / (I.inj_P * 24)
        I["bls_match"] = ((np.abs(pr - 1) < 0.03) | (np.abs(pr - 2) < 0.06) | (np.abs(pr - 0.5) < 0.015)).values
        I["bls_rec"] = mb & I.bls_match.values
        I["rec"] = I.se_rec | I.bls_rec
        I.to_parquet(os.path.join(RES, f"{ds}_inj_eval.parquet"))
        print(f"\ninjections: {len(I)}; recovered single {int(I.se_rec.sum())}, periodic {int(I.bls_rec.sum())}, either {int(I.rec.sum())}")

    if a.unblind:
        for sname, pre, opp, cutsf, od, thr, out in (("se", "se_dip_", "se_pos_", se_cuts, order, sthr, "survivors_se"),
                                                     ("bls", "bls_dip_", "bls_pos_", None, border, bthr, "survivors_bls")):
            if sname == "se":
                c, depth, extra = se_cuts(d, pre, opp, thr)
            else:
                c, depth, extra = bls_cuts(d, pre, opp, thr, ds)
            m = ok.copy()
            for k in od: m &= np.nan_to_num(c[k]).astype(bool)
            sv = d[m].copy(); sv["depth"] = depth[m]; sv["n_cluster"] = extra[m]
            sv["r_comp_rj"] = sv.rstar * np.sqrt(np.clip(sv.depth, 0, None)) * RSUN_RJ
            cols = [c_ for c_ in sv.columns if not c_.startswith("scr_")]
            sv[cols].sort_values(pre + "S", ascending=False).to_csv(os.path.join(RES, f"{ds}_{out}.csv"), index=False)
            print(f"\n{sname}: {len(sv)} real survivors (all populations); target populations: ", sv.tpop.value_counts().to_dict())


if __name__ == "__main__":
    main()
