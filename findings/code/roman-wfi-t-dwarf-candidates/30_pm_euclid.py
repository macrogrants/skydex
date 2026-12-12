"""Proper motions of candidates in program 1062 from the Euclid Q1 MER catalogue (2024-09) to Roman (2026-09/10), rule 4a.
The Euclid catalogue box and its tile epochs were fetched from IRSA by the proper-motion search (work/pm/ext/, read only).
usage: 30_pm_euclid.py <candidates.csv> <out_prefix> [--null N]
For each candidate: nearest Euclid source within 1.0 arcsec of the Roman position (after the field-median offset); local frame
from up to 40 galaxies (Roman is_extended fraction > 0.5 in F129, 20 < F129 < 24.5, matched to Euclid within 0.3 arcsec) inside
90 arcsec, 3-sigma-clipped mean of (Roman - Euclid); error per axis = MAD scatter of the residuals of matched Roman objects of
the same Euclid detection class (vis_det) and the same 0.5-mag bin of Euclid H flux about their local frame, plus the tie error.
--null N: the same measurement for N random Roman point-like objects (control) and N galaxies."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import json
from scipy.spatial import cKDTree
R = json.load(open(W + "/RULES.json"))["pm"]
args = sys.argv[1:]; nnull = 0
if "--null" in args: i = args.index("--null"); nnull = int(args[i + 1]); del args[i:i + 2]
C = pd.read_csv(args[0]); pref = args[1]
C = C[C.field == "edfs1062"].reset_index(drop=True) if "field" in C else C
E = pd.read_parquet(ROOT + "/work/pm/ext/euclid_q1_edfs1062.parquet")
tiles = pd.read_csv(ROOT + "/work/pm/ext/euclid_q1_edfs1062_tiles.csv").set_index("tileid")
M = pd.read_parquet(W + "/edfs1062/master.parquet", columns=["rid", "ra", "dec", "mjd", "n", "nexp", "f_f129", "e_f129", "n_f129", "ext_f129", "f_f158", "ext_f158", "n_f158", "ap2_f129", "ap4_f129"])
ra0 = float(np.median(M.ra)); dec0 = float(np.median(M.dec))
M["xi"], M["eta"] = tan_project(M.ra.values, M.dec.values, ra0, dec0); E["xi"], E["eta"] = tan_project(E.ra.values, E.dec.values, ra0, dec0)
E = E[np.isfinite(E.xi)].reset_index(drop=True)
with np.errstate(invalid="ignore", divide="ignore"):
    E["mh"] = 23.9 - 2.5 * np.log10(E.flux_h_templfit); E["mj"] = 23.9 - 2.5 * np.log10(E.flux_j_templfit); E["my"] = 23.9 - 2.5 * np.log10(E.flux_y_templfit)
    E["mvis"] = 23.9 - 2.5 * np.log10(E.flux_vis_psf)
    M["m129"] = abmag(M.f_f129)
te = cKDTree(np.c_[E.xi, E.eta])
# field-median offset
b = M[(M.nexp >= 4) & (M.m129 < 23)]
d, j = te.query(np.c_[b.xi, b.eta], distance_upper_bound=0.5); ok = np.isfinite(d)
ox = float(np.median(b.xi.values[ok] - E.xi.values[j[ok]])); oy = float(np.median(b.eta.values[ok] - E.eta.values[j[ok]]))
print("field-median offset Roman - Euclid (mas): %.1f %.1f from %d objects" % (1e3 * ox, 1e3 * oy, ok.sum()))
# match every Roman object with >= 2 exposures to Euclid
G = M[(M.nexp >= 2) & (M.n == M.nexp)].reset_index(drop=True)
d, j = te.query(np.c_[G.xi - ox, G.eta - oy], distance_upper_bound=R["match_radius"]); ok = np.isfinite(d)
G = G[ok].reset_index(drop=True); j = j[ok]
G["dx"] = G.xi.values - E.xi.values[j]; G["dy"] = G.eta.values - E.eta.values[j]; G["sep"] = d[ok]
for c in ("vis_det", "mh", "mj", "my", "mvis", "tileid", "object_id", "point_like_prob", "spurious_flag", "det_quality_flag"): G[c] = E[c].values[j]
G["ex"] = E.xi.values[j]; G["ey"] = E.eta.values[j]
tie = G[(G.ext_f129 > 0.5) & (G.m129 > 20) & (G.m129 < 24.5) & (G.n_f129 >= 2) & (np.hypot(G.dx - ox, G.dy - oy) < R["tie_match"])].reset_index(drop=True)
tt = cKDTree(np.c_[tie.xi, tie.eta]); print("tie galaxies", len(tie), "matched Roman objects", len(G))


def local(x, y, excl=None):
    idx = tt.query_ball_point([x, y], R["tie_radius"])
    if excl is not None: idx = [i for i in idx if tie.rid.values[i] != excl]
    if len(idx) < R["tie_nmin"]: return np.nan, np.nan, np.nan, np.nan, len(idx)
    idx = np.array(idx); dd = np.hypot(tie.xi.values[idx] - x, tie.eta.values[idx] - y); idx = idx[np.argsort(dd)][:R["tie_nmax"]]
    ax = tie.dx.values[idx]; ay = tie.dy.values[idx]; sel = np.ones(len(idx), bool)
    for _ in range(3):
        mx, my = ax[sel].mean(), ay[sel].mean(); s = max(np.sqrt(np.mean((ax[sel] - mx) ** 2 + (ay[sel] - my) ** 2) / 2), 1e-3)
        sel = (np.abs(ax - mx) < 3 * s) & (np.abs(ay - my) < 3 * s)
    return mx, my, s / np.sqrt(sel.sum()), s, int(sel.sum())


# noise model: residual scatter of matched objects about their local frame, per vis_det class and H-magnitude bin
rng = np.random.default_rng(3); samp = G.sample(min(len(G), 60000), random_state=3).reset_index(drop=True)
res = np.array([local(x, y, excl=r)[:2] for x, y, r in zip(samp.xi, samp.eta, samp.rid)])
samp["rx"] = samp.dx - res[:, 0]; samp["ry"] = samp.dy - res[:, 1]
samp["pt"] = (samp.ext_f129 <= 0.5)
nm = []
for vd in (0, 1):
    for pt in (True, False):
        for m0 in np.arange(17, 26, 0.5):
            q = samp[(samp.vis_det == vd) & (samp.pt == pt) & (samp.mh >= m0) & (samp.mh < m0 + 0.5) & np.isfinite(samp.rx)]
            if len(q) >= 30: nm.append(dict(vis_det=vd, roman_pointlike=pt, mh=m0 + 0.25, n=len(q), sig_mas=1e3 * mad_sigma(np.r_[q.rx.values, q.ry.values])))
NM = pd.DataFrame(nm); NM.to_csv(pref + "_noise_model.csv", index=False); print(NM.to_string())


def sigma(vd, mh, pt=False):
    q = NM[(NM.vis_det == vd) & (NM.roman_pointlike == pt)]
    if len(q) < 2: q = NM[(NM.vis_det == vd)]
    if len(q) < 2: return np.nan
    q = q.sort_values("mh")
    if not np.isfinite(mh): return float(q.sig_mas.max())          # no Euclid H flux: the largest scatter of the class
    return float(np.interp(mh, q.mh, q.sig_mas))


def measure(name, ra, dec, mjd):
    x, y = tan_project(ra, dec, ra0, dec0); x = float(x); y = float(y)
    d, j = te.query([x - ox, y - oy], distance_upper_bound=R["match_radius"])
    rec = dict(name=name, ra=ra, dec=dec)
    if not np.isfinite(d): rec["euclid"] = "no source within %.1f arcsec" % R["match_radius"]; return rec
    e = E.iloc[j]; mx, my, terr, ts, nt = local(x, y)
    t_e = tiles.mjd.get(e.tileid, np.nan); dt = (mjd - t_e) / 365.25
    sg = sigma(int(e.vis_det), e.mh, pt=False)          # galaxy-based scatter: conservative for a point source
    sgp = sigma(int(e.vis_det), e.mh, pt=True)
    rec.update(euclid="object_id %d" % e.object_id, euclid_sep=round(float(d), 3), vis_det=int(e.vis_det), mvis=e.mvis, my=e.my, mj=e.mj, mh=e.mh, point_like_prob=e.point_like_prob,
               spurious_flag=e.spurious_flag, tileid=e.tileid, euclid_mjd=t_e, dt_yr=dt, ntie=nt, tie_err_mas=1e3 * terr if np.isfinite(terr) else np.nan, tie_scatter_mas=1e3 * ts if np.isfinite(ts) else np.nan,
               sig_axis_mas=sg, sig_axis_pointlike_mas=sgp, ra_euclid=e.ra, dec_euclid=e.dec)
    if np.isfinite(mx) and np.isfinite(dt):
        dx = (x - e.xi) - mx; dy = (y - e.eta) - my
        et = np.sqrt(sg ** 2 + (1e3 * terr) ** 2) if np.isfinite(sg) else np.nan
        rec.update(dx_mas=1e3 * dx, dy_mas=1e3 * dy, pmra=1e3 * dx / dt, pmdec=1e3 * dy / dt, pm=1e3 * np.hypot(dx, dy) / dt, pm_err_axis=et / dt if np.isfinite(et) else np.nan,
                   S=1e3 * np.hypot(dx, dy) / et if np.isfinite(et) else np.nan)
        rec["significant"] = bool(rec["S"] >= R["sig_min"]) if np.isfinite(rec["S"]) else False
    return rec


mjd_of = dict(zip(M.rid, M.mjd))
tm = cKDTree(np.c_[M.xi, M.eta])
out = []
for _, c in C.iterrows():
    x, y = tan_project(c.ra, c.dec, ra0, dec0); d, i = tm.query([float(x), float(y)])
    out.append(measure(c["name"], c.ra, c.dec, float(M.mjd.values[i])))
P = pd.DataFrame(out); P.to_csv(pref + ".csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(P[[c for c in ["name", "euclid_sep", "vis_det", "mh", "dt_yr", "ntie", "tie_err_mas", "sig_axis_mas", "pmra", "pmdec", "pm_err_axis", "S", "significant", "euclid"] if c in P]].to_string())
if nnull:
    # the null sample also gives an empirical false-alarm probability for each candidate (below)
    pass
if nnull:
    # null control: random Roman objects matched to Euclid, by class
    Z = []
    for lab, q in (("roman_pointlike", G[(G.ext_f129 <= 0.2) & (G.m129 > 21) & (G.m129 < 25.5)]), ("galaxy", G[(G.ext_f129 > 0.8) & (G.m129 > 21) & (G.m129 < 25.5)])):
        q = q.sample(min(nnull, len(q)), random_state=5)
        for _, r in q.iterrows():
            rec = measure("%s_%d" % (lab, r.rid), r.ra, r.dec, r.mjd); rec["cls"] = lab; rec["m129"] = r.m129; Z.append(rec)
    Z = pd.DataFrame(Z); Z.to_csv(pref + "_null.csv", index=False)
    # empirical false-alarm probability: fraction of null galaxies of the same Euclid detection class with S at least as large
    zg = Z[(Z.cls == "galaxy") & np.isfinite(Z.S)]
    P["p_null"] = [float((zg[zg.vis_det == v].S >= s_).mean()) if np.isfinite(s_) and (zg.vis_det == v).sum() > 50 else np.nan for v, s_ in zip(P.get("vis_det", np.nan), P.get("S", np.nan))]
    P["n_null_class"] = [int((zg.vis_det == v).sum()) if np.isfinite(v) else 0 for v in P.get("vis_det", np.nan)]
    P.to_csv(pref + ".csv", index=False)
    for v, q in zg.groupby("vis_det"): print("null galaxies vis_det=%d: n %d, S percentiles 50/90/99/99.9: %s, max %.1f" % (v, len(q), np.percentile(q.S, [50, 90, 99, 99.9]).round(2), q.S.max()))
    for lab, q in Z.groupby("cls"):
        s = q.S.dropna(); print("null control %s: n %d, median S %.2f, fraction S >= 3: %.3f, >= 5: %.3f; median |pm| %.1f mas/yr" % (lab, len(s), s.median(), (s >= 3).mean(), (s >= 5).mean(), q.pm.median()))
