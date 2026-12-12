#!/usr/bin/env python
"""Channel B step 5: (a) time-reversal shape control: refit every clean real dip (D0-D9, main) on its time-reversed
light curve and recount the anomaly flags and the fast-ingress / fast-egress split; (b) light-curve figures of every
real and inverted anomaly (A1b or A2) and A3 flag.   b05_reverse_figs.py [lmc|m13] [--nproc 2]
Outputs: results/time_reversed.csv, results/fig_anom/{mode}_{tag}.png
"""
import os, sys, importlib.util, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
spec = importlib.util.spec_from_file_location("diplib", os.path.join(HERE, "b01_diplib.py"))
dl = importlib.util.module_from_spec(spec); spec.loader.exec_module(dl)
FIELD = "m13" if "m13" in sys.argv[1:] else "lmc"; SFX = "" if FIELD == "lmc" else "_m13"
NPROC = int(sys.argv[sys.argv.index("--nproc") + 1]) if "--nproc" in sys.argv else 2
SR = os.path.join(ROOT, "work", "dyson", "chanB", "search" + SFX); RES = os.path.join(ROOT, "work", "dyson", "chanB", "results" + SFX)
CAD_H = (1.9466 if FIELD == "lmc" else 1.3677) / 60; NPH = 12 if FIELD == "lmc" else 6
C = json.load(open(os.path.join(RES, "cuts_used.json")))
_lc = {}


def lc(det, date):
    k = (det, date)
    if k not in _lc: _lc[k] = dict(np.load(os.path.join(SR, f"{det}_d{date}_lc.npz")))
    return _lc[k]


def rev_one(row):
    L = lc(row["det"], int(row["date"])); j = np.where(L["sid"] == int(row["sid"]))[0]
    if not len(j): return None
    z = L["z"][j[0]][::-1].copy(); ne = len(z); ti = np.arange(ne, dtype="f8")
    w = dl.box_widths(ne); tr = dl.box_trigger(z[None, :], w)
    o = dl.evaluate_dip(z, ti, int(tr["i_neg"][0]), int(tr["w_neg"][0]), float(row["sigma"]), w, nphase=NPH)
    if o.get("stage", 1) < 2: return dict(det=row["det"], date=row["date"], sid=row["sid"], rev_stage=1)
    return dict(det=row["det"], date=row["date"], sid=row["sid"], rev_stage=2, rev_dchi2_asym=o["dchi2_asym"], rev_edge_ratio=o["edge_ratio"],
                rev_fast_side=o["fast_side"], rev_dchi2_box_a=o["dchi2_box_a"], rev_dchi2_box_b=o["dchi2_box_b"], rev_d_in=o["d_in"], rev_d_eg=o["d_eg"])


def fig(row, mode, out):
    L = lc(row["det"], int(row["date"])); j = np.where(L["sid"] == int(row["sid"]))[0]
    if not len(j): return
    r = L["r"][j[0]] * (1 if mode == "real" else -1); ne = len(r); ti = np.arange(ne, dtype="f8"); th = ti * CAD_H
    sh = dl.trap_shape(ti, row["t1"], row["d_in"], row["d_flat"], row["d_eg"])
    base = np.nanmedian(r[sh <= 0])
    f, ax = plt.subplots(1, 2, figsize=(13, 3.8))
    for a_, zoom in zip(ax, (False, True)):
        a_.plot(th, 1 + r, "k.", ms=3); a_.plot(th, 1 + base - row["depth_frac"] * sh, "r-", lw=1)
        if zoom:
            T = row["t4"] - row["t1"]; a_.set_xlim((row["t1"] - 1.5 * T) * CAD_H, (row["t4"] + 1.5 * T) * CAD_H)
        a_.set_xlabel("hours from first exposure"); a_.set_ylabel("relative F146 flux" + (" (INVERTED control)" if mode != "real" else ""))
    og = row.get("ogle_id", ""); og = "" if (isinstance(og, float) and np.isnan(og)) else f"  {og} {row.get('subtype', '')} P={row.get('period', '')}"
    ax[0].set_title(f"{row['det']} d{int(row['date'])} sid {int(row['sid'])}  F146 {row['mag']:.2f}  depth {row['depth_frac']:.3f}  T14 {row['T14_h']:.2f} h{og}", fontsize=8)
    ax[1].set_title(f"in {row['d_in']:.1f} / flat {row['d_flat']:.1f} / out {row['d_eg']:.1f} cad;  asym {row['dchi2_asym']:.0f} R {row['edge_ratio']:.1f} ({row['fast_side']});  "
                    f"box a/b {row['dchi2_box_a']:.0f}/{row['dchi2_box_b']:.0f};  A1b {row['A1b']} A2 {row['A2']} A3 {row['A3']}", fontsize=8)
    f.tight_layout(); f.savefig(out, dpi=70); plt.close(f)


if __name__ == "__main__":
    import multiprocessing as mp
    cl = pd.read_csv(os.path.join(RES, "clean_dips_real.csv")); cl = cl[cl.pass_main]
    with mp.get_context("fork").Pool(NPROC) as p:
        rows = [r for r in p.map(rev_one, [r for _, r in cl.iterrows()], chunksize=5) if r]
    rv = pd.DataFrame(rows).merge(cl[["det", "date", "sid", "dchi2_asym", "edge_ratio", "fast_side", "A1b", "A2", "dchi2_box_b"]], on=["det", "date", "sid"])
    rv["rev_A2"] = (rv.rev_dchi2_asym >= C["asym_dchi2"]) & (rv.rev_edge_ratio >= C["asym_ratio"]); rv["rev_A1b"] = rv.rev_dchi2_box_b >= C["box_dchi2"]
    rv.to_csv(os.path.join(RES, "time_reversed.csv"), index=False)
    print(f"time reversal of {len(rv)} clean real dips:")
    print(f"  forward : A2 {int(rv.A2.sum())} (fast ingress {int((rv.A2 & (rv.fast_side == 'in')).sum())}, fast egress {int((rv.A2 & (rv.fast_side == 'eg')).sum())}); A1b {int(rv.A1b.sum())}")
    print(f"  reversed: A2 {int(rv.rev_A2.sum())} (fast ingress {int((rv.rev_A2 & (rv.rev_fast_side == 'in')).sum())}, fast egress {int((rv.rev_A2 & (rv.rev_fast_side == 'eg')).sum())}); A1b {int(rv.rev_A1b.sum())}")
    print(f"  same stars flagged A2 both ways: {int((rv.A2 & rv.rev_A2).sum())}; side mirrored in {int((rv.A2 & rv.rev_A2 & (rv.fast_side != rv.rev_fast_side)).sum())}")
    os.makedirs(os.path.join(RES, "fig_anom"), exist_ok=True)
    for mode in ("real", "inv"):
        f = os.path.join(RES, f"clean_dips_{mode}.csv")
        if not os.path.exists(f): continue
        d = pd.read_csv(f); d = d[d.A1b | d.A2 | d.A3]
        for _, row in d.iterrows():
            fig(row, mode, os.path.join(RES, "fig_anom", f"{mode}_{row['det']}_d{int(row['date'])}_{int(row['sid'])}.png"))
        print(mode, "figures:", len(d))
