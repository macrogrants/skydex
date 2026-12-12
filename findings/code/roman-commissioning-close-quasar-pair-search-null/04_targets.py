"""Merge the parent catalogues of each field into parent objects, find which exposures and detectors cover them
(predicted detector outlines, 55 px inside the edges), and pick the search exposures by the fixed rule.
Outputs: work/qsopair/parents.csv, work/qsopair/coverage.parquet, work/qsopair/jobs.csv
usage: 04_targets.py [tag field ...]"""
import os, sys, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd
from scipy.spatial import cKDTree
warnings.simplefilter("ignore")
os.chdir(ROOT)
F = pd.read_csv(WORK + "/fields.csv"); E = pd.read_csv(WORK + "/exposures.csv")
TAG = sys.argv[1] if len(sys.argv) > 1 else ""          # optional: 04_targets.py <tag> <field> [field ...] for a subset
if len(sys.argv) > 2:
    F = F[F["name"].isin(sys.argv[2:])]
geo = {k: np.array(v) for k, v in json.load(open(WORK + "/fp_geometry.json")).items()}
A_ORDER = ["F158", "F146", "F129", "F184", "F106", "F213", "F087", "F062"]
B_ORDER = ["F062", "F087", "F106", "F129"]
MARGIN = 55 * 0.11          # arcsec


def rd(field, cat):
    fn = WORK + "/cat/%s_%s.csv" % (field, cat)
    if not os.path.exists(fn):
        return None
    try:
        d = pd.read_csv(fn, low_memory=False)
    except Exception:
        return pd.DataFrame()
    return d


def std(d, cat, idcol, racol="_RAJ2000", deccol="_DEJ2000", z=None, extra=None):
    if d is None or len(d) == 0:
        return pd.DataFrame(columns=["cat", "cid", "ra", "dec", "z", "extra"])
    o = pd.DataFrame(dict(cat=cat, cid=d[idcol].astype(str).values, ra=pd.to_numeric(d[racol], errors="coerce").values,
                          dec=pd.to_numeric(d[deccol], errors="coerce").values))
    o["z"] = pd.to_numeric(d[z], errors="coerce").values if z else np.nan
    o["extra"] = d[extra].astype(str).values if extra else ""
    return o[np.isfinite(o.ra) & np.isfinite(o.dec)]


# (catalogue key, association radius arcsec, identification radius arcsec, creates parents)
ORDER = [("gaiaqso", 1.0, 0.5, True), ("dr16q", 1.0, 0.5, True), ("desi", 1.0, 0.5, True), ("marchesi", 1.0, 0.5, True),
         ("vla3", 1.0, 0.5, True), ("milliquas", 1.0, 0.5, True), ("vlass", 1.0, 1.0, True), ("first", 1.0, 1.0, True),
         ("csc21", 1.5, 1.0, True), ("wise_r90", 2.0, 1.5, True), ("wise_c75", 2.0, 1.5, True), ("xmm", 3.0, 2.5, True),
         ("erass1", 8.0, None, False)]
T1 = {"gaiaqso", "dr16q", "desi", "marchesi", "milliquas", "csc21", "wise_r90"}
missing = []
allp = []
for _, f in F.iterrows():
    fld = f["name"]; lists = {}
    g = rd(fld, "gaiaqso"); q = rd(fld, "quaia")
    if g is None: missing.append((fld, "gaiaqso"))
    if g is not None and len(g):
        qs = set(q.GaiaDR3.astype(str)) if q is not None and len(q) else set()
        pure = (g.GCS == 1) | (g.HostDet == 1) | (g.ClassDSCC == "quasar") | (g.Class == "AGN") | g.Source.astype(str).isin(qs)
        g = g[pure].copy(); g["x"] = ["quaia" if s in qs else "dr3pure" for s in g.Source.astype(str)]
        lists["gaiaqso"] = std(g, "gaiaqso", "Source", "RA_ICRS", "DE_ICRS", z="z", extra="x")
    d = rd(fld, "dr16q")
    if d is None: missing.append((fld, "dr16q"))
    lists["dr16q"] = std(d, "dr16q", "SDSS", z="z")
    d = rd(fld, "desi")
    if d is None: missing.append((fld, "desi"))
    if d is not None and len(d):
        d = d[(d.OType == "QSO") & (d.ZWARN == 0)]
    lists["desi"] = std(d, "desi", "TargetID", "RAICRS", "DEICRS", z="z")
    d = rd(fld, "marchesi")
    if d is not None and len(d):
        d = d[d.Star != 1].copy()
        ro = pd.to_numeric(d.RAOdeg, errors="coerce"); do = pd.to_numeric(d.DEOdeg, errors="coerce")
        rk = pd.to_numeric(d.RAKdeg, errors="coerce"); dk = pd.to_numeric(d.DEKdeg, errors="coerce")
        d["ra_c"] = ro.where(ro.notna() & (ro > 0), rk); d["de_c"] = do.where(ro.notna() & (ro > 0), dk)
        d = d[d.ra_c.notna() & (d.ra_c > 0)]
        d["x"] = "zspec=" + d.zspec.astype(str) + ";Clsp=" + d.Clsp.astype(str) + ";Clph=" + d.Clph.astype(str)
        lists["marchesi"] = std(d, "marchesi", "ID", "ra_c", "de_c", z="zbest", extra="x")
    d = rd(fld, "vla3")
    if d is not None and len(d):
        fl = ["XrayAGN", "MIRAGN", "SEDAGN", "HLAGN", "MLAGN", "RExcess"]
        d = d[(d[fl] == "T").any(axis=1)].copy()
        d["x"] = d[fl].apply(lambda r: "".join(c[0] if v == "T" else "-" for c, v in zip(["X", "M", "S", "H", "L", "R"], r)), axis=1)
        d = d[pd.to_numeric(d.RAcdeg, errors="coerce").notna()]
        lists["vla3"] = std(d, "vla3", "VLA", "RAcdeg", "DEcdeg", z="zbest", extra="x")
    d = rd(fld, "milliquas")
    if d is None: missing.append((fld, "milliquas"))
    lists["milliquas"] = std(d, "milliquas", "Name", z="z", extra="Type")
    d = rd(fld, "vlass")
    if d is not None and len(d): d = d[d.MainSample == 1]
    lists["vlass"] = std(d, "vlass", "CompName")
    d = rd(fld, "first")
    if d is not None and len(d): d = d[pd.to_numeric(d["p(S)"], errors="coerce") < 0.1]
    lists["first"] = std(d, "first", "FIRST")
    d = rd(fld, "csc21")
    if d is None: missing.append((fld, "csc21"))
    if d is not None and len(d): d = d[(pd.to_numeric(d.r0, errors="coerce") <= 2.0) & (pd.to_numeric(d.signi, errors="coerce") >= 3.0)]
    lists["csc21"] = std(d, "csc21", "2CXO", "RAICRS", "DEICRS")
    for c in ("wise_r90", "wise_c75"):
        d = rd(fld, c)
        if d is None: missing.append((fld, c))
        lists[c] = std(d, c, "WISEA")
    d = rd(fld, "xmm")
    if d is None: missing.append((fld, "xmm"))
    if d is not None and len(d): d = d[(d.ext == 0) & (d.ePos <= 2.0)]
    lists["xmm"] = std(d, "xmm", "4XMM", "RA_ICRS", "DE_ICRS")
    d = rd(fld, "erass1")
    if d is None: missing.append((fld, "erass1"))
    lists["erass1"] = std(d, "erass1", "IAUName", "RA_ICRS", "DE_ICRS")
    # greedy association in priority order
    P = []            # dict(ra, dec, rid, pos_cat, cats{cat: id}, z{cat: z}, extra{})
    for cat, rass, rid, creates in ORDER:
        L = lists.get(cat)
        if L is None or len(L) == 0:
            continue
        if P:
            tree = cKDTree(unit([p["ra"] for p in P], [p["dec"] for p in P]))
            dd, ii = tree.query(unit(L.ra.values, L.dec.values), k=1)
            dd = np.degrees(2 * np.arcsin(dd / 2)) * 3600
        else:
            dd = np.full(len(L), 1e9); ii = np.zeros(len(L), int)
        new = []
        for k, r in enumerate(L.itertuples()):
            if dd[k] <= rass:
                p = P[ii[k]]
            elif creates:
                # also avoid duplicates inside the same catalogue (1 arcsec)
                p = None
                for q in new:
                    if abs(q["dec"] - r.dec) < 3e-4 and sep_arcsec(q["ra"], q["dec"], r.ra, r.dec) < 1.0:
                        p = q; break
                if p is None:
                    p = dict(ra=r.ra, dec=r.dec, rid=rid, pos_cat=cat, cats={}, z={}, extra={}); new.append(p)
            else:
                continue
            p["cats"].setdefault(cat, r.cid)
            if np.isfinite(r.z): p["z"].setdefault(cat, float(r.z))
            if r.extra: p["extra"].setdefault(cat, r.extra)
        P += new
    rows = []
    for k, p in enumerate(P):
        cats = set(p["cats"])
        tier = "T1" if cats & T1 or ("vla3" in cats and any(c in p["extra"].get("vla3", "")[:4] for c in "XMSH")) else "T2"
        zs = [p["z"][c] for c in ("dr16q", "desi", "marchesi", "milliquas", "vla3", "gaiaqso") if c in p["z"]]
        rows.append(dict(pid="%s_%05d" % (fld, k), field=fld, ra=p["ra"], dec=p["dec"], rid=p["rid"], pos_cat=p["pos_cat"], tier=tier,
                         cats="|".join(sorted(cats)), z=zs[0] if zs else np.nan, z_src=[c for c in ("dr16q", "desi", "marchesi", "milliquas", "vla3", "gaiaqso") if c in p["z"]][0] if zs else "",
                         ids=";".join("%s=%s" % (c, p["cats"][c]) for c in sorted(cats)), extra=";".join("%s:%s" % (c, v) for c, v in p["extra"].items())))
    allp.append(pd.DataFrame(rows))
    print(fld, "parents in cone:", len(rows), flush=True)
P = pd.concat(allp, ignore_index=True)
print("catalogue files missing (not queried or failed):", missing)

# ---------------------------------------------------------------- coverage
def poly2d(c):
    return c[:, 1] / c[:, 0], c[:, 2] / c[:, 0]


polys = {}
for det, c in geo.items():
    x, y = poly2d(c); x = np.degrees(x) * 3600; y = np.degrees(y) * 3600
    polys[det] = (x, y)


def edge_dist(px, py, x, y):
    """Signed-ish distance (arcsec) from points to the polygon boundary (positive inside)."""
    n = len(px); dmin = np.full(x.shape, 1e9)
    for i in range(n):
        ax, ay, bx, by = px[i], py[i], px[(i + 1) % n], py[(i + 1) % n]
        t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        dmin = np.minimum(dmin, np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
    return np.where(in_poly(x, y, px, py), dmin, -dmin)


cov = []
for fld, Pf in P.groupby("field"):
    Ef = E[E.field == fld]
    U = unit(Pf.ra.values, Pf.dec.values)
    for e in Ef.itertuples():
        A = attitude(e.ra_ref, e.dec_ref, e.roll_ref)
        v = U @ A
        ok = v[:, 0] > 0.99
        if not ok.any():
            continue
        x = np.degrees(v[:, 1] / v[:, 0]) * 3600; y = np.degrees(v[:, 2] / v[:, 0]) * 3600
        for det, (px, py) in polys.items():
            d = edge_dist(px, py, x, y)
            m = ok & (d >= MARGIN)
            if m.any():
                cov.append(pd.DataFrame(dict(pid=Pf.pid.values[m], field=fld, prog=e.prog, exp=e.exp, det=det, filt=e.filt, start=e.start, exptime=e.exptime, edge=d[m])))
C = pd.concat(cov, ignore_index=True)
C["date"] = C.start.str[:10]
C.to_parquet(WORK + "/coverage%s.parquet" % TAG)
ncov = C.groupby("pid").size()
P["n_cover"] = P.pid.map(ncov).fillna(0).astype(int)
P["filters"] = P.pid.map(C.groupby("pid").filt.agg(lambda s: " ".join(sorted(set(s))))).fillna("")
P["n_dates"] = P.pid.map(C.groupby("pid").date.nunique()).fillna(0).astype(int)
P = P[P.n_cover > 0].reset_index(drop=True)
print("parents inside the footprints:", len(P)); print(P.groupby("field").size().to_string()); print(P.tier.value_counts().to_dict())
print(P.cats.str.split("|").explode().value_counts().to_string())

# ---------------------------------------------------------------- search exposures (fixed rule)
jobs = []
for pid, g in C.groupby("pid"):
    have = set(g.filt)
    fa = next((x for x in A_ORDER if x in have), None)
    fb = next((x for x in B_ORDER if x in have and x != fa), None)
    for role, ff in (("A", fa), ("B", fb)):
        if ff is None:
            continue
        gg = g[g.filt == ff]
        nd = gg.groupby("date").size().sort_values(ascending=False, kind="stable")
        pick = []
        for dte in nd.index:
            pick += list(gg[gg.date == dte].sort_values("edge", ascending=False).index[:2])
            if len(pick) >= 4:
                break
        j = gg.loc[pick[:4]].copy(); j["role"] = role
        jobs.append(j)
J = pd.concat(jobs, ignore_index=True).merge(P[["pid", "ra", "dec", "rid", "tier"]], on="pid")
P["filtA"] = P.pid.map(J[J.role == "A"].groupby("pid").filt.first()); P["filtB"] = P.pid.map(J[J.role == "B"].groupby("pid").filt.first())
P.to_csv(WORK + "/parents%s.csv" % TAG, index=False)
J.to_csv(WORK + "/jobs%s.csv" % TAG, index=False)
print("search rows (parent x exposure):", len(J), " detector-exposures:", J.groupby(["exp", "det"]).ngroups)
print(J.groupby("field").agg(parents=("pid", "nunique"), rows=("pid", "size"), detexp=("exp", lambda s: 0)).to_string())
print(J.groupby(["role", "filt"]).pid.nunique().to_string())
