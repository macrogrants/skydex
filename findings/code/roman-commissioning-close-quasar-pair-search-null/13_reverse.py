"""Reverse search (rules amendment A6): pairs of point-like, K-excess, proper-motion-free sources in the 26 fields
with F062, F106, F158 and F213. Output in work/qsopair/rev/: selected.parquet, pairs.csv, pair_counts.csv, locus.json"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd
from scipy.spatial import cKDTree
os.chdir(ROOT); R = WORK + "/rev/"
M = pd.read_parquet(R + "merged.parquet")
M["c1"] = M.m_F062 - M.m_F106; M["c2"] = M.m_F158 - M.m_F213
ok = (M.sn_F062 >= 10) & (M.sn_F106 >= 10) & (M.sn_F213 >= 10) & (M.psf_flags_F158 == 0)
star = ok & ((M.pmsig >= 5) | (M.plxsig >= 5)) & (M.gaia_qso != 1)
qso = ok & M.speclab.isin(["dr16q", "desi_QSO"]); gal = ok & (M.speclab == "desi_GALAXY")
s = M[star]; b = np.arange(0.0, 2.81, 0.2); cen = (b[:-1] + b[1:]) / 2
med = np.array([s.c2[(s.c1 >= a) & (s.c1 < c)].median() for a, c in zip(b[:-1], b[1:])])
L = lambda c1: np.interp(c1, cen, med)
off = (s.c2 - L(s.c1)).groupby(s.field).median()
json.dump(dict(c1_centres=cen.tolist(), c2_median=med.tolist(), field_offset=off.to_dict()), open(R + "locus.json", "w"), indent=1)
M["kx"] = M.c2 - L(M.c1) - M.field.map(off); M["ekx"] = 1.0857 * np.hypot(1 / M.sn_F158, 1 / M.sn_F213)
M["pt"] = (M.is_extended_F158 == 0) & (M.is_extended_F106 == 0)
M["nopm"] = ~((M.pmsig >= 3) | (M.plxsig >= 3))
M["col"] = (M.kx >= 0.25) & (M.kx >= 5 * M.ekx) & (M.c1 <= 1.0)
M["bright"] = M.m_F158 <= 22.0
M["lst"] = ok & M.bright
M["sel"] = M.lst & M.pt & M.col & M.nopm
M["ptsrc"] = M.lst & M.pt
print("list sources (4 bands, m158<=22):", int(M.lst.sum()), " point-like:", int(M.ptsrc.sum()), " selected:", int(M.sel.sum()))
print("labelled sets within the magnitude limit: quasars %d, pass colour %.3f, colour+point %.3f, all %.3f; PM stars %d, pass colour+point %.4f; DESI galaxies %d, pass all %.4f" % (
    (qso & M.bright).sum(), M.col[qso & M.bright].mean(), (M.col & M.pt)[qso & M.bright].mean(), M.sel[qso & M.bright].mean(), (star & M.bright).sum(), (M.col & M.pt)[star & M.bright].mean(),
    (gal & M.bright).sum(), M.sel[gal & M.bright].mean()))
print("selected: known spectroscopic quasars %d, in Gaia %d" % ((M.sel & qso).sum(), (M.sel & M.G.notna()).sum()))
SUM = dict(fields=int(M.field.nunique()), sources_f158_sn20=int(len(M)), labelled_pm_stars=int(star.sum()), labelled_spec_quasars=int(qso.sum()), labelled_desi_galaxies=int(gal.sum()),
           list_sources=int(M.lst.sum()), point_like=int(M.ptsrc.sum()), selected=int(M.sel.sum()),
           quasars_in_limit=int((qso & M.bright).sum()), quasar_pass_colour=float(M.col[qso & M.bright].mean()), quasar_pass_colour_point=float((M.col & M.pt)[qso & M.bright].mean()),
           quasar_pass_all=float(M.sel[qso & M.bright].mean()), quasar_flagged_extended=float((~M.pt)[qso & M.bright].mean()),
           pm_stars_in_limit=int((star & M.bright).sum()), pm_star_pass_colour_point=float((M.col & M.pt)[star & M.bright].mean()),
           desi_galaxies_in_limit=int((gal & M.bright).sum()), desi_galaxy_pass_all=float(M.sel[gal & M.bright].mean()),
           selected_known_spec_quasars=int((M.sel & qso).sum()), selected_in_gaia=int((M.sel & M.G.notna()).sum()),
           field_offset_max_abs=float(np.abs(off).max()))
M[M.lst].to_parquet(R + "selected.parquet")
# area per field: union of 18 detectors is not needed; use the list-source convex footprint = n_det * (4088*0.11/3600)^2
EDGES = [0.3, 0.5, 0.8, 1.2, 2.0, 3.0, 5.0, 10.0, 40.0]
rows = []; pairs = []
for f, g in M[M.lst].groupby("field"):
    g = g.reset_index(drop=True); ndet = g.det.nunique(); area = ndet * (4088 * 0.11) ** 2          # arcsec^2
    u = unit(g.ra.values, g.dec.values); tr = cKDTree(u)
    pr = tr.query_pairs(2 * np.sin(np.radians(40.0 / 3600) / 2), output_type="ndarray")
    d = np.degrees(2 * np.arcsin(np.linalg.norm(u[pr[:, 0]] - u[pr[:, 1]], axis=1) / 2)) * 3600
    a, bb = pr[:, 0], pr[:, 1]
    sa, sb = g.sel.values[a], g.sel.values[bb]; pa_, pb_ = g.ptsrc.values[a], g.ptsrc.values[bb]
    typ = {"QQ": sa & sb, "QP": (sa & pb_ & ~sb) | (sb & pa_ & ~sa), "PP": pa_ & pb_}
    nsel, npt = int(g.sel.sum()), int(g.ptsrc.sum())
    for t, m in typ.items():
        h = np.histogram(d[m], EDGES)[0]
        dens = dict(QQ=nsel * (nsel - 1) / 2, QP=nsel * (npt - nsel), PP=npt * (npt - 1) / 2)[t] / area
        exp = [dens * np.pi * (y ** 2 - x ** 2) for x, y in zip(EDGES[:-1], EDGES[1:])]
        rows.append(dict(field=f, type=t, n_sel=nsel, n_pt=npt, area_deg2=area / 3600 ** 2, **{"n_%g_%g" % (x, y): int(v) for x, y, v in zip(EDGES[:-1], EDGES[1:], h)},
                         **{"exp_%g_%g" % (x, y): v for x, y, v in zip(EDGES[:-1], EDGES[1:], exp)}))
    # recorded: every QQ or mixed pair inside the rule range, and (for the record only, outside the rule) QQ pairs out to 10 arcsec
    m = ((typ["QQ"] | typ["QP"]) & (d <= 5.0) & (d >= 0.3)) | (typ["QQ"] & (d > 5.0) & (d <= 10.0))
    for i, j, dd, isqq in zip(a[m], bb[m], d[m], typ["QQ"][m]):
        if not g.sel.values[i]: i, j = j, i
        A, B = g.iloc[i], g.iloc[j]
        pairs.append(dict(field=f, type="QQ" if isqq else "QP", sep=dd, ra1=A.ra, dec1=A.dec, ra2=B.ra, dec2=B.dec, m158_1=A.m_F158, m158_2=B.m_F158, kx1=A.kx, kx2=B.kx, c1_1=A.c1, c1_2=B.c1,
                          c2_1=A.c2, c2_2=B.c2, sel2=bool(B.sel), col2=bool(B.col), nopm2=bool(B.nopm), G1=A.G, G2=B.G, pmsig1=A.pmsig, pmsig2=B.pmsig, spec1=A.speclab, spec2=B.speclab, z1=A.zq, z2=B.zq, det=A.det))
C = pd.DataFrame(rows); C.to_csv(R + "pair_counts.csv", index=False)
Pp = pd.DataFrame(pairs); Pp.to_csv(R + "pairs.csv", index=False)
pd.set_option("display.width", 250)
tot = C.groupby("type").sum(numeric_only=True)
for t in ("QQ", "QP", "PP"):
    print(t, "observed", [int(tot.loc[t, "n_%g_%g" % (x, y)]) for x, y in zip(EDGES[:-1], EDGES[1:])], "Poisson expectation", [round(tot.loc[t, "exp_%g_%g" % (x, y)], 2) for x, y in zip(EDGES[:-1], EDGES[1:])])
print("bins", EDGES)
SUM["bins_arcsec"] = EDGES
for t in ("QQ", "QP", "PP"):
    SUM[t + "_observed"] = [int(tot.loc[t, "n_%g_%g" % (x, y)]) for x, y in zip(EDGES[:-1], EDGES[1:])]
    SUM[t + "_poisson_expected"] = [float(tot.loc[t, "exp_%g_%g" % (x, y)]) for x, y in zip(EDGES[:-1], EDGES[1:])]
SUM["QQ_0.3_5_observed"] = int(sum(SUM["QQ_observed"][:6])); SUM["QQ_0.3_5_expected"] = float(sum(SUM["QQ_poisson_expected"][:6]))
SUM["QP_0.3_5_observed"] = int(sum(SUM["QP_observed"][:6])); SUM["QP_0.3_5_expected"] = float(sum(SUM["QP_poisson_expected"][:6]))
json.dump(SUM, open(R + "summary.json", "w"), indent=1)
if len(Pp):
    print(Pp[Pp.type == "QQ"].round(4).to_string())
