"""Run the pre-registered transient (T) and flux-change (F) selections plus controls for one field.
usage (from the project root):  03_select.py <field>      field in fields.FIELDS
outputs in work/transients/<field>/:
   counts.csv        one row per (comparison, filter): n tested, n class A, n class B, n flux-change
   cand_T.parquet    all transient-channel rows of all comparisons (real and control), per filter
   cand_F.parquet    all flux-change rows
   tiers.csv         cross-filter merged candidates per comparison with tier (1: >=2 filters, 2: one filter)"""
import sys, os, itertools, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tlib
from fields import FIELDS

def comparisons(epochs, pairs=None):
    """epochs: ordered list of epoch labels. halves are 'a','b'. returns list of (name, kind, S_sel, R_sel, relax)
    where *_sel is a list of (epoch, half)"""
    out = []
    for e1, e2 in (pairs or [(epochs[i], epochs[j]) for i, j in itertools.combinations(range(len(epochs)), 2)]):
        all1 = [(e1, "a"), (e1, "b")]; all2 = [(e2, "a"), (e2, "b")]
        out.append(("appear_%s_vs_%s" % (e2, e1), "real", all2, all1, False))
        out.append(("disappear_%s_vs_%s" % (e1, e2), "real", all1, all2, False))
        for k, (S, R) in enumerate([([(e1, "a"), (e2, "a")], [(e1, "b"), (e2, "b")]), ([(e1, "b"), (e2, "b")], [(e1, "a"), (e2, "a")]),
                                    ([(e1, "a"), (e2, "b")], [(e1, "b"), (e2, "a")]), ([(e1, "b"), (e2, "a")], [(e1, "a"), (e2, "b")])]):
            out.append(("scramble%d_%s_%s" % (k, e1, e2), "ctrl_scramble", S, R, False))
    for e in (epochs if pairs is None else sorted({x for p in pairs for x in p})):
        out.append(("same_%s_a_vs_b" % e, "ctrl_same_epoch", [(e, "a")], [(e, "b")], True))
        out.append(("same_%s_b_vs_a" % e, "ctrl_same_epoch", [(e, "b")], [(e, "a")], True))
    return out

def main(field):
    cfg = FIELDS[field]; out = "work/transients/%s" % field; os.makedirs(out, exist_ok=True)
    ex = tlib.load_exposure_table(cfg["progs"])
    ex["epoch"], ex["half"] = zip(*[cfg["label"](r) for r in ex.itertuples()])
    ex = ex[ex.epoch.notna()].copy()
    ex.to_csv(out + "/exposures_labeled.csv", index=False)
    pix = dict(zip(ex.exp, ex.pixset)); prog_of = dict(zip(ex.exp, ex.prog))
    fp = tlib.load_footprints(cfg["progs"], cfg["ra0"], cfg["dec0"])
    comps = comparisons(cfg["epochs"], cfg.get("pairs"))
    counts = []; T = []; F = []
    for filt in cfg["filters"]:
        e = ex[ex.filt == filt]
        d = tlib.load_catalogs(prog_of, list(e.exp), filt, cfg["ra0"], cfg["dec0"])
        print(filt, len(e), "exposures", len(d), "rows", int(d.good.sum()), "good", flush=True)
        for name, kind, Ssel, Rsel, relax in comps:
            S = list(e[[(a, b) in Ssel for a, b in zip(e.epoch, e.half)]].exp); R = list(e[[(a, b) in Rsel for a, b in zip(e.epoch, e.half)]].exp)
            if not S or not R: continue
            # relax the pixel-set rule only if the half has a single pixel set per sky position (undithered visit)
            mp = 2
            if relax and cfg.get("same_epoch_relax", False): mp = 1
            c, nt = tlib.select_transient(d, S, R, filt, fp, pix, min_pixsets=mp)
            f, nf = tlib.select_fluxchange(d, S, R, pix, min_pixsets=mp) if ("F" in cfg.get("channels", "TF") and (kind != "real" or name.startswith("appear"))) else (pd.DataFrame(), 0)
            nA = int((c.cls == "A").sum()) if len(c) else 0; nB = int((c.cls == "B").sum()) if len(c) else 0
            counts.append(dict(comparison=name, kind=kind, filt=filt, nS=len(S), nR=len(R), min_pixsets=mp, n_tested=nt, n_A=nA, n_B=nB,
                               n_fc_tested=nf, n_fc=len(f), n_fc_brighter=int((f.sig > 0).sum()) if len(f) else 0, n_fc_fainter=int((f.sig < 0).sum()) if len(f) else 0))
            if len(c): T.append(c.assign(comparison=name, kind=kind, filt=filt))
            if len(f): F.append(f.assign(comparison=name, kind=kind, filt=filt))
        del d
    counts = pd.DataFrame(counts); counts.to_csv(out + "/counts.csv", index=False)
    T = pd.concat(T, ignore_index=True) if T else pd.DataFrame(); F = pd.concat(F, ignore_index=True) if F else pd.DataFrame()
    for t in (T, F):
        if len(t): t["ra"], t["dec"] = tlib.tan_deproject(t.xi, t.eta, cfg["ra0"], cfg["dec0"])
    T.to_parquet(out + "/cand_T.parquet"); F.to_parquet(out + "/cand_F.parquet")
    # cross-filter tiers
    rows = []
    for chan, t in (("T", T), ("F", F)):
        if not len(t): continue
        for (name, kind), c in t.groupby(["comparison", "kind"]):
            if chan == "F":
                # split by sign so tier 1 needs the same sign in >=2 filters
                parts = [("brighter", c[c.sig > 0]), ("fainter", c[c.sig < 0])]
            else:
                parts = [("", c)]
            for tag, cc in parts:
                if not len(cc): continue
                m = tlib.merge_filters({f: g for f, g in cc.groupby("filt")})
                for gid, g in m.groupby("grp"):
                    rows.append(dict(channel=chan, comparison=name, kind=kind, sign=tag, ra=g.ra.mean(), dec=g.dec.mean(), xi=g.xi.mean(), eta=g.eta.mean(),
                                     nfilt=g.filt.nunique(), filters=",".join(sorted(set(g.filt))),
                                     cls="".join(sorted(set(g.cls))) if chan == "T" else "",
                                     dR_min=g.dR.min() if chan == "T" else np.nan,
                                     best_sn=g.sn_med.max() if chan == "T" else np.abs(g.sig).max(),
                                     dmag=np.nan if chan == "T" else g.dmag.iloc[np.abs(g.sig).values.argmax()]))
    tiers = pd.DataFrame(rows, columns=["channel", "comparison", "kind", "sign", "ra", "dec", "xi", "eta", "nfilt", "filters", "cls", "dR_min", "best_sn", "dmag"]); tiers["tier"] = np.where(tiers.nfilt >= 2, 1, 2)
    tiers.to_csv(out + "/tiers.csv", index=False)
    # summary printout
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
    s = counts.groupby(["kind", "comparison"]).agg(n_tested=("n_tested", "sum"), n_A=("n_A", "sum"), n_B=("n_B", "sum"), n_fc=("n_fc", "sum")).reset_index()
    print(s.to_string())
    print(tiers.groupby(["channel", "kind", "comparison", "sign", "tier"]).size().unstack(fill_value=0).to_string())

if __name__ == "__main__":
    main(sys.argv[1])
