#!/usr/bin/env python
"""Step 1 (program 1092 only): light-curve matrices for the 15.7-hour F184 stare (104 exposures of 307 s,
2026-11-12/13), built from the per-exposure L4 catalogues with HTTP range requests.  Adapted from
code/m13/01_build_lc.py (matching logic unchanged); exposure list from data/index/keys.tsv, exposure
times from the catalogue metadata.  One process, network threads only.

Usage:  01_build_lc_1092.py [--dets wfi01,wfi02] [--threads 8]
"""
import os, sys, time, argparse, json, warnings
import numpy as np
warnings.simplefilter("ignore")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "lmc"))
from common import read_remote_parquet_columns, http_range, session      # generic helpers (read-only import)
from scipy.spatial import cKDTree

PROG = "roman/public/1092/"
FILT = "f184"
DETS = [f"wfi{i:02d}" for i in range(1, 19)]
WORK = os.path.join(ROOT, "work", "exoplanet")
LCDIR = os.path.join(WORK, "lc1092")
_SIZES = None


def load_sizes():
    global _SIZES
    if _SIZES is None:
        _SIZES = {}
        with open(os.path.join(ROOT, "data", "index", "keys.tsv")) as f:
            for line in f:
                if line.startswith(PROG + "L4/") and "_cat.parquet" in line and "_p_" not in line:
                    k, m, s = line.rstrip("\n").split("\t"); _SIZES[k] = int(s)
    return _SIZES


def cat_key(exp, det):
    return f"{PROG}L4/{exp}_{det}_{FILT}_cat.parquet"


def load_exposures():
    import pandas as pd
    exps = sorted({k.split("/")[-1].split("_wfi")[0] for k in load_sizes()})
    return pd.DataFrame(dict(exp=exps, date=0))

COLS = ["x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper01_flux", "aper02_flux", "aper04_flux",
        "aper_bkg_flux", "image_flags", "psf_flags", "psf_gof"]
REFCOLS = COLS + ["ra", "dec", "ra_psf", "dec_psf", "kron_flux", "fwhm", "aper08_flux", "nn_distance", "sharpness", "is_extended",
                  "x_centroid_win", "y_centroid_win", "warning_flags", "segment_flux"]
MATCH_R = 0.5      # pixels, after affine alignment
SIZES = None


def affine_fit(xr, yr, xe, ye):
    """Least-squares affine map (xr,yr) -> (xe,ye)."""
    A = np.c_[np.ones_like(xr), xr - 2044, yr - 2044]
    cx, *_ = np.linalg.lstsq(A, xe, rcond=None)
    cy, *_ = np.linalg.lstsq(A, ye, rcond=None)
    return cx, cy


def affine_apply(c, xr, yr):
    cx, cy = c
    return cx[0] + cx[1] * (xr - 2044) + cx[2] * (yr - 2044), cy[0] + cy[1] * (xr - 2044) + cy[2] * (yr - 2044)


def match_one(args):
    """Fetch one exposure catalogue and match to the reference list. Returns compact arrays."""
    exp, det, xr, yr, bright = args
    global SIZES
    if SIZES is None: SIZES = load_sizes()
    key = cat_key(exp, det)
    try:
        c, meta, nb = read_remote_parquet_columns(key, SIZES[key], COLS)
    except Exception as e:
        return exp, None, repr(e)
    ok = np.isfinite(c["x_psf"]) & np.isfinite(c["y_psf"])
    xe = np.where(ok, c["x_psf"], -1e5).astype("f8"); ye = np.where(ok, c["y_psf"], -1e5).astype("f8")
    tree = cKDTree(np.c_[xe, ye])
    # stage 1: coarse shift from the peak of the offset histogram between bright reference
    # stars near the detector centre and the brightest exposure sources.  (The pointing drifts
    # by several pixels and, on the first date, the roll drifts by 0.23 deg, so offsets vary
    # across the detector; the central region keeps the histogram peak compact.)
    fe = np.where(ok, np.nan_to_num(c["psf_flux"], nan=0.0), 0.0)
    be = np.argsort(-fe)[:min(12000, max(len(fe) // 2, 800))]
    tb = cKDTree(np.c_[xe[be], ye[be]])
    cen = bright[np.hypot(xr[bright] - 2044, yr[bright] - 2044) < 900]
    K = 12
    d, j = tb.query(np.c_[xr[cen], yr[cen]], k=K, distance_upper_bound=40.0)
    g = np.isfinite(d)
    ii = np.repeat(np.arange(len(cen)), K).reshape(-1, K)[g]
    ox = xe[be][j[g]] - xr[cen][ii]; oy = ye[be][j[g]] - yr[cen][ii]
    H, xed, yed = np.histogram2d(ox, oy, bins=80, range=[[-40, 40], [-40, 40]])
    px, py = np.unravel_index(np.argmax(H), H.shape)
    sx0 = 0.5 * (xed[px] + xed[px + 1]); sy0 = 0.5 * (yed[py] + yed[py + 1])
    near = (np.abs(ox - sx0) < 1.5) & (np.abs(oy - sy0) < 1.5)
    if near.sum() < 30:
        return exp, None, f"coarse shift failed ({near.sum()} pairs)"
    sx = np.median(ox[near]); sy = np.median(oy[near])
    # stage 2: affine from bright stars, shrinking radius; bright-to-bright matching is
    # unambiguous (mean separation of the 12000 brightest sources is ~37 pix)
    cf = (np.array([2044 + sx, 1.0, 0.0]), np.array([2044 + sy, 0.0, 1.0]))
    for rad, tr, idx in ((5.0, tb, be), (1.5, tb, be), (0.7, tree, None), (0.5, tree, None)):
        xp, yp = affine_apply(cf, xr[bright], yr[bright])
        d, j = tr.query(np.c_[xp, yp], distance_upper_bound=rad)
        g = np.isfinite(d)
        if g.sum() < 60:
            return exp, None, f"affine stage failed ({g.sum()} matches at r={rad})"
        jj = j[g] if idx is None else idx[j[g]]
        cf = affine_fit(xr[bright][g], yr[bright][g], xe[jj], ye[jj])
    xp, yp = affine_apply(cf, xr, yr)
    d, j = tree.query(np.c_[xp, yp], distance_upper_bound=MATCH_R)
    m = np.isfinite(d)
    # uniqueness: an exposure source may serve only the closest reference star
    jj = np.where(m, j, -1)
    order = np.argsort(d)
    seen = np.zeros(len(xe) + 1, bool); keep = np.zeros(len(xr), bool)
    for i in order:
        if jj[i] < 0: break
        if not seen[jj[i]]:
            seen[jj[i]] = True; keep[i] = True
    m = keep
    n = len(xr)
    out = {}
    js = j[m]
    def put(name, dtype, fill, vals):
        a = np.full(n, fill, dtype); a[m] = vals; out[name] = a
    put("psf", "f4", np.nan, c["psf_flux"][js])
    put("err", "f2", np.nan, np.clip(c["psf_flux_err"][js], 0, 6e4))
    put("ap01", "f4", np.nan, c["aper01_flux"][js])
    put("ap02", "f4", np.nan, c["aper02_flux"][js])
    put("ap04", "f4", np.nan, c["aper04_flux"][js])
    put("bkg", "f2", np.nan, np.clip(c["aper_bkg_flux"][js], -6e4, 6e4))
    put("dx", "f2", np.nan, xe[js] - xp[m])
    put("dy", "f2", np.nan, ye[js] - yp[m])
    put("gof", "f2", np.nan, np.clip(np.nan_to_num(c["psf_gof"][js], nan=6e4), 0, 6e4))
    fl = c["image_flags"][js].astype("i8")
    put("iflag", "u2", 65535, ((fl & 0x7FFF) | (((fl >> 30) & 1) << 15)).astype("u2"))   # bit 15 = OTHER_BAD_PIXEL (bit 30)
    put("pflag", "i2", -1, np.clip(c["psf_flags"][js], 0, 32767).astype("i2"))
    info = dict(exp=exp, nsrc=int(len(xe)), nmatch=int(m.sum()), sx=float(cf[0][0] - 2044), sy=float(cf[1][0] - 2044),
                axx=float(cf[0][1]), axy=float(cf[0][2]), ayx=float(cf[1][1]), ayy=float(cf[1][2]),
                rms=float(np.sqrt(np.mean(d[m] ** 2))), nbytes=int(nb),
                start=meta.get("roman.meta.exposure.start_time"), end=meta.get("roman.meta.exposure.end_time"),
                exptime=float(meta.get("roman.meta.exposure.exposure_time", "nan")),
                zp_mjy=float(meta.get("roman.meta.photometry.conversion_megajanskys", "nan")))
    return exp, out, info


def build(det, date, exps, pool):
    import pandas as pd
    tag = f"{det}_d{date}"
    done = os.path.join(LCDIR, tag + ".done")
    if os.path.exists(done):
        print(tag, "already done", flush=True); return
    t0 = time.time()
    ex = exps[exps.date == date].reset_index(drop=True)
    refexp = ex.exp[len(ex) // 2]
    key = cat_key(refexp, det)
    ref, meta, _ = read_remote_parquet_columns(key, load_sizes()[key], REFCOLS)
    ref = pd.DataFrame(ref)
    good = np.isfinite(ref.x_psf) & np.isfinite(ref.y_psf) & np.isfinite(ref.psf_flux) & (ref.psf_flux > 0)
    ref = ref[good].reset_index(drop=True)
    ref.insert(0, "sid", np.arange(len(ref)))
    ref["refexp"] = refexp
    n, ne = len(ref), len(ex)
    xr = ref.x_psf.values.astype("f8"); yr = ref.y_psf.values.astype("f8")
    nb = len(ref)
    bright = np.argsort(-ref.psf_flux.values)[min(200, nb // 50):min(8200, max(nb // 3, 600))]   # skip the very brightest (saturated)
    spec = dict(psf="f4", err="f2", ap01="f4", ap02="f4", ap04="f4", bkg="f2", dx="f2", dy="f2", gof="f2", iflag="u2", pflag="i2")
    mm = {k: np.lib.format.open_memmap(os.path.join(LCDIR, f"{tag}_{k}.npy"), mode="w+", dtype=v, shape=(n, ne))
          for k, v in spec.items()}
    infos = [None] * ne
    idx = {e: i for i, e in enumerate(ex.exp)}
    fails = []
    for exp, out, info in pool.imap_unordered(match_one, [(e, det, xr, yr, bright) for e in ex.exp], chunksize=1):
        i = idx[exp]
        if out is None:
            fails.append((exp, info))
            for k, v in spec.items():
                mm[k][:, i] = 65535 if k == "iflag" else (-1 if k == "pflag" else np.nan)
            infos[i] = dict(exp=exp, nsrc=0, nmatch=0, error=str(info))
            continue
        for k in spec: mm[k][:, i] = out[k]
        infos[i] = info
    for k in mm: mm[k].flush()
    del mm
    inf = pd.DataFrame(infos)
    from astropy.time import Time
    st = Time(list(inf.start.values), scale="utc"); en = Time(list(inf.end.values), scale="utc")
    inf["mjd_mid"] = 0.5 * (st.mjd + en.mjd)
    order = np.argsort(inf.mjd_mid.values)      # (already time ordered: exposure names sort by time)
    assert np.all(np.diff(order) > 0)
    inf.to_csv(os.path.join(LCDIR, f"{tag}_exposures.csv"), index=False)
    ref.to_parquet(os.path.join(LCDIR, f"{tag}_ref.parquet"))
    with open(done, "w") as f:
        json.dump(dict(det=det, date=date, nstar=n, nexp=ne, nfail=len(fails), fails=fails, refexp=refexp,
                       seconds=time.time() - t0), f)
    print(f"{tag}: {n} ref stars x {ne} exposures, {len(fails)} failed, median match frac "
          f"{np.median(inf.nmatch) / n:.3f}, {time.time() - t0:.0f}s, {inf.nbytes.sum() / 1e9 if 'nbytes' in inf else 0:.2f} GB fetched", flush=True)


if __name__ == "__main__":
    from multiprocessing.pool import ThreadPool
    ap = argparse.ArgumentParser()
    ap.add_argument("--dets", default=",".join(DETS))
    ap.add_argument("--threads", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(LCDIR, exist_ok=True)
    exps = load_exposures()
    load_sizes()
    with ThreadPool(a.threads) as pool:
        for det in a.dets.split(","):
            for date in (0,):
                build(det, date, exps, pool)
    print("ALL DONE", flush=True)
