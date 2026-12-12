"""Extra check of one object, made after it had passed the measurement rules and been seen (logged as such in the rules
file): the pair of Gaia quasar candidates F35_00217 (brighter, A) + F35_00216 (fainter, B), 1.61 arcsec apart.
The field has F062, F146 and F184 only, so the four-band K-excess test of amendment A6 cannot be made. This script
places both components in the (F062-F146, F146-F184) plane of the public per-exposure L4 catalogues of one exposure per
filter (all 18 detectors), against (i) unresolved sources of similar brightness (the stellar locus) and (ii) the
spectroscopic quasars (DESI, SDSS) in the same footprint, which measure how often a real quasar would sit on that locus.
Outputs in work/qsopair/cand/full_F35_00217/: l4_matched.parquet, l4_star_locus.csv, three_band.json, and one line per
component in work/qsopair/extra_evidence.csv (read by 16_checks.py).
The same locus is then applied to F35_00287 (parent and companion 0.73 arcsec apart), from its dossier photometry.
usage: 17_pair_f35.py      (needs the dossiers 10_dossier.py full_F35_00217 ... and full_F35_00287 ... to have been run)"""
import os, sys, io, json
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd, pyarrow.parquet as pq
from scipy.spatial import cKDTree
from concurrent.futures import ThreadPoolExecutor
os.chdir(ROOT)
OUT = WORK + "/cand/full_F35_00217"; os.makedirs(OUT + "/l4", exist_ok=True)
A = ("A", "F35_00217", 267.563444, 64.256032); B = ("B", "F35_00216", 267.564135, 64.256369)
FILT = ("F062", "F146", "F184"); TOL = 0.10        # mag: "on the locus" (same number as the K-excess test in 16_checks.py)
COLS = ["ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "is_extended"]
J = pd.read_csv(OUT + "/jobs.csv")


def one(a):
    prog, exp, det, f = a
    try:
        t = pq.read_table(io.BytesIO(http_get("roman/public/%s/L4/%s_wfi%02d_%s_cat.parquet" % (prog, exp, det, f.lower()))), columns=COLS).to_pandas(); t["det"] = det
        return t
    except Exception as e:
        return repr(e)[:100]


cat = {}
for f in FILT:
    fn = OUT + "/l4/%s_all.parquet" % f
    if not os.path.exists(fn):
        j = J[J.filt == f].sort_values("edge", ascending=False).iloc[0]
        with ThreadPoolExecutor(6) as ex: r = list(ex.map(one, [(j.prog, j.exp, d, f) for d in range(1, 19)]))
        bad = [x for x in r if isinstance(x, str)]
        if bad: print(f, "detectors not read:", len(bad), bad[:2])
        t = pd.concat([x for x in r if not isinstance(x, str)], ignore_index=True); t["exp"] = j.exp; t.to_parquet(fn)
    cat[f] = pd.read_parquet(fn).dropna(subset=["ra_psf", "dec_psf", "psf_flux"]).reset_index(drop=True); cat[f] = cat[f][cat[f].psf_flux > 0].reset_index(drop=True)
    print(f, cat[f].exp.iloc[0], len(cat[f]), "sources", flush=True)
xyz = lambda ra, dec: np.c_[np.cos(np.radians(dec)) * np.cos(np.radians(ra)), np.cos(np.radians(dec)) * np.sin(np.radians(ra)), np.sin(np.radians(dec))]
M = cat["F146"][["ra_psf", "dec_psf", "det"]].copy()
for f in FILT:
    c = cat[f]; d, i = cKDTree(xyz(c.ra_psf, c.dec_psf)).query(xyz(M.ra_psf, M.dec_psf)); ok = d * 206265 < 0.15
    M["m_" + f] = np.where(ok, 31.4 - 2.5 * np.log10(c.psf_flux.values[i]), np.nan); M["e_" + f] = np.where(ok, 1.0857 * c.psf_flux_err.values[i] / c.psf_flux.values[i], np.nan)
    M["ext_" + f] = np.where(ok, c.is_extended.values[i].astype(bool), True)
M = M.dropna(subset=["m_F062", "m_F184"]).reset_index(drop=True); M["c1"] = M.m_F062 - M.m_F146; M["c2"] = M.m_F146 - M.m_F184
M["unres"] = ~(M.ext_F062 | M.ext_F146 | M.ext_F184)
M.to_parquet(OUT + "/l4_matched.parquet")
U = M[M.unres & (M.m_F146 > 19) & (M.m_F146 < 21) & (np.hypot(M.e_F146, M.e_F184) < 0.03)]
rows = []
for a in np.arange(-0.5, 2.5, 0.2):
    s = U[(U.c1 >= a) & (U.c1 < a + 0.2)]
    if len(s) >= 8:
        med = s.c2.median(); sd = 1.4826 * np.median(np.abs(s.c2 - med)); rows.append(dict(c1=round(a + 0.1, 2), n=len(s), c2_median=med, c2_sd=sd, frac_within_tol=float((np.abs(s.c2 - med) <= TOL).mean())))
L = pd.DataFrame(rows); L.to_csv(OUT + "/l4_star_locus.csv", index=False); print(L.round(3).to_string())
dev = lambda c1, c2: c2 - np.interp(c1, L.c1, L.c2_median)
res = dict(filters=list(FILT), exposures={f: cat[f].exp.iloc[0] for f in FILT}, n_matched=len(M), n_locus_sources=len(U), tol_mag=TOL, locus_c1_range=[float(L.c1.min()), float(L.c1.max())])
for nm, pid, ra, dec in (A, B):
    dd = np.hypot((M.ra_psf - ra) * np.cos(np.radians(dec)), M.dec_psf - dec) * 3600; k = dd.idxmin(); t = M.loc[k]
    sd = float(np.interp(t.c1, L.c1, L.c2_sd)); e = float(np.hypot(t.e_F146, t.e_F184))
    res[nm] = dict(pid=pid, cat_dist_arcsec=float(dd[k]), m_F062=float(t.m_F062), m_F146=float(t.m_F146), m_F184=float(t.m_F184), c1=float(t.c1), c2=float(t.c2), e_c2=e,
                   dc2_from_locus=float(dev(t.c1, t.c2)), locus_sd=sd, unresolved=bool(t.unres))
# spectroscopic quasars in the same footprint: where do they fall?
P = pd.read_csv(WORK + "/parents.csv", low_memory=False); P = P[(P.field == "F35") & P.z_src.isin(["desi", "dr16q"])]
d, i = cKDTree(xyz(M.ra_psf, M.dec_psf)).query(xyz(P.ra, P.dec)); ok = d * 206265 < 0.3
Q = M.iloc[i[ok]].copy(); Q["pid"] = P.pid.values[ok]; Q["z"] = P.z.values[ok]; Q = Q[(Q.c1 >= L.c1.min() - 0.1) & (Q.c1 <= L.c1.max() + 0.1) & (np.hypot(Q.e_F146, Q.e_F184) < 0.05)]
Q["dc2"] = dev(Q.c1, Q.c2); Q[["pid", "z", "m_F146", "c1", "c2", "dc2", "unres"]].to_csv(OUT + "/l4_quasars.csv", index=False)
for nm, q in (("all", Q), ("z2to3", Q[(Q.z >= 2) & (Q.z <= 3)]), ("unresolved", Q[Q.unres])):
    res["quasars_" + nm] = dict(n=len(q), on_locus=int((np.abs(q.dc2) <= TOL).sum()), median_dc2=float(q.dc2.median()) if len(q) else None)
res["B_on_locus"] = bool(abs(res["B"]["dc2_from_locus"]) <= TOL and res["B"]["unresolved"]); res["A_on_locus"] = bool(abs(res["A"]["dc2_from_locus"]) <= TOL)
json.dump(res, open(OUT + "/three_band.json", "w"), indent=1); print(json.dumps(res, indent=1))
# evidence lines for 16_checks.py (component 1 = primary of that parent id, 2 = its companion)
ev = []
if res["B_on_locus"]:
    txt = "point-like and on the stellar locus in F062-F146 against F146-F184 (offset %+.2f mag; %d of %d spectroscopic quasars in the same footprint lie that close to it)" % (
        res["B"]["dc2_from_locus"], res["quasars_all"]["on_locus"], res["quasars_all"]["n"])
    ev = [dict(oid="F35_00217", comp=2, cls="stellar locus", text=txt, source="17_pair_f35.py"), dict(oid="F35_00216", comp=1, cls="stellar locus", text=txt, source="17_pair_f35.py")]
# ---------------------------------------------------------------- second object of the same field: F35_00287 (two point sources 0.73 arcsec apart)
# The catalogues do not list its two components separately in every band, so the all-exposure two-PSF fit of 10_dossier.py is used (median over
# dates per filter); for component B above that fit agrees with the catalogue PSF magnitudes to within 0.03 mag. The locus is the one measured above.
f2 = WORK + "/cand/full_F35_00287/sed.csv"
if os.path.exists(f2):
    T = pd.read_csv(f2); md = T.groupby("filt")[["m1", "m2"]].median(); r2 = dict(source="10_dossier.py two-PSF fit, median over dates", filters_fitted=sorted(md.index))
    chk = pd.read_csv(OUT + "/sed.csv").groupby("filt").m2.median()
    r2["dossier_minus_catalogue_for_B"] = {f: float(chk[f] - res["B"]["m_" + f]) for f in FILT}
    for nm, col in (("primary", "m1"), ("companion", "m2")):
        c1 = float(md.loc["F062", col] - md.loc["F146", col]); c2 = float(md.loc["F146", col] - md.loc["F184", col]); e = float(np.hypot(T[T.filt == "F146"]["e%s_njy" % col[1]].median() / T[T.filt == "F146"]["f%s_njy" % col[1]].median(),
                                                                                                                              T[T.filt == "F184"]["e%s_njy" % col[1]].median() / T[T.filt == "F184"]["f%s_njy" % col[1]].median()) * 1.0857)
        r2[nm] = dict(c1=c1, c2=c2, e_c2=e, dc2_from_locus=float(dev(c1, c2)), on_locus=bool(abs(dev(c1, c2)) <= TOL), mags={f: float(md.loc[f, col]) for f in md.index})
    res["F35_00287"] = r2; json.dump(res, open(OUT + "/three_band.json", "w"), indent=1); print(json.dumps(r2, indent=1))
    for k, nm in ((1, "primary"), (2, "companion")):
        if r2[nm]["on_locus"]:
            ev.append(dict(oid="F35_00287", comp=k, cls="stellar locus", source="17_pair_f35.py",
                           text="point-like and on the stellar locus in F062-F146 against F146-F184 (offset %+.2f mag; %d of %d spectroscopic quasars in the same field lie that close to it); its flux density falls by %.2f mag from F087 to F184" % (
                               r2[nm]["dc2_from_locus"], res["quasars_all"]["on_locus"], res["quasars_all"]["n"], r2[nm]["mags"]["F184"] - r2[nm]["mags"]["F087"])))
fn = WORK + "/extra_evidence.csv"
old = pd.read_csv(fn) if os.path.exists(fn) else pd.DataFrame(columns=["oid", "comp", "cls", "text", "source"])
pd.concat([old[old.source != "17_pair_f35.py"], pd.DataFrame(ev)], ignore_index=True).to_csv(fn, index=False)
