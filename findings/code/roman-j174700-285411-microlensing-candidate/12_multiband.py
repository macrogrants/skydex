"""Multi-band, multi-epoch differential photometry for a list of sky positions, from the compact
per-exposure catalogs (F146, F087, F213).  For every exposure/detector covering a target, the
target's 0.4" aperture flux is compared with the same exposure's fluxes of comparison stars within
40" (stars matched in the reference exposure of that filter); the result is the target's magnitude
relative to the local ensemble, per exposure, so no absolute calibration is needed.
Usage: 12_multiband.py <targets.csv with columns id,ra,dec> <out.csv> [filters=F146,F087,F213]"""
import os, sys, glob, warnings, numpy as np, pandas as pd
from functools import lru_cache
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from matplotlib.path import Path
warnings.simplefilter("ignore")
R_T = 0.15 / 3600; R_C = 40.0 / 3600


def index(filt):
    p = os.path.join(CAT, f"index_{filt.lower()}.csv")
    if os.path.exists(p):
        return pd.read_csv(p)
    ex = exposures(filt).set_index("exp")
    rows = []
    for f in sorted(glob.glob(os.path.join(CAT, filt.lower(), "*.npz"))):
        z = np.load(f)
        stem = os.path.basename(f)[:-4]
        exp = stem[:25]; det = stem[26:31]
        s = str(z["s_region"]).replace("POLYGON ICRS", "").split()
        if len(s) < 8 or exp not in ex.index:
            continue
        rows.append(dict(exp=exp, det=det, mjd=ex.loc[exp, "mjd_mid"], poly=" ".join(s[:8]), file=f))
    d = pd.DataFrame(rows); d.to_csv(p, index=False)
    return d


@lru_cache(maxsize=6)
def cat(file):
    z = np.load(file)
    ok = np.isfinite(z["ra_psf"]) & np.isfinite(z["dec_psf"]) & (z["aper04_flux"] > 0)
    return z["ra_psf"][ok], z["dec_psf"][ok], z["aper04_flux"][ok].astype(float), z["psf_flags"][ok]


def one_file(args):
    file, exp, det, mjd, filt, tl = args
    c0 = np.cos(np.radians(-29.4))
    z = np.load(file)
    ok = np.isfinite(z["ra_psf"]) & np.isfinite(z["dec_psf"]) & (z["aper04_flux"] > 0)
    ra, dec, fl = z["ra_psf"][ok], z["dec_psf"][ok], z["aper04_flux"][ok].astype(float)
    tree = cKDTree(np.c_[ra * c0, dec])
    out = []
    for tid, tra, tdec in tl:
        near = np.array(tree.query_ball_point([tra * c0, tdec], R_C))
        if len(near) < 10:
            continue
        d = np.hypot((ra[near] - tra) * c0, dec[near] - tdec)
        # keep the target candidate (nearest source) plus the 150 brightest neighbours as comparison stars
        jn = np.argmin(d)
        keep = np.argsort(fl[near])[::-1][:150]
        keep = np.concatenate([[jn], keep[keep != jn]])
        near = near[keep]; d = d[keep]
        hit = d[0] < R_T                     # target = nearest catalogued source within 0.15"
        out.append(dict(id=tid, filt=filt, exp=exp, det=det, mjd=mjd, matched=bool(hit), sep=float(d[0] * 3600),
                        flux=float(fl[near[0]]) if hit else np.nan, n2nd=float(np.sort(d)[1] * 3600),
                        comp_ra=ra[near[1:]].tolist(), comp_dec=dec[near[1:]].tolist(), comp_flux=fl[near[1:]].tolist()))
    return out


def run(targets, filt, nproc=int(os.environ.get("NPROC", "3"))):
    from multiprocessing import Pool
    I = index(filt)
    polys = [Path(np.array(p.split(), float).reshape(4, 2)) for p in I.poly]
    cen = np.array([np.array(p.split(), float).reshape(4, 2).mean(0) for p in I.poly])
    todo = {}
    tr = targets[["ra", "dec"]].values
    for k, P in enumerate(polys):
        cand = np.nonzero((np.abs(tr[:, 0] - cen[k, 0]) < 0.12) & (np.abs(tr[:, 1] - cen[k, 1]) < 0.1))[0]
        if len(cand):
            inside = P.contains_points(tr[cand])
            if inside.any():
                todo[k] = cand[inside]
    tasks = [(I.file[k], I.exp[k], I.det[k], I.mjd[k], filt, [(targets.id.values[i], tr[i, 0], tr[i, 1]) for i in todo[k]]) for k in sorted(todo, key=lambda k: I.file[k])]
    out = []
    with Pool(nproc) as p:
        for n, r in enumerate(p.imap_unordered(one_file, tasks, chunksize=4)):
            out += r
            if n % 200 == 0:
                print(filt, n, "of", len(tasks), "catalog files", flush=True)
    return out


def differential(rows):
    """Per target and filter: choose the exposure with most comparison stars as reference; magnitude of
    the target relative to the median comparison-star magnitude offset between each exposure and the reference."""
    res = []
    R = pd.DataFrame(rows)
    if not len(R):
        return R
    c0 = np.cos(np.radians(-29.4))
    for (tid, filt), g in R.groupby(["id", "filt"]):
        g = g.reset_index(drop=True)
        # reference exposure: a night-2 (2026-09-29/30) exposure in which the target is matched, with most comparison stars
        # (night-1 "_0001" exposures are trailed and must not be used as reference)
        nc = g.comp_flux.map(len).values.astype(float)
        pref = g.matched.values & (g.mjd.values > 61305) & (g.mjd.values < 61320)
        ref = g.iloc[np.where(pref, nc, nc * 1e-3 if pref.any() else nc).argmax()]
        rt = cKDTree(np.c_[np.array(ref.comp_ra) * c0, ref.comp_dec]); rf = np.array(ref.comp_flux)
        for _, r in g.iterrows():
            d, j = rt.query(np.c_[np.array(r.comp_ra) * c0, r.comp_dec], distance_upper_bound=0.15 / 3600)
            m = np.isfinite(d)
            cf = np.array(r.comp_flux)[m]; rr = rf[j[m]]
            # use comparison stars within a factor 10 of the target flux when possible
            dzp = -2.5 * np.log10(cf / rr)
            zp = np.median(dzp) if m.sum() >= 5 else np.nan       # exposure minus reference zero point from the common comparison stars
            res.append(dict(id=tid, filt=filt, exp=r.exp, det=r.det, mjd=r.mjd, matched=r.matched, sep=r.sep, n2nd=r.n2nd, ncomp=int(m.sum()),
                            zp=zp, zp_scatter=1.4826 * np.median(np.abs(dzp - zp)) if m.sum() >= 5 else np.nan,
                            mag_inst=-2.5 * np.log10(r.flux * 1e-9 / 3631) if r.matched else np.nan))
    D = pd.DataFrame(res)
    D["mag"] = D.mag_inst - D.zp       # magnitude on the reference exposure's scale
    return D


if __name__ == "__main__":
    T = pd.read_csv(sys.argv[1])
    filters = (sys.argv[3] if len(sys.argv) > 3 else "F146,F087,F213").split(",")
    rows = []
    for f in filters:
        rows += run(T, f)
    pd.to_pickle(rows, sys.argv[2] + ".rows.pkl")
    D = differential(rows)
    D.to_csv(sys.argv[2], index=False)
    print("wrote", sys.argv[2], len(D), "rows")
