#!/usr/bin/env python
"""Channel B step 4: apply the pre-registered cuts D0-D9 and anomaly tests A1-A3
(work/dyson/chanB/cuts_B_2026-12-11.md) to real dips, inverted and scrambled controls and injections.

Outputs (work/dyson/chanB/results/): cutflow.csv, evaluated_{real,inv,scr}.parquet, clean_dips_{mode}.csv,
anomalies_{mode}.csv, injections_all.parquet, eff_*.csv, ogle_shape_control.csv
"""
import os, sys, glob, json
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FIELD = "m13" if "--field=m13" in sys.argv or "m13" in sys.argv[1:] else "lmc"
SFX = "" if FIELD == "lmc" else "_m13"
SR = os.path.join(ROOT, "work", "dyson", "chanB", "search" + SFX); RES = os.path.join(ROOT, "work", "dyson", "chanB", "results" + SFX)
LCDIR = os.path.join(ROOT, "work", FIELD, "lc")
os.makedirs(RES, exist_ok=True)
CAD_H = (1.9466 if FIELD == "lmc" else 1.3677) / 60
C = dict(mag_min=16.0, sat_frac_max=0.1, edge_pix=20, S_box=10.0, dchi2_min=100.0, a_min=3.0, n_in_min=5, t14_max_frac=0.5,
         n_base_min=20, drop2_frac=0.5, dropphase_frac=0.6, mad_out_max=1.3, S_res_max=8.0, S_res_frac=0.25,
         ap_snr_min=3.0, ap_ratio_min=0.35, ap_ratio_max=1.5, n_cluster_max=3, cluster_tol=2, cluster_ratio=1.5,
         edge_short=1.5, edge_tol=2, edge_ends=3, block=216, drift_max=0.5,
         box_dchi2=25.0, asym_dchi2=25.0, asym_ratio=3.0, a3_depth=0.10, a3_flat=0.5, a3_t14_h=2.0)
json.dump(C, open(os.path.join(RES, "cuts_used.json"), "w"), indent=1)
NE = {0: 216, 1: 648} if FIELD == "lmc" else {0: 720, 1: 728}
_ep = {}; _aff = {}


def epochs(det, date):
    k = (det, date)
    if k not in _ep: _ep[k] = pd.read_csv(os.path.join(SR, f"{det}_d{date}_epochs.csv"))
    return _ep[k]


def col(df, name, default=np.nan):
    return df[name] if name in df else pd.Series(default, index=df.index)


def d8_ok(df):
    """Instrumental-step veto."""
    ok = np.ones(len(df), bool)
    for (det, date), g in df.groupby(["det", "date"]):
        ne = NE[date]; ep = epochs(det, date)
        if FIELD == "lmc":
            blocks = np.arange(0, ne + 1, C["block"]) - 0.5
        else:
            blocks = np.array([29.5, 191.5]) if date == 0 else np.arange(91, ne, 91) - 0.5
        bnd = np.concatenate([blocks, np.where(ep.bad.values)[0].astype(float)])
        for which in ("in", "eg"):
            dur = g.d_in.values if which == "in" else g.d_eg.values
            pos = (g.t1.values + 0.5 * g.d_in.values) if which == "in" else (g.t4.values - 0.5 * g.d_eg.values)
            near = np.array([np.min(np.abs(bnd - p)) if np.isfinite(p) else np.inf for p in pos]) <= C["edge_tol"]
            ends = (pos < C["edge_ends"]) | (pos > ne - 1 - C["edge_ends"])
            bad = (dur < C["edge_short"]) & (near | ends)
            ok[df.index.get_indexer(g.index)] &= ~bad
    return ok


def drift_pix(df):
    out = np.full(len(df), np.nan)
    for (det, date), g in df.groupby(["det", "date"]):
        k = (det, date)
        if k not in _aff: _aff[k] = pd.read_csv(os.path.join(LCDIR, f"{det}_d{date}_exposures.csv"))
        inf = _aff[k]; ne = len(inf); ii = np.arange(ne)
        x = g.x.values - 2044; y = g.y.values - 2044; pos = []
        for e in (g.t1.values, g.t4.values):
            e = np.clip(np.nan_to_num(e), 0, ne - 1)
            f = lambda c: np.interp(e, ii, inf[c].values)
            pos.append((f("sx") + f("axx") * x + f("axy") * y, f("sy") + f("ayx") * x + f("ayy") * y))
        d = np.hypot(pos[1][0] - pos[0][0], pos[1][1] - pos[0][1]); d[~np.isfinite(g.t1.values)] = np.nan
        out[df.index.get_indexer(g.index)] = d
    return out


def cluster_count(df, mask, ref=None, refmask=None):
    n = np.zeros(len(df), int)
    if ref is None: ref, refmask = df, mask
    R = ref[refmask]
    for (det, date), g in df[mask].groupby(["det", "date"]):
        r = R[(R.det == det) & (R.date == date)]
        if not len(r): continue
        for idx, row in g.iterrows():
            sep = np.hypot((r.ra.values - row.ra) * np.cos(np.radians(row.dec)), r.dec.values - row.dec) * 3600
            hr = np.maximum(r.T14.values, 1e-3) / max(row.T14, 1e-3)
            c = (np.abs(r.tc.values - row.tc) <= C["cluster_tol"]) & (hr <= C["cluster_ratio"]) & (hr >= 1 / C["cluster_ratio"]) & (sep > 5.0)
            n[df.index.get_loc(idx)] = int(c.sum())
    return n


def apply_cuts(df, ref=None, refmask=None, use_d9=True):
    f = lambda s: np.asarray(pd.Series(s).fillna(False), bool)
    ne = df.date.map(NE).values
    c = {}
    c["D0 quality (mag, edge, saturation)"] = f((df.mag >= C["mag_min"]) & (df.sat_frac <= C["sat_frac_max"]) & (df.x > C["edge_pix"]) &
                                                (df.x < 4088 - C["edge_pix"]) & (df.y > C["edge_pix"]) & (df.y < 4088 - C["edge_pix"]))
    c["D1 box trigger S>=10"] = f(df.S_box >= C["S_box"])
    c["D2 trapezoid fit (dchi2, depth>=3 sigma, n_in, T14)"] = f((col(df, "dchi2") >= C["dchi2_min"]) & (col(df, "a") >= C["a_min"]) &
                                                                 (col(df, "n_in") >= C["n_in_min"]) & (col(df, "T14") <= C["t14_max_frac"] * ne))
    c["D3 baseline before and after"] = f((col(df, "n_before") >= C["n_base_min"]) & (col(df, "n_after") >= C["n_base_min"]))
    c["D4 not few points / dither comb"] = f((col(df, "dchi2_drop2") >= C["drop2_frac"] * col(df, "dchi2")) &
                                             (col(df, "dchi2_dropphase") >= C["dropphase_frac"] * col(df, "dchi2")))
    smax = np.maximum(C["S_res_max"], C["S_res_frac"] * df.S_box)
    c["D5 flat baseline, single dip"] = f((col(df, "mad_out") <= C["mad_out_max"]) & (col(df, "S_res_pos") < smax) & (col(df, "S_res_neg") < smax))
    c["D6 aperture confirmation"] = f((col(df, "ap_snr") >= C["ap_snr_min"]) & (col(df, "ap_ratio") >= C["ap_ratio_min"]) & (col(df, "ap_ratio") <= C["ap_ratio_max"]))
    m = np.ones(len(df), bool)
    for v in c.values(): m &= v
    ncl = cluster_count(df, m, ref, refmask)
    c["D7 simultaneous-cluster veto"] = ncl < C["n_cluster_max"]
    has = np.isfinite(col(df, "t1").values.astype(float))
    d8 = np.zeros(len(df), bool)
    if has.any(): d8[has] = d8_ok(df[has])
    c["D8 instrumental-step veto"] = d8
    drift = np.full(len(df), np.nan)
    if has.any(): drift[has] = drift_pix(df[has])
    if use_d9 and FIELD == "lmc":
        c["D9 (date A) drift across T14"] = f((df.date.values != 0) | (drift <= C["drift_max"]))
    return c, ncl, drift


def anomaly_flags(df):
    f = lambda s: np.asarray(pd.Series(s).fillna(False), bool)
    df["A1a"] = f(col(df, "dchi2_box_a") >= C["box_dchi2"])
    df["A1b"] = f(col(df, "dchi2_box_b") >= C["box_dchi2"])
    df["A2"] = f((col(df, "dchi2_asym") >= C["asym_dchi2"]) & (col(df, "edge_ratio") >= C["asym_ratio"]))
    df["A1b_only"] = df.A1b & ~f(col(df, "dchi2_asym") >= C["asym_dchi2"])
    df["T14_h"] = col(df, "T14") * CAD_H
    df["A3"] = f((col(df, "depth_frac") >= C["a3_depth"]) & (col(df, "flat_frac") >= C["a3_flat"]) & (df.T14_h >= C["a3_t14_h"]))
    return df


def load(mode):
    fs = sorted(glob.glob(os.path.join(SR, f"*_{mode}.parquet")))
    d = [pd.read_parquet(f) for f in fs]
    d = [x for x in d if len(x)]
    return pd.concat(d, ignore_index=True) if d else pd.DataFrame()


def main():
    rows = {}; keep = {}
    for mode in ("real", "inv", "scr"):
        df = load(mode)
        if not len(df): continue
        for variant, use_d9 in (("main", True), ("noD9", False)):
            c, ncl, drift = apply_cuts(df, use_d9=use_d9)
            m = np.ones(len(df), bool)
            for name, v in c.items():
                m &= v
                for date in (0, 1):
                    rows.setdefault((variant, name), {})[(mode, "AB"[date])] = int((m & (df.date.values == date)).sum())
            df["pass_" + variant] = m
            if variant == "main":
                df["n_cluster"] = ncl; df["drift_pix"] = drift
                for name, v in c.items(): df["c_" + name.split()[0]] = v
        df = anomaly_flags(df)
        for variant in ("main", "noD9"):
            for fl in ("A1a", "A1b", "A1b_only", "A2", "A1b or A2", "A3"):
                mm = (df.A1b | df.A2) if fl == "A1b or A2" else df[fl]
                for date in (0, 1):
                    rows.setdefault((variant, "   anomaly " + fl), {})[(mode, "AB"[date])] = int((df["pass_" + variant] & mm & (df.date.values == date)).sum())
        keep[mode] = df
        df.to_parquet(os.path.join(RES, f"evaluated_{mode}.parquet"))
    cf = pd.DataFrame(rows).T
    cf = cf.reindex(columns=[(m, d) for m in ("real", "inv", "scr") for d in "AB"]).fillna(0).astype(int)
    cf.to_csv(os.path.join(RES, "cutflow.csv"))
    pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200); pd.set_option("display.max_columns", 40)
    print("triggers evaluated:", {m: len(d) for m, d in keep.items()})
    print(cf.to_string())
    # OGLE match for real dips
    if FIELD == "lmc":
        om = pd.read_csv(os.path.join(ROOT, "work", "lmc", "results", "ogle_match.csv"))[["det", "date", "sid", "ogle_id", "cls", "subtype", "period"]]
    else:
        om = pd.DataFrame(dict(det=pd.Series(dtype=str), date=pd.Series(dtype=int), sid=pd.Series(dtype=int), ogle_id=pd.Series(dtype=str),
                               cls=pd.Series(dtype=str), subtype=pd.Series(dtype=str), period=pd.Series(dtype=float)))
    outc = ["det", "date", "sid", "ra", "dec", "mag", "sigma", "S_box", "depth_frac", "e_depth_frac", "T14_h", "d_in", "d_eg", "d_flat", "f_in", "f_eg",
            "flat_frac", "tc", "t1", "t4", "dchi2", "dchi2_asym", "edge_ratio", "fast_side", "dchi2_box_a", "dchi2_box_b", "fmin_a", "fmin_b",
            "ap_snr", "ap_ratio", "cdx", "cdy", "cdx_sig", "cdy_sig", "mad_out", "S_res_pos", "S_res_neg", "nn", "n_cluster", "drift_pix",
            "A1a", "A1b", "A1b_only", "A2", "A3", "pass_main", "pass_noD9"]
    for mode, df in keep.items():
        s = df[df.pass_noD9].copy()
        if mode == "real": s = s.merge(om, on=["det", "date", "sid"], how="left")
        cols = [c for c in outc + ["ogle_id", "cls", "subtype", "period"] if c in s]
        s[cols].sort_values("dchi2", ascending=False).to_csv(os.path.join(RES, f"clean_dips_{mode}.csv"), index=False)
        an = s[s.A1b | s.A2]
        an[cols].sort_values("dchi2", ascending=False).to_csv(os.path.join(RES, f"anomalies_{mode}.csv"), index=False)
        print(f"\n{mode}: clean dips (noD9) {len(s)}; main {int(s.pass_main.sum())}; anomalies A1b|A2 main {int((s.pass_main & (s.A1b | s.A2)).sum())}")
        if mode == "real":
            for nm, sub in (("all clean (main)", s[s.pass_main]), ("OGLE ecl", s[s.pass_main & (s.cls == "ecl")]), ("OGLE other", s[s.pass_main & s.ogle_id.notna() & (s.cls != "ecl")]),
                            ("no OGLE", s[s.pass_main & s.ogle_id.isna()])):
                print(f"  {nm:18s} n={len(sub):5d} A1a={int(sub.A1a.sum()):4d} A1b={int(sub.A1b.sum()):4d} A1b_only={int(sub.A1b_only.sum()):4d} A2={int(sub.A2.sum()):4d} "
                      f"(fast ingress {int((sub.A2 & (sub.fast_side == 'in')).sum())}, fast egress {int((sub.A2 & (sub.fast_side == 'eg')).sum())}) A3={int(sub.A3.sum())}")
            sc = s[s.pass_main & s.ogle_id.notna()]
            sc[cols].to_csv(os.path.join(RES, "ogle_shape_control.csv"), index=False)
    # ---------------- injections
    fs = sorted(glob.glob(os.path.join(SR, "*_inj.parquet")))
    if fs and "real" in keep:
        inj = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
        real = keep["real"]
        for variant, use_d9 in (("main", True), ("noD9", False)):
            c, ncl, drift = apply_cuts(inj, ref=real, refmask=real["pass_" + variant].values, use_d9=use_d9)
            m = inj.qual_inj.fillna(False).values.astype(bool)
            for name, v in c.items():
                m = m & v
                if variant == "main": inj["c_" + name.split()[0]] = m.copy()
            inj["pass_" + variant] = m
        inj = anomaly_flags(inj)
        inj["det_anom"] = inj.pass_main & (inj.A1b | inj.A2)
        inj.to_parquet(os.path.join(RES, "injections_all.parquet"))
        inj["contained"] = (inj.tc_inj - 0.5 * inj.T14_inj >= 20) & (inj.tc_inj + 0.5 * inj.T14_inj <= inj.date.map(NE) - 21) & (inj.T14_inj <= 0.5 * inj.date.map(NE))
        dbin = [0.01, 0.02, 0.05, 0.10, 0.20, 0.50]; tbin = [10 / 60, 0.5, 1, 2, 4, 6.3, 10.0]
        inj["dbin"] = pd.cut(inj.depth_inj, dbin); inj["tbin"] = pd.cut(inj.T14_inj_h, tbin)
        print("\ninjections:", len(inj), inj.groupby(["date", "kind"]).size().to_dict())
        steps = [c_ for c_ in inj.columns if c_.startswith("c_D")]
        print("injection cut flow (date B, all kinds, cumulative fraction of injected):")
        b = inj[inj.date == 1]
        print("  " + "  ".join(f"{s_[2:]}={b[s_].mean():.3f}" for s_ in steps))
        out = []
        for date in (1, 0):
            for kind in ("box", "asym", "sphere"):
                for variant in ("main", "noD9"):
                    g = inj[(inj.date == date) & (inj.kind == kind)]
                    if not len(g): continue
                    p = g["pass_" + variant]
                    an = p & (g.A1b | g.A2)
                    t = g.assign(clean=p, anom=an, a1b=p & g.A1b, a2=p & g.A2).groupby(["dbin", "tbin"], observed=False).agg(
                        n=("clean", "size"), clean=("clean", "mean"), anom=("anom", "mean"), a1b=("a1b", "mean"), a2=("a2", "mean")).reset_index()
                    t["date"] = "AB"[date]; t["kind"] = kind; t["variant"] = variant; out.append(t)
                    if variant == "main" or date == 0:
                        print(f"\n  date {'AB'[date]} kind {kind} [{variant}]: n={len(g)} clean={p.mean():.3f} anomalous(A1b|A2)={an.mean():.3f} (A1b {(p & g.A1b).mean():.3f}, A2 {(p & g.A2).mean():.3f}); "
                              f"contained only: n={int(g.contained.sum())} clean={p[g.contained].mean():.3f} anom={an[g.contained].mean():.3f}")
                        pv = t.pivot(index="dbin", columns="tbin", values="anom" if kind != "sphere" else "clean").round(2)
                        print(f"   {'anomaly-detection' if kind != 'sphere' else 'clean-dip'} efficiency, rows depth, cols T14 [h]:"); print(pv.to_string())
                        if kind == "sphere":
                            print("   false-anomaly rate of sphere injections among clean:", f"{an.sum()}/{int(p.sum())}")
        pd.concat(out).to_csv(os.path.join(RES, "eff_depth_T14.csv"), index=False)


if __name__ == "__main__":
    main()
