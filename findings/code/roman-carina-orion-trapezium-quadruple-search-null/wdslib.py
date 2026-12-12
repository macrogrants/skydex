"""WDS system reconstruction and Gaia matching shared by the Track 1 scripts (09_track1.py, 14_other_fields_test.py).

A WDS system = all rows with one WDS designation.  Component positions are rebuilt from the row coordinates (position of
the first-named component of the pair) and the most recent position angle / separation; each component is matched to
the nearest Gaia DR3 source within 1.5" at the epoch of the last WDS observation.

Inputs: a quartets.Cat (with trees built) and WDS rows as returned by vz.cone("B/wds", ...).  Outputs: none (library).
"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quartets import *


def prep_wds(wds):
    wds = wds.copy()
    for c in ("_RAJ2000", "_DEJ2000", "pa2", "sep2", "mag1", "mag2", "Obs2", "Obs1"):
        wds[c] = pd.to_numeric(wds[c], errors="coerce")
    wds["ra_cat"] = wds["_RAJ2000"]; wds["dec_cat"] = wds["_DEJ2000"]      # itertuples() renames columns that start with "_"
    wds["WDS"] = wds.WDS.str.strip(); wds["Comp"] = wds.Comp.fillna("").str.strip(); wds["Disc"] = wds.Disc.str.strip()
    return wds


def parse_comp(c):
    if c == "": return ("A", "B")
    if "," in c:
        a, b = c.split(",", 1); return (a.strip(), b.strip())
    if len(c) == 2: return (c[0], c[1])
    return None


def offset(ra, dec, pa, sep):
    X = sep * np.sin(np.radians(pa)); Y = sep * np.cos(np.radians(pa))
    r, d = tan_inverse(X / 3600.0, Y / 3600.0, (ra, dec))
    return float(r), float(d)


def gaia_match(cat, ra, dec, epoch, rmax=1.5):
    """Nearest Gaia source to (ra, dec) with Gaia positions moved to `epoch`."""
    X, Y = local_xy(ra, dec, *cat.wcs.crval)
    idx = np.array(cat.treeall.query_ball_point([float(X), float(Y)], 4.0), int)
    if len(idx) == 0: return -1, np.nan, 0
    dt = epoch - EPOCH_GAIA
    Xg = cat.X[idx] + np.nan_to_num(cat.pmra[idx]) * dt / 1000.0; Yg = cat.Y[idx] + np.nan_to_num(cat.pmdec[idx]) * dt / 1000.0
    r = np.hypot(Xg - X, Yg - Y); k = np.argmin(r)
    n_in = int((r <= rmax).sum())
    return (int(idx[k]), float(r[k]), n_in) if r[k] <= rmax else (-1, float(r[k]), n_in)


def gaia_radec(cat, i, epoch):
    dt = epoch - EPOCH_GAIA
    X = cat.X[i] + np.nan_to_num(cat.pmra[i]) * dt / 1000.0; Y = cat.Y[i] + np.nan_to_num(cat.pmdec[i]) * dt / 1000.0
    r, d = tan_inverse(X / 3600.0, Y / 3600.0, cat.wcs.crval)
    return float(r), float(d)


def build_system(cat, wid, grp):
    """Returns dict(labels, pos, gm, leaf, top, matches(list of dict), pairs(str))."""
    grp = grp.sort_values("Comp")
    pos = {}; gm = {}; epoch = {}; labels = []; matches = []
    rows = sorted(grp.itertuples(), key=lambda r: (0 if parse_comp(r.Comp) and parse_comp(r.Comp)[0] in ("A", "Aa") else 1, r.Comp))
    for r in rows:
        pc = parse_comp(r.Comp)
        if pc is None:
            continue
        a, b = pc
        ep = float(r.Obs2) if np.isfinite(r.Obs2) else 2016.0
        for lab, base, pa, sep in ((a, None, None, None), (b, a, r.pa2, r.sep2)):
            if lab in pos: continue
            if base is None:
                ra, dec = float(r.ra_cat), float(r.dec_cat); how = "catalogue position"
            else:
                if not (np.isfinite(pa) and np.isfinite(sep)): continue
                if base in gm and gm[base][0] >= 0:
                    bra, bdec = gaia_radec(cat, gm[base][0], ep); how = "Gaia position of %s + (PA %g, sep %g)" % (base, pa, sep)
                else:
                    bra, bdec = pos[base]; how = "catalogue position of %s + (PA %g, sep %g)" % (base, pa, sep)
                ra, dec = offset(bra, bdec, pa, sep)
            pos[lab] = (ra, dec); epoch[lab] = ep
            gm[lab] = gaia_match(cat, ra, dec, ep)
            labels.append(lab)
            i = gm[lab][0]
            matches.append(dict(WDS=wid, comp=lab, pair=r.Disc + " " + r.Comp, epoch=ep, ra_pred=ra, dec_pred=dec, how=how,
                                gaia_source_id=str(int(cat.sid[i])) if i >= 0 else "", match_sep_arcsec=gm[lab][1], n_gaia_within_1p5=gm[lab][2],
                                G=float(cat.G[i]) if i >= 0 else np.nan, wds_mag=float(r.mag1 if base is None else r.mag2),
                                aps=int(cat.aps[i]) if i >= 0 else None, poe=float(cat.poe[i]) if i >= 0 else np.nan))
    leaf = [l for l in labels if not any((m != l and m.startswith(l)) for m in labels) and not (len(l) == 2 and l.isupper())]
    top = sorted({l[0] for l in labels})
    pairs = "; ".join("%s %s (%.1f\", PA %g, %g)" % (r.Disc, r.Comp or "AB", r.sep2, r.pa2, r.Obs2) for r in grp.itertuples())
    return dict(labels=labels, pos=pos, gm=gm, leaf=leaf, top=top, matches=matches, pairs=pairs)


def test_sets(wid, sysd):
    """4-component sets to test: the catalogued quadruple (exactly four leaf components), or, for information, the
    4-subsets of the top-level components of a system with a different number of catalogued components."""
    labels, pos, gm, leaf, top = sysd["labels"], sysd["pos"], sysd["gm"], sysd["leaf"], sysd["top"]
    sets = []
    if len(leaf) == 4:
        sets.append(("catalogued quadruple", leaf))
    elif len(top) >= 4:
        toplab = {t: (t if t in pos else next(l for l in labels if l.startswith(t))) for t in top}
        # A Gaia source can be the nearest source to several catalogued components (e.g. an unresolved close pair, or a
        # component whose old relative position lands near another star).  It is given to the top-level component with
        # the smallest match separation; the others count as not separately detected by Gaia and are left out.
        owner = {}
        for t in top:
            i, sep = gm[toplab[t]][0], gm[toplab[t]][1]
            if i >= 0 and (i not in owner or sep < owner[i][1]): owner[i] = (t, sep)
        usable = [t for t in top if gm[toplab[t]][0] >= 0 and owner[gm[toplab[t]][0]][0] == t]
        if len(usable) > 18:       # cap on the informational enumeration (C(18,4) = 3060); beyond it only the first-lettered components
            usable = usable[:18]
        for comb in itertools.combinations(usable, 4):
            sets.append(("informational: top-level components of a system with %d catalogued components" % len(leaf), [toplab[t] for t in comb]))
        sysd["top_usable"] = usable
    out = []
    for kind, labs in sets:
        idx = [gm[l][0] for l in labs]
        rec = dict(catalogue="WDS", system=wid, kind=kind, components=",".join(labs), testable=all(i >= 0 for i in idx) and len(set(idx)) == 4)
        rec["why_not_testable"] = "" if rec["testable"] else "; ".join("%s: no Gaia DR3 source within 1.5\" (nearest %.2f\")" % (l, gm[l][1]) for l in labs if gm[l][0] < 0) + \
            ("" if len(set(i for i in idx if i >= 0)) == sum(i >= 0 for i in idx) else "; two components matched to one Gaia source")
        rec["idx"] = idx
        out.append(rec)
    return out


def verdict(r):
    if not r.testable: return "not testable with Gaia DR3", r.why_not_testable
    fails = []
    if not r.all_s1: fails.append("A: not all four have 5/6-parameter astrometry")
    elif not r.all_s2: fails.append("A: parallax_over_error below the rule for at least one star (min %.1f)" % r.min_poe)
    if not r.pass_G1: fails.append("G1: d1 = %.2f\" < 0.7\"" % r.d1)
    if r.pass_G1 and not r.pass_G2: fails.append("G2: d6/d1 = %.2f (d2/d1 = %.2f): hierarchical" % (r.ratio, r.r21))
    if r.pass_G2 and not r.pass_G3: fails.append("G3: size, d6 = %.2f\" (%.0f AU at %.0f pc)" % (r.d6, r.d6 * r.dpc, r.dpc))
    if (not r.pass_G2) and r.d6 > RMAX and (r.carina or not np.isfinite(r.dpc)): fails.append("G3: d6 = %.2f\" > 15\"" % r.d6)
    if r.all_s1 and not (r.chi2 <= CHI2_9): fails.append("K1: chi2 = %.1f (9 dof, p = %.1e)" % (r.chi2, r.p_chi2))
    if r.all_s1 and r.N_iso > 0: fails.append("I1: %d co-moving neighbour(s) within 2.5 R4" % r.N_iso)
    if r.all_s1 and not (r.P3 < 1e-3): fails.append("F1: P_false = %.1e" % r.P3)
    return ("CONFIRMED" if not fails else "fails"), "; ".join(fails)


def run_tests(cat, tests):
    """tests: list from test_sets.  Returns DataFrame with the Step-2 measurements, verdict and failed criteria."""
    Tt = pd.DataFrame(tests)
    if not len(Tt): return Tt
    ok = Tt[Tt.testable]
    if len(ok):
        Q = np.array(ok.idx.tolist())
        cf, T = search(cat, Q=Q, return_table=True, keep="all")
        T.index = ok.index
        Tt = Tt.join(T.drop(columns=["i0", "i1", "i2", "i3"]))
        v = Tt.apply(verdict, axis=1, result_type="expand")
        Tt["verdict"] = v[0]; Tt["failed_criteria"] = v[1]
    else:
        Tt["verdict"] = "not testable with Gaia DR3"; Tt["failed_criteria"] = Tt.why_not_testable
    Tt["gaia_source_ids"] = Tt.idx.apply(lambda v: ",".join(str(int(cat.sid[i])) if i >= 0 else "none" for i in v))
    return Tt.drop(columns=["idx"])
