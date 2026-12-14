import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Frozen matching (RULES.md 2026-12-13): PM-propagated Gaia DR3+DR4 vs
# bright-tier (m158<=20) Roman 1061 parent + faint control stratum;
# primary radius 1.0"; sensitivities 0.5"/2.0"; nearest to 5";
# catalogue-position distances; 4 shifted controls (+-30" Dec, +-30" RA).
# Single F158 epoch for the whole field. Read-only sibling caches.
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree

OUT = "work/muse_1061orphan"; os.makedirs(OUT, exist_ok=True)
ARCSEC = 206264.80624709636
EE158 = 0.6184147
EPOCH_MJD = 61340.09829245081  # F158 median mjd_mid, exposures_1061.csv

def unit(ra, dec):
    r = np.radians(np.asarray(ra, float)); d = np.radians(np.asarray(dec, float))
    return np.column_stack([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])
def chord_to_arcsec(c):
    return 2 * np.arcsin(np.clip(c / 2, 0, 1)) * ARCSEC
def mjd_year(mjd): return 2000.0 + (np.asarray(mjd, float) - 51544.0) / 365.25
def propagate(ra, dec, pmra, pmdec, dt):
    ra = np.asarray(ra, float).copy(); dec = np.asarray(dec, float).copy()
    m = np.isfinite(pmra) & np.isfinite(pmdec) & np.isfinite(dt)
    ra[m] += (pmra[m] * dt[m] / 3.6e6) / np.cos(np.radians(dec[m]))
    dec[m] += pmdec[m] * dt[m] / 3.6e6
    return ra, dec

YEAR = float(mjd_year(EPOCH_MJD)); print("roman epoch year", YEAR, flush=True)

# ---- parents ----
cols = ["cell", "x", "y", "ra", "dec", "f2_f158", "e2_f158", "fwhm_f158", "ext_f158",
        "ndet_f158", "nsn5_f158", "ncov_f158", "f2_f062", "e2_f062"]
D = pd.read_parquet("work/muse_roman213excess/parent1061_dedup.parquet", columns=cols)
D = D.reset_index().rename(columns={"index": "rid"})
with np.errstate(divide="ignore", invalid="ignore"):
    flux = D.f2_f158.to_numpy(float) / EE158
    D["mag158"] = np.where(flux > 0, 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan)), np.nan)
    D["sn158"] = D.f2_f158.to_numpy(float) / D.e2_f158.to_numpy(float)
D["epoch_mjd"] = EPOCH_MJD
pt = np.isfinite(D.ra) & np.isfinite(D.dec) & np.isfinite(D.mag158) & (D.sn158 >= 10) & (D.ext_f158 <= 0.5)
bright = pt & (D.mag158 <= 20.0)
faint = pt & (D.mag158 > 20.0) & (D.mag158 <= 21.5)
P = D[bright | faint].copy()
P["parent"] = np.where(bright[bright | faint], "bright", "faint")
# nearest neighbour in deduped master (tangent plane), for all parents
ra_all = D.ra.to_numpy(float); dec_all = D.dec.to_numpy(float)
ra0 = np.deg2rad(np.nanmedian(ra_all)); dec0 = np.deg2rad(np.nanmedian(dec_all))
X = np.degrees(np.deg2rad(ra_all) * np.cos(dec0)) * 3600; Y = np.degrees(np.deg2rad(dec_all)) * 3600
pts = np.column_stack([X, Y]); ok = np.isfinite(pts).all(axis=1)
tree_all = cKDTree(pts[ok]); dd, _ = tree_all.query(pts[ok], k=2)
nn = np.full(len(D), np.nan); nn[ok] = dd[:, 1]
P["nn_arcsec"] = nn[P.rid.to_numpy(int)]
keep = ["rid", "cell", "x", "y", "ra", "dec", "mag158", "sn158", "ext_f158", "fwhm_f158",
        "ndet_f158", "nsn5_f158", "ncov_f158", "epoch_mjd", "nn_arcsec", "parent"]
P = P[keep].reset_index(drop=True)
print("parents", len(P), P.parent.value_counts().to_dict(), flush=True)

# ---- Gaia catalogues (read-only sibling cones) ----
log = {"roman_epoch_year": YEAR}
trees = {}
for name, path in (("dr3", "work/muse_roman213excess/gaia_DR3_1061cone.csv"),
                   ("dr4", "work/muse_roman213excess/gaia_DR4_1061cone.csv")):
    G = pd.read_csv(path, usecols=["source_id", "ra", "dec", "pmra", "pmdec",
                                   "phot_g_mean_mag", "ref_epoch"], low_memory=False)
    nraw = len(G); G = G.drop_duplicates("source_id")
    log[f"{name}_raw"] = int(nraw); log[f"{name}_dedup"] = int(len(G))
    for c in ("ra", "dec", "pmra", "pmdec", "phot_g_mean_mag", "ref_epoch"):
        G[c] = pd.to_numeric(G[c], errors="coerce")
    dt = YEAR - G.ref_epoch.to_numpy(float)
    pra, pdec = propagate(G.ra.values, G.dec.values, G.pmra.values, G.pmdec.values, dt)
    okm = np.isfinite(pra) & np.isfinite(pdec)
    trees[name] = (cKDTree(unit(pra[okm], pdec[okm])), G.source_id.values[okm],
                   G.phot_g_mean_mag.values[okm], cKDTree(unit(G.ra.values[okm], G.dec.values[okm])))
    print(name, log[f"{name}_raw"], "->", log[f"{name}_dedup"], flush=True)
    del G

def query(name, ra, dec, rmax=5.0):
    tree, sid, gmag, ctree = trees[name]
    chord = 2 * np.sin((rmax / ARCSEC) / 2)  # Amendment A3: rmax/ARCSEC is already radians
    d, i = tree.query(unit(ra, dec), distance_upper_bound=chord, workers=1)
    fin = np.isfinite(d) & (i < len(sid))
    sep = np.where(fin, chord_to_arcsec(np.where(fin, d, 0)), np.inf)
    out_sid = np.where(fin, sid[np.where(fin, i, 0)], -1)
    out_g = np.where(fin, gmag[np.where(fin, i, 0)], np.nan)
    dc, ic = ctree.query(unit(ra, dec), distance_upper_bound=chord, workers=1)
    finc = np.isfinite(dc) & (ic < len(sid))
    sepc = np.where(finc, chord_to_arcsec(np.where(finc, dc, 0)), np.inf)
    out_sidc = np.where(finc, sid[np.where(finc, ic, 0)], -1)
    return sep, out_sid, out_g, sepc, out_sidc

shifts = {"real": (0.0, 0.0), "dec_p30": (0.0, 30.0), "dec_m30": (0.0, -30.0),
          "ra_p30": (30.0, 0.0), "ra_m30": (-30.0, 0.0)}
for sname, (dra_as, ddec_as) in shifts.items():
    dra = dra_as / np.cos(np.radians(P.dec.values)) / 3600.0; ddec = ddec_as / 3600.0
    qra = (P.ra.values + dra) % 360.0; qdec = P.dec.values + ddec
    cols_out = {}
    for cat in ("dr3", "dr4"):
        sep, sid, gm, sepc, sidc = query(cat, qra, qdec)
        cols_out[f"{cat}_dprop"] = sep; cols_out[f"{cat}_id"] = sid; cols_out[f"{cat}_g"] = gm
        cols_out[f"{cat}_dcat"] = sepc; cols_out[f"{cat}_idcat"] = sidc
    if sname == "real":
        R = P.copy()
        for k, v in cols_out.items(): R[k] = v
    else:
        M = pd.DataFrame({"rid": P.rid.values, "parent": P.parent.values})
        for k, v in cols_out.items(): M[k] = v
        M.to_parquet(f"{OUT}/match_shift_{sname}.parquet", compression="zstd")
    print("shift done", sname, flush=True); del cols_out

R.to_parquet(f"{OUT}/match_real.parquet", compression="zstd")
json.dump(log, open(f"{OUT}/match_log.json", "w"), indent=2)
print("saved", len(R), log)
