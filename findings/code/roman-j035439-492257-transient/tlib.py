"""Shared library for the catalogue-level transient search (see work/transients/CUTS_preregistered.txt).
All numerical cuts live here as module constants."""
import os, glob, numpy as np, pandas as pd
import pyarrow as _pa; _pa.set_cpu_count(4); _pa.set_io_thread_count(4)   # stay within the shared-machine thread budget
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

# ---------------- pre-registered constants ----------------
SN_PSF_MIN = 10.0          # D1
SN_AP2_MIN = 5.0           # D1
OKBITS = 4 | 4096 | 8192   # D2: JUMP_DET, WARM, LOW_QE allowed
PSF_FLAGS_OK = (0, 1)      # D3
SHARP_LO, SHARP_HI = 0.15, 1.50   # D4
EDGE_PIX = 15              # D5
R_CLUSTER = 0.10           # arcsec, P
R_ABSENT = 0.30            # arcsec, A
R_ISOL = 1.00              # arcsec, class A/B boundary
FOOT_MARGIN = 5.0          # arcsec, A
R_XFILT = 0.15             # arcsec, cross-filter association
FC_SIG = 8.0; FC_DMAG = 0.20; FC_SYS = 0.03; FC_AP2_SIG = 3.0   # F
ARC = 3600.0

CAT_COLS = ["ra", "dec", "ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper02_flux", "aper02_flux_err",
            "aper04_flux", "aper04_flux_err", "sharpness", "is_extended", "fwhm", "image_flags", "warning_flags", "psf_flags"]

def abmag(f): return 31.4 - 2.5 * np.log10(f)

def tan_project(ra, dec, ra0, dec0):
    """gnomonic projection -> (xi, eta) in arcsec"""
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float)); a0 = np.radians(ra0); d0 = np.radians(dec0)
    c = np.sin(d0) * np.sin(dec) + np.cos(d0) * np.cos(dec) * np.cos(ra - a0)
    xi = np.cos(dec) * np.sin(ra - a0) / c
    eta = (np.cos(d0) * np.sin(dec) - np.sin(d0) * np.cos(dec) * np.cos(ra - a0)) / c
    return np.degrees(xi) * ARC, np.degrees(eta) * ARC

def tan_deproject(xi, eta, ra0, dec0):
    xi = np.radians(np.asarray(xi, float) / ARC); eta = np.radians(np.asarray(eta, float) / ARC); a0 = np.radians(ra0); d0 = np.radians(dec0)
    rho = np.hypot(xi, eta); c = np.arctan(rho)
    with np.errstate(invalid="ignore", divide="ignore"):
        dec = np.arcsin(np.cos(c) * np.sin(d0) + np.where(rho > 0, eta * np.sin(c) * np.cos(d0) / rho, 0))
        ra = a0 + np.arctan2(xi * np.sin(c), rho * np.cos(d0) * np.cos(c) - eta * np.sin(d0) * np.sin(c))
    ra = np.where(rho > 0, ra, a0); dec = np.where(rho > 0, dec, d0)
    return np.degrees(ra) % 360, np.degrees(dec)

def load_exposure_table(progs):
    """exposure index rows for the programs + pixel-set key (identical pointing & roll => same pixels on sky)"""
    d = pd.concat([pd.read_csv("data/index/exposures_%s.csv" % p).assign(prog=str(p)) for p in progs], ignore_index=True)
    d["filt"] = d.filt.str.lower()
    # pixel set = friends-of-friends group of exposures with pointing within 2" and roll within 0.02 deg
    # (first version used rounded ra/dec/roll strings, which can split one pointing across a rounding boundary)
    u = np.c_[d.ra_ref * np.cos(np.radians(d.dec_ref)) * 3600 / 2.0, d.dec_ref * 3600 / 2.0, d.roll_ref / 0.02]
    pr = cKDTree(u).query_pairs(1.0, output_type="ndarray")
    lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(d), len(d))), directed=False)[1]
    d["pixset"] = ["ps%04d" % i for i in lab]
    d["visit"] = d.exp.str[:20]
    return d

def load_catalogs(prog_of_exp, exps, filt, ra0, dec0):
    """concatenate compact per-exposure catalogues; adds exp index, tangent-plane coords, S/N and the 'good' flag"""
    out = []
    for e in exps:
        f = "work/transients/cat/%s/%s_%s.parquet" % (prog_of_exp[e], e, filt)
        if not os.path.exists(f): continue
        t = pd.read_parquet(f, columns=CAT_COLS); t["exp"] = e; out.append(t)   # only the columns the selection uses (I/O and memory)
    d = pd.concat(out, ignore_index=True)
    d["xi"], d["eta"] = tan_project(d.ra_psf, d.dec_psf, ra0, dec0)
    d["xic"], d["etac"] = tan_project(d.ra, d.dec, ra0, dec0)
    d["sn_psf"] = d.psf_flux / d.psf_flux_err; d["sn_ap2"] = d.aper02_flux / d.aper02_flux_err
    d["good"] = good_mask(d)
    return d

def good_mask(d):
    return ((d.sn_psf >= SN_PSF_MIN) & (d.sn_ap2 >= SN_AP2_MIN) & ((d.image_flags.values & ~OKBITS) == 0)
            & (d.warning_flags == 0) & d.psf_flags.isin(PSF_FLAGS_OK) & (d.sharpness >= SHARP_LO) & (d.sharpness <= SHARP_HI)
            & (d.x_psf >= EDGE_PIX) & (d.x_psf <= 4087 - EDGE_PIX) & (d.y_psf >= EDGE_PIX) & (d.y_psf <= 4087 - EDGE_PIX)
            & np.isfinite(d.xi) & np.isfinite(d.eta)).values

def load_footprints(progs, ra0, dec0):
    """per detector-exposure footprint polygons in the tangent plane: dict exp -> list of (det, 4x2 array arcsec)"""
    fp = {}
    for p in progs:
        t = pd.read_csv("work/transients/cat/%s/footprints.csv" % p)
        for r in t.itertuples():
            v = np.array(r.s_region.replace("POLYGON ICRS", "").split(), float).reshape(-1, 2)
            x, y = tan_project(v[:, 0], v[:, 1], ra0, dec0)
            fp.setdefault((r.exp, r.filt), []).append((r.det, np.c_[x, y]))
    return fp

def inside_margin(px, py, poly, margin):
    """True where point is inside the convex quadrilateral by at least `margin` arcsec"""
    c = poly.mean(0); ok = np.ones(len(px), bool)
    for i in range(len(poly)):
        a = poly[i]; b = poly[(i + 1) % len(poly)]
        n = np.array([-(b[1] - a[1]), b[0] - a[0]]); n = n / np.hypot(*n)
        if np.dot(c - a, n) < 0: n = -n
        ok &= ((px - a[0]) * n[0] + (py - a[1]) * n[1]) >= margin
    return ok

def coverage(px, py, exps, filt, fp, pixset_of_exp, margin=FOOT_MARGIN):
    """number of exposures and of distinct pixel sets covering each point"""
    nexp = np.zeros(len(px), int); sets = [set() for _ in range(len(px))]
    for e in exps:
        cov = np.zeros(len(px), bool)
        for det, poly in fp.get((e, filt), []):
            cov |= inside_margin(px, py, poly, margin)
        nexp += cov
        for i in np.where(cov)[0]: sets[i].add(pixset_of_exp[e])
    return nexp, np.array([len(s) for s in sets])

def cluster_present(d, exps, pixset_of_exp, min_pixsets=2, min_exp=2):
    """P: clusters of good detections within R_CLUSTER from >= min_pixsets pixel sets (and >= min_exp exposures).
    returns DataFrame of clusters with weighted fluxes."""
    g = d[d.good & d.exp.isin(exps)].reset_index(drop=True)
    if len(g) == 0: return pd.DataFrame()
    xy = np.c_[g.xi.values, g.eta.values]
    pairs = cKDTree(xy).query_pairs(R_CLUSTER, output_type="ndarray")
    n = len(g)
    lab = connected_components(coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(n, n)), directed=False)[1]
    g["cl"] = lab; g["pixset"] = g.exp.map(pixset_of_exp)
    g["w4"] = 1 / g.aper04_flux_err ** 2; g["w2"] = 1 / g.aper02_flux_err ** 2; g["wp"] = 1 / g.psf_flux_err ** 2
    for c, w in (("aper04_flux", "w4"), ("aper02_flux", "w2"), ("psf_flux", "wp")): g["_" + c] = g[c] * g[w]
    a = g.groupby("cl").agg(xi=("xi", "mean"), eta=("eta", "mean"), nexp=("exp", "nunique"), npix=("pixset", "nunique"), ndet=("exp", "size"),
                            sw4=("w4", "sum"), s4=("_aper04_flux", "sum"), sw2=("w2", "sum"), s2=("_aper02_flux", "sum"),
                            swp=("wp", "sum"), sp=("_psf_flux", "sum"), sn_min=("sn_psf", "min"), sn_med=("sn_psf", "median"),
                            sharp=("sharpness", "median"), ext=("is_extended", "mean"), fwhm=("fwhm", "median"),
                            sd_xi=("xi", "std"), sd_eta=("eta", "std"), psf_sd=("psf_flux", "std"))
    a = a[(a.npix >= min_pixsets) & (a.nexp >= min_exp)].copy()
    a["f4"] = a.s4 / a.sw4; a["e4"] = a.sw4 ** -0.5; a["f2"] = a.s2 / a.sw2; a["e2"] = a.sw2 ** -0.5; a["fp"] = a.sp / a.swp; a["ep"] = a.swp ** -0.5
    return a.drop(columns=["sw4", "s4", "sw2", "s2", "swp", "sp"]).reset_index(drop=True)

def nearest_any(d, exps, px, py):
    """distance (arcsec) from each point to the nearest catalogue row of ANY quality in exps (psf or centroid position)"""
    r = d[d.exp.isin(exps)]
    if len(r) == 0: return np.full(len(px), np.inf)
    ok1 = np.isfinite(r.xi.values) & np.isfinite(r.eta.values); ok2 = np.isfinite(r.xic.values) & np.isfinite(r.etac.values)
    pts = np.r_[np.c_[r.xi.values[ok1], r.eta.values[ok1]], np.c_[r.xic.values[ok2], r.etac.values[ok2]]]
    dist, _ = cKDTree(pts).query(np.c_[px, py], k=1)
    return dist

def select_transient(d, S, R, filt, fp, pixset_of_exp, min_pixsets=2):
    """T: present in S, absent in R.  returns candidate table (class A/B)."""
    a = cluster_present(d, S, pixset_of_exp, min_pixsets=min_pixsets)
    if len(a) == 0: return a, 0
    nexpR, npixR = coverage(a.xi.values, a.eta.values, R, filt, fp, pixset_of_exp)
    a["covR_exp"] = nexpR; a["covR_pix"] = npixR
    a = a[(a.covR_pix >= min_pixsets) & (a.covR_exp >= 2)].copy()
    ntest = len(a)                                   # number of S sources that could have been flagged
    a["dR"] = nearest_any(d, R, a.xi.values, a.eta.values)
    c = a[a.dR > R_ABSENT].copy()
    c["cls"] = np.where(c.dR > R_ISOL, "A", "B")
    return c.reset_index(drop=True), ntest

def select_fluxchange(d, S, R, pixset_of_exp, min_pixsets=2):
    """F: present in both S and R, significant aper04 flux change."""
    a = cluster_present(d, S, pixset_of_exp, min_pixsets); b = cluster_present(d, R, pixset_of_exp, min_pixsets)
    if len(a) == 0 or len(b) == 0: return pd.DataFrame(), 0
    dist, j = cKDTree(np.c_[b.xi, b.eta]).query(np.c_[a.xi, a.eta], k=1)
    m = dist <= R_CLUSTER
    a = a[m].reset_index(drop=True); b = b.iloc[j[m]].reset_index(drop=True)
    o = pd.DataFrame(dict(xi=a.xi, eta=a.eta, fS=a.f4, fR=b.f4, f2S=a.f2, f2R=b.f2, fpS=a.fp, fpR=b.fp, epS=a.ep, epR=b.ep,
                          nS=a.nexp, nR=b.nexp, ext=a.ext, sharp=a.sharp, fwhm=a.fwhm))
    sS = np.hypot(a.e4, FC_SYS * a.f4); sR = np.hypot(b.e4, FC_SYS * b.f4)
    o["sig"] = (a.f4 - b.f4) / np.hypot(sS, sR)
    o["eS"] = sS; o["eR"] = sR
    with np.errstate(invalid="ignore", divide="ignore"): o["dmag"] = -2.5 * np.log10(a.f4 / b.f4)     # negative = brighter in S
    s2S = np.hypot(a.e2, FC_SYS * a.f2); s2R = np.hypot(b.e2, FC_SYS * b.f2)
    o["sig2"] = (a.f2 - b.f2) / np.hypot(s2S, s2R)
    ntest = len(o)
    sel = (np.abs(o.sig) >= FC_SIG) & (np.abs(o.dmag) >= FC_DMAG) & (np.sign(o.sig2) == np.sign(o.sig)) & (np.abs(o.sig2) >= FC_AP2_SIG)
    return o[sel].reset_index(drop=True), ntest

def merge_filters(cands, r=R_XFILT):
    """cands: dict filt -> DataFrame with xi, eta. Returns one row per sky position with the list of filters."""
    rows = []
    for f, c in cands.items():
        if len(c): rows.append(c.assign(filt=f))
    if not rows: return pd.DataFrame()
    a = pd.concat(rows, ignore_index=True)
    xy = np.c_[a.xi.values, a.eta.values]; n = len(a)
    pairs = cKDTree(xy).query_pairs(r, output_type="ndarray")
    lab = connected_components(coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(n, n)), directed=False)[1]
    a["grp"] = lab
    return a
