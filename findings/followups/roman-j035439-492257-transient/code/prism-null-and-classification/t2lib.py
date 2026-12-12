"""Library of the second transient search (code/transients2).  Catalogue level: per-exposure L4 catalogues of any set of programs,
epochs defined by time gaps, sources associated across all exposures of a filter, then a source x epoch table.
All numerical cuts are read from a cuts dictionary (work/transients2/CUTS_v2_*.json once frozen); nothing is hard-wired here."""
import os, re, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ARC = 3600.0
DQBITS = {0: "DO_NOT_USE", 1: "SATURATED", 2: "JUMP_DET", 3: "DROPOUT", 4: "GW_AFFECTED_DATA", 5: "PERSISTENCE", 6: "AD_FLOOR", 7: "OUTLIER",
          8: "UNRELIABLE_ERROR", 9: "NON_SCIENCE", 10: "DEAD", 11: "HOT", 12: "WARM", 13: "LOW_QE", 15: "TELEGRAPH", 16: "NONLINEAR",
          17: "BAD_REF_PIXEL", 18: "NO_FLAT_FIELD", 19: "NO_GAIN_VALUE", 20: "NO_LIN_CORR", 21: "NO_SAT_CHECK", 22: "UNRELIABLE_BIAS",
          23: "UNRELIABLE_DARK", 24: "UNRELIABLE_SLOPE", 25: "UNRELIABLE_FLAT", 28: "UNRELIABLE_RESET", 30: "OTHER_BAD_PIXEL", 31: "REFERENCE_PIXEL"}
CAT_COLS = ["ra", "dec", "ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err",
            "aper08_flux", "aper08_flux_err", "kron_flux", "sharpness", "is_extended", "fwhm", "image_flags", "warning_flags", "psf_flags", "det",
            "segment_area", "nn_distance"]

def abmag(f):
    with np.errstate(invalid="ignore", divide="ignore"): return 31.4 - 2.5 * np.log10(f)

def catdir(prog):
    a = "work/transients2/cat/%s" % prog
    return a if os.path.exists(a + "/footprints.csv") else "work/transients/cat/%s" % prog

def tan_project(ra, dec, ra0, dec0):
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float)); a0 = np.radians(ra0); d0 = np.radians(dec0)
    c = np.sin(d0) * np.sin(dec) + np.cos(d0) * np.cos(dec) * np.cos(ra - a0)
    xi = np.cos(dec) * np.sin(ra - a0) / c; eta = (np.cos(d0) * np.sin(dec) - np.sin(d0) * np.cos(dec) * np.cos(ra - a0)) / c
    return np.degrees(xi) * ARC, np.degrees(eta) * ARC

def tan_deproject(xi, eta, ra0, dec0):
    xi = np.radians(np.asarray(xi, float) / ARC); eta = np.radians(np.asarray(eta, float) / ARC); a0 = np.radians(ra0); d0 = np.radians(dec0)
    rho = np.hypot(xi, eta); c = np.arctan(rho)
    with np.errstate(invalid="ignore", divide="ignore"):
        dec = np.arcsin(np.cos(c) * np.sin(d0) + np.where(rho > 0, eta * np.sin(c) * np.cos(d0) / rho, 0))
        ra = a0 + np.arctan2(xi * np.sin(c), rho * np.cos(d0) * np.cos(c) - eta * np.sin(d0) * np.sin(c))
    return np.degrees(np.where(rho > 0, ra, a0)) % 360, np.degrees(np.where(rho > 0, dec, d0))

def sep_arcsec(ra1, dec1, ra2, dec2):
    """great-circle separation in arcsec (haversine).  Self-test in __main__: 1 deg in Dec = 3600 arcsec."""
    a1, d1, a2, d2 = map(np.radians, (ra1, dec1, ra2, dec2))
    h = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a2 - a1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(h))) * ARC

# ------------------------------------------------------------------ exposures, epochs, pixel sets
def load_exposures(progs, box=None, gap_days=0.5):
    """Exposure table from the footprint files of the given programs.
    Returns (E, FP): E one row per (exp, filt) with prog, mjd, date, exptime, pointing proxy, pixset, epoch;
    FP dict (exp, filt) -> list of (det, 4x2 array of ra,dec).  box = (ra_min, ra_max, dec_min, dec_max) keeps exposures whose
    footprint centre falls inside."""
    rows = []; FP = {}
    for p in progs:
        t = pd.read_csv(catdir(p) + "/footprints.csv")
        for r in t.itertuples():
            v = np.array(r.s_region.replace("POLYGON ICRS", "").split(), float).reshape(-1, 2)
            FP.setdefault((r.exp, r.filt), []).append((int(r.det), v))
        g = t.groupby(["exp", "filt"]).agg(t0=("t0", "first"), t1=("t1", "first"), ndet=("det", "nunique")).reset_index(); g["prog"] = str(p)
        if "exptime" in t.columns: g = g.merge(t.groupby(["exp", "filt"]).exptime.first().reset_index(), on=["exp", "filt"])
        rows.append(g)
    E = pd.concat(rows, ignore_index=True)
    from astropy.time import Time
    E["mjd"] = (Time(list(E.t0), scale="utc").mjd + Time(list(E.t1), scale="utc").mjd) / 2
    if "exptime" not in E.columns: E["exptime"] = np.nan
    E["exptime"] = E.exptime.fillna(pd.Series((Time(list(E.t1), scale="utc").mjd - Time(list(E.t0), scale="utc").mjd) * 86400.0, index=E.index))
    # pointing proxy: mean of all detector corners; orientation: position angle of the first edge of the lowest-numbered detector
    cra = []; cdec = []; pa = []; d0 = []
    for r in E.itertuples():
        f = sorted(FP[(r.exp, r.filt)], key=lambda x: x[0]); allv = np.concatenate([v for _, v in f])
        cra.append(np.degrees(np.arctan2(np.sin(np.radians(allv[:, 0])).mean(), np.cos(np.radians(allv[:, 0])).mean())) % 360); cdec.append(allv[:, 1].mean())
        v = f[0][1]; d0.append(f[0][0])
        pa.append(np.degrees(np.arctan2((v[1, 0] - v[0, 0]) * np.cos(np.radians(v[0, 1])), v[1, 1] - v[0, 1])))
    E["cra"] = cra; E["cdec"] = cdec; E["pa"] = pa; E["det0"] = d0
    if box is not None:
        E = E[(E.cra >= box[0]) & (E.cra <= box[1]) & (E.cdec >= box[2]) & (E.cdec <= box[3])].reset_index(drop=True)
    # pixel set: friends-of-friends, first-detector corner within 2" and orientation within 0.02 deg (and the same set of detectors start)
    c0 = np.array([sorted(FP[(r.exp, r.filt)], key=lambda x: x[0])[0][1][0] for r in E.itertuples()])
    u = np.c_[c0[:, 0] * np.cos(np.radians(c0[:, 1])) * ARC / 2.0, c0[:, 1] * ARC / 2.0, E.pa.values / 0.02, E.det0.values * 1e6]
    pr = cKDTree(u).query_pairs(1.0, output_type="ndarray")
    lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(E), len(E))), directed=False)[1]
    E["pixset"] = lab
    # epochs: gaps >= gap_days in the time-ordered list of all exposures of the field
    o = np.argsort(E.mjd.values); ep = np.zeros(len(E), int); k = 0; m = E.mjd.values
    for a, b in zip(o[:-1], o[1:]):
        if m[b] - m[a] >= gap_days: k += 1
        ep[b] = k
    E["epoch"] = ep; E["date"] = E.t0.str[:10]; E["visit"] = E.exp.str[:20]
    return E, FP

def inside_margin(px, py, poly, margin):
    c = poly.mean(0); ok = np.ones(len(px), bool)
    for i in range(len(poly)):
        a = poly[i]; b = poly[(i + 1) % len(poly)]
        n = np.array([-(b[1] - a[1]), b[0] - a[0]]); n = n / np.hypot(*n)
        if np.dot(c - a, n) < 0: n = -n
        ok &= ((px - a[0]) * n[0] + (py - a[1]) * n[1]) >= margin
    return ok

# ------------------------------------------------------------------ catalogues
def load_filter(E, filt, ra0, dec0, cols=CAT_COLS):
    """all rows of one filter; adds exposure index ie (row of E), tangent coords (psf position, falling back to centroid), S/N"""
    e = E[E.filt == filt]; out = []
    for i, r in zip(e.index, e.itertuples()):
        f = "%s/%s_%s.parquet" % (catdir(r.prog), r.exp, filt)
        if not os.path.exists(f): continue
        t = pd.read_parquet(f, columns=cols); t["ie"] = np.int32(i); out.append(t)
    if not out: return pd.DataFrame()
    d = pd.concat(out, ignore_index=True)
    for c in d.columns:
        if d[c].dtype == np.float64 and c not in ("ra", "dec", "ra_psf", "dec_psf"): d[c] = d[c].astype(np.float32)
    ok = np.isfinite(d.ra_psf.values) & np.isfinite(d.dec_psf.values)
    d["rap"] = np.where(ok, d.ra_psf.values, d.ra.values); d["decp"] = np.where(ok, d.dec_psf.values, d.dec.values)
    d["xi"], d["eta"] = tan_project(d.rap, d.decp, ra0, dec0)
    d["xic"], d["etac"] = tan_project(d.ra, d.dec, ra0, dec0)
    with np.errstate(invalid="ignore", divide="ignore"):
        d["sn_psf"] = (d.psf_flux / d.psf_flux_err).astype(np.float32); d["sn_ap2"] = (d.aper02_flux / d.aper02_flux_err).astype(np.float32)
        d["sn_ap4"] = (d.aper04_flux / d.aper04_flux_err).astype(np.float32)
    d["image_flags"] = d.image_flags.astype(np.int64)
    return d

def good_mask(d, C):
    """detection-quality mask from the cuts dictionary C (keys documented in the cuts file)"""
    m = np.isfinite(d.xi.values) & np.isfinite(d.eta.values)
    m &= (d.sn_psf.values >= C["sn_psf_min"]) & (d.sn_ap2.values >= C["sn_ap2_min"])
    m &= (d.image_flags.values & C["reject_bits"]) == 0
    if C.get("require_warning0", False): m &= d.warning_flags.values == 0
    if C.get("psf_flags_ok") is not None: m &= np.isin(d.psf_flags.values, C["psf_flags_ok"])
    m &= (d.sharpness.values >= C["sharp_lo"]) & (d.sharpness.values <= C["sharp_hi"])
    e = C["edge_pix"]; m &= (d.x_psf.values >= e) & (d.x_psf.values <= 4087 - e) & (d.y_psf.values >= e) & (d.y_psf.values <= 4087 - e)
    return m

def associate(xi, eta, order_key, r=0.10):
    """sequential association: rows are visited exposure by exposure (order_key = exposure index); a row joins the nearest existing
    object within r arcsec, otherwise starts a new one.  Returns object id per row and object positions (mean of members)."""
    oid = np.full(len(xi), -1, np.int64); ox = np.empty(0); oy = np.empty(0)
    o = np.argsort(order_key, kind="stable"); keys = order_key[o]; bounds = np.r_[0, np.flatnonzero(np.diff(keys)) + 1, len(o)]
    for a, b in zip(bounds[:-1], bounds[1:]):
        idx = o[a:b]; x = xi[idx]; y = eta[idx]
        if len(ox):
            dist, j = cKDTree(np.c_[ox, oy]).query(np.c_[x, y], k=1, distance_upper_bound=r); hit = np.isfinite(dist)
            oid[idx[hit]] = j[hit]
        else: hit = np.zeros(len(idx), bool)
        new = idx[~hit]
        if len(new):
            # rows of the same exposure closer than r to each other become one object (rare: deblend pairs)
            nx = xi[new]; ny = eta[new]; pr = cKDTree(np.c_[nx, ny]).query_pairs(r, output_type="ndarray")
            lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(new), len(new))), directed=False)[1]
            first = np.unique(lab, return_index=True)[1]
            oid[new] = len(ox) + lab
            cx = np.bincount(lab, nx) / np.bincount(lab); cy = np.bincount(lab, ny) / np.bincount(lab)
            ox = np.r_[ox, cx]; oy = np.r_[oy, cy]
    n = len(ox); cnt = np.bincount(oid, minlength=n)
    return oid, np.bincount(oid, xi, minlength=n) / cnt, np.bincount(oid, eta, minlength=n) / cnt

def exposure_noise(d, E):
    """per (exposure, detector): median psf_flux_err of faint point-like rows (5 < S/N < 30) = 1 sigma point-source noise (nJy)"""
    s = d[(d.sn_psf > 5) & (d.sn_psf < 30) & (~d.is_extended.astype(bool))]
    return s.groupby(["ie", "det"]).psf_flux_err.median().rename("sig1").reset_index()

def coverage_table(px, py, E, FP, filt, ra0, dec0, margin, noise=None):
    """for points (tangent plane, arcsec): list of covering (ie, det) per point as a long table [ip, ie, det] (+ sig1 if noise given)"""
    tree = cKDTree(np.c_[px, py]); rows = []
    for i, r in zip(E.index, E.itertuples()):
        if r.filt != filt: continue
        for det, v in FP[(r.exp, r.filt)]:
            x, y = tan_project(v[:, 0], v[:, 1], ra0, dec0); poly = np.c_[x, y]; c = poly.mean(0)
            idx = np.array(tree.query_ball_point(c, np.hypot(*(poly - c).T).max() + 1.0), dtype=int)
            if not len(idx): continue
            m = inside_margin(px[idx], py[idx], poly, margin)
            if m.any(): rows.append(np.c_[idx[m], np.full(m.sum(), i), np.full(m.sum(), det)])
    if not rows: return pd.DataFrame(columns=["ip", "ie", "det"])
    c = pd.DataFrame(np.concatenate(rows), columns=["ip", "ie", "det"])
    if noise is not None: c = c.merge(noise, on=["ie", "det"], how="left")
    return c

if __name__ == "__main__":
    print("unit check: 1 deg in Dec ->", sep_arcsec(10, 0, 10, 1), "arcsec; 1 deg in RA at Dec 60 ->", sep_arcsec(10, 60, 11, 60))
    x, y = tan_project(10.0, 1.0, 10.0, 0.0); print("tan_project 1 deg north ->", x, y)
