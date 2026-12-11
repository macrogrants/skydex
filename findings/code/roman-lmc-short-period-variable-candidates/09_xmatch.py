#!/usr/bin/env python
"""Step 9: cross-match with external variable-star lists, both directions.

 (a) per catalogue and class: how many of its stars lie on the footprint, on a searched star, are 'in scope'
     of the periodic search (catalogue period detectable: P < 8.5 h, or P/2 < 8.5 h for eclipsing/ellipsoidal),
     and how many are recovered in my periodic list (and with an agreeing period) or in the dip list;
 (b) per star of my lists: the matches in each catalogue (name, type, period) and a displaced-catalogue
     control (+10 arcsec in Dec) giving the chance-match rate;
 (c) positive control of every path: one OGLE RR Lyrae of my list followed through every catalogue.
Radius: 0.5 arcsec for OGLE and Gaia, 1.0 arcsec for the others, after removing each catalogue's median offset.
Output: work/lmcvar/sel/xmatch_catalogs.csv, xmatch_stars.parquet, xmatch_control.txt, xmatch_depth.csv
"""
import os, sys, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V, extcat

S1 = os.path.join(V.W, "s1"); SEL = os.path.join(V.W, "sel")
RAD = {"OGLE4": 0.5, "OGLE3": 0.5, "GaiaDR3var": 0.5}
ECL_WORDS = ("ecl", "ECL", "E", "EA", "EB", "EW", "ELL", "EB*", "El*", "MACHO_EB", "EC", "ED", "ESD", "class10", "Ecl")


def unit(ra, dec):
    ra, dec = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


def chord(a): return 2 * np.sin(np.radians(a / 3600) / 2)


def sepas(d): return np.degrees(2 * np.arcsin(np.clip(d, 0, 2) / 2)) * 3600


def is_ecl(cat, vt):
    v = str(vt)
    if cat in ("OGLE4", "OGLE3"): return v.startswith("ecl")
    if cat == "GaiaDR3var": return v == "ECL"
    if cat == "VSX": return v.split("|")[0].split("+")[0].rstrip(":") in ("E", "EA", "EB", "EW", "ELL", "EC", "ED", "ESD", "E-DO")
    if cat == "EROS2": return v.startswith("EB")
    if cat == "MACHO": return v.startswith("MACHO_EB") or v == "class10"
    if cat == "SIMBAD": return v in ("EB*", "El*", "EB?")
    return False


if __name__ == "__main__":
    th = json.load(open(os.path.join(SEL, "thresholds.json"))); T = th["T_B"]
    st = pd.concat([pd.read_parquet(os.path.join(S1, f"{d}_d1_stars.parquet"), columns=["det", "sid", "ra", "dec", "mag", "searched", "Z", "f"]) for d in V.DETS], ignore_index=True)
    st = st[np.isfinite(st.mag)].reset_index(drop=True)
    cat = pd.read_parquet(os.path.join(SEL, "catalogue_periodic.parquet"))       # final periodic list (non-copy, non-artefact)
    dips = pd.read_parquet(os.path.join(SEL, "catalogue_dips.parquet"))
    ckey = {(d, s): i for i, (d, s) in enumerate(zip(cat.det, cat.sid))}; dkey = set(zip(dips.B_det[dips.B_sid >= 0], dips.B_sid[dips.B_sid >= 0]))     # dips of either date, keyed by the date-B reference star
    st["icat"] = [ckey.get((d, s), -1) for d, s in zip(st.det, st.sid)]; st["indip"] = [(d, s) in dkey for d, s in zip(st.det, st.sid)]
    tree = cKDTree(unit(st.ra, st.dec))
    ext = extcat.load_all(); ext.to_parquet(os.path.join(extcat.EXT, "ext_all.parquet"))
    cosd = np.cos(np.radians(-69.5))
    rows = []; perstar = {c: {} for c in ext.cat.unique()}; ctl_counts = {}; offs = {}; nearstar = {}; dipmatch = {}
    for c, e in ext.groupby("cat"):
        e = e.reset_index(drop=True); rad = RAD.get(c, 1.0)
        # median offset from nearest-neighbour matches to bright Roman stars
        bright = st[st.mag < 20.5]; tb = cKDTree(unit(bright.ra, bright.dec))
        d, j = tb.query(unit(e.ra, e.dec), distance_upper_bound=chord(1.5)); ok = np.isfinite(d)
        dra = np.median((e.ra.values[ok] - bright.ra.values[j[ok]]) * cosd) * 3600; dde = np.median(e.dec.values[ok] - bright.dec.values[j[ok]]) * 3600
        offs[c] = (float(dra), float(dde), int(ok.sum()))
        ra = e.ra.values - dra / 3600 / cosd; dec = e.dec.values - dde / 3600
        for shift, lab in ((0.0, "real"), (10.0, "ctl")):
            nb = tree.query_ball_point(unit(ra, dec + shift / 3600), chord(rad))
            on_fp = np.zeros(len(e), bool); on_s = np.zeros(len(e), bool); rec = np.zeros(len(e), bool); recp = np.zeros(len(e), bool); indip = np.zeros(len(e), bool)
            mine = np.full(len(e), -1); isb = np.zeros(len(e), bool)
            for i, lst in enumerate(nb):
                if not lst: continue
                lst = np.array(lst); on_fp[i] = True
                b = lst[np.argmin(st.mag.values[lst])]; on_s[i] = st.searched.values[b]
                ic = st.icat.values[lst]
                if (ic >= 0).any():
                    k = lst[ic >= 0][np.argmin(st.mag.values[lst[ic >= 0]])]; rec[i] = True; mine[i] = st.icat.values[k]; isb[i] = (k == b)
                indip[i] = st.indip.values[b]
            P = e.period.values; ecl = np.array([is_ecl(c, v) for v in e.vtype])
            fm = np.where(mine >= 0, cat.f_ref.values[np.maximum(mine, 0)], np.nan)
            with np.errstate(all="ignore"):
                fc = 1 / P
                agree = (np.abs(fm - fc) <= 1 / T) | (np.abs(fm - 2 * fc) <= 1 / T) | (np.abs(2 * fm - fc) <= 1 / T)
                scope = np.isfinite(P) & ((P < V.PMAX_D) | (ecl & (P / 2 < V.PMAX_D))) & (P > V.PMIN_D)
            # a match counts when my star is the brightest Roman star within the radius, or the periods agree;
            # other coincidences are kept as 'near' (a catalogued variable within the radius of a different star)
            # ... and the magnitudes must be compatible when the catalogue gives one (F146_AB - catalogue magnitude within
            # 0.5 +- 2.5): a 14th-magnitude long-period variable is not the counterpart of a 21st-magnitude star beside it
            mmine = np.where(mine >= 0, cat.mag.values[np.maximum(mine, 0)], np.nan)
            magok = ~np.isfinite(e.mag.values) | (np.abs(mmine - e.mag.values - 0.5) <= 2.5)
            near = rec & ~((isb & magok) | agree); rec = rec & ((isb & magok) | agree)
            if lab == "ctl":
                ctl_counts[c] = (int(rec.sum()), int(indip.sum()), int(near.sum())); continue
            recp = rec & agree
            e["on_fp"] = on_fp; e["on_s"] = on_s; e["rec"] = rec; e["recp"] = recp; e["indip"] = indip; e["scope"] = scope; e["mine"] = mine
            e["grp"] = e.vtype.astype(str).str.split("/").str[0] if c in ("OGLE4", "OGLE3", "VMC") else ("all" if c in ("EROS2", "MACHO") else e.vtype.astype(str).str.split("|").str[0])
            for grp, g in [("ALL", e)] + list(e.groupby("grp")):
                if len(g) < 5 and grp != "ALL": continue
                rows.append(dict(catalogue=c, cls=grp, n_box=len(g), n_footprint=int(g.on_fp.sum()), n_on_searched=int(g.on_s.sum()),
                                 n_in_scope_on_searched=int((g.on_s & g.scope).sum()), n_recovered=int(g.rec.sum()), n_recovered_in_scope=int((g.rec & g.scope & g.on_s).sum()),
                                 n_period_agrees=int(g.recp.sum()), n_in_dip_list=int(g.indip.sum()),
                                 mag_p50=float(g.mag.median()), mag_p90=float(g.mag.quantile(0.9)), mag_max=float(g.mag.max()), band=str(g.band.iloc[0])))
            for i in np.where(rec)[0]:
                perstar[c].setdefault(int(mine[i]), []).append((e.name[i], str(e.vtype[i]), float(P[i]) if np.isfinite(P[i]) else np.nan))
            nearstar[c] = set(int(m) for m in mine[near])
            # dip list: names per dip star (brightest Roman star within the radius)
            for i in np.where(indip)[0]:
                bb = [x for x in nb[i]]; b0 = bb[int(np.argmin(st.mag.values[bb]))]
                dipmatch.setdefault((st.det.values[b0], int(st.sid.values[b0])), []).append(f"{c}:{e.name[i]}:{e.vtype[i]}")
            # dips: names
            perstar[c + "_dipflag"] = None
            e[["cat", "name", "ra", "dec", "vtype", "period", "mag", "on_fp", "on_s", "scope", "rec", "recp", "indip", "mine"]].to_parquet(os.path.join(SEL, f"xm_{c}.parquet"))
    X = pd.DataFrame(rows)
    X["recovery_in_scope"] = X.n_recovered_in_scope / X.n_in_scope_on_searched
    X.to_csv(os.path.join(SEL, "xmatch_catalogs.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
    print("median catalogue-minus-Roman offsets (arcsec, n):", {k: (round(v[0], 3), round(v[1], 3), v[2]) for k, v in offs.items()})
    print(X.round(3).to_string())
    print("displaced-catalogue control (+10 arcsec): matches to my periodic list / dip list / near-only:", ctl_counts)
    # per-star table
    out = cat[["det", "sid"]].copy()
    for c in ext.cat.unique():
        d = perstar[c]
        out["x_" + c] = [";".join(n for n, _, _ in d[i]) if i in d else "" for i in range(len(cat))]
        out["xt_" + c] = [";".join(t for _, t, _ in d[i]) if i in d else "" for i in range(len(cat))]
        out["xp_" + c] = [next((p for _, _, p in d[i] if np.isfinite(p)), np.nan) if i in d else np.nan for i in range(len(cat))]
    out["n_cat"] = sum((out["x_" + c] != "").astype(int) for c in ext.cat.unique())
    out["near"] = [",".join(c for c in ext.cat.unique() if i in nearstar.get(c, ())) for i in range(len(cat))]
    dd = dips[["det", "sid", "B_det", "B_sid", "date"]].copy()
    dd["xmatch"] = [";".join(dipmatch.get((d, int(s)), [])) for d, s in zip(dips.B_det, dips.B_sid)]
    dd.to_parquet(os.path.join(SEL, "xmatch_dips.parquet"))
    print(f"dip list rows with a catalogue match: {int((dd.xmatch != '').sum())} of {len(dd)}")
    out.to_parquet(os.path.join(SEL, "xmatch_stars.parquet"))
    print(f"my periodic list: {len(out)}; matched in any catalogue: {int((out.n_cat > 0).sum())}; per catalogue:",
          {c: int((out['x_' + c] != '').sum()) for c in ext.cat.unique()})
    # positive control through every path
    ctl = out[(out.x_OGLE4.str.contains("RRLYR")) & (out.n_cat >= 5)]
    with open(os.path.join(SEL, "xmatch_control.txt"), "w") as f:
        if len(ctl):
            r = ctl.sort_values("n_cat", ascending=False).iloc[0]; k = cat[(cat.det == r.det) & (cat.sid == r.sid)].iloc[0]
            f.write(f"control star {r.det} sid {r.sid}  RA {k.ra:.6f} Dec {k.dec:.6f}  my period {1 / k.f_ref:.6f} d\n")
            for c in ext.cat.unique(): f.write(f"  {c:12s}: {r['x_' + c] or 'NO MATCH'} | {r['xt_' + c]} | P = {r['xp_' + c]}\n")
        f.write("paths with zero matches to the periodic list (not confirmed on any star): " + ", ".join(c for c in ext.cat.unique() if (out['x_' + c] != '').sum() == 0) + "\n")
    print(open(os.path.join(SEL, "xmatch_control.txt")).read())
