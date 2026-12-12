"""Forced-photometry light curves at fixed sky positions from Roman L2 cal images of ANY program (task 7 light-curve builder).
usage (from the project root):
    cls_lightcurve.py <cands.csv> <tag> [--cap 3] [--threads 2] [--stage plan,fetch,measure] [--recenter] [--filters f158,f184]
cands.csv: columns id, ra, dec  (optional: on_host = 1 for sources sitting on a galaxy -> difference fluxes are the primary product)
Stages (each resumable; outputs in work/transients2/cls/<tag>/):
  plan     cls_cover.cover(): every imaging detector-exposure of the release containing each position -> plan_all.csv;
           epochs = groups of exposures separated by > 0.5 d (per object and filter); at most --cap detector-exposures per
           object, epoch and filter are kept (different pixel positions first, exposures shared with other objects preferred) -> plan.csv
  fetch    data/dq/err of each selected cal file by HTTP range (calio.py; nothing is written but cutouts): 121x121 px cutouts
           (nJy/pixel) for every object on it -> cut/<id>/<name>.npz ; aperture photometry of the bright isolated point sources of
           that detector-exposure listed in its L4 catalogue -> stars/<name>.parquet (for aperture correction and zero points)
  measure  from the cutouts only: 0.2" and 0.4" radius aperture sums (5x5 sub-sampled), background = clipped median of a 1.0-2.0"
           annulus, noise = clipped scatter of the same measurement at random positions of the cutout, do-not-use pixel count.
           Calibration: (a) aperture -> total flux with the median catalogue-PSF-flux / aperture-flux ratio of the stars of the
           same detector-exposure (as in code/transients/06_forced.py); (b) relative zero point of each detector-exposure from
           stars seen in >= 3 detector-exposures of the same filter (catalogue PSF flux relative to the star's median), which
           removes chip-to-chip and date-to-date zero-point offsets.  Outputs:
              forced.csv        one row per object x detector-exposure
              lc_<id>.csv       per epoch and filter: weighted mean flux (nJy), error, S/N, AB or 3 sigma limit, chi2, and the
                                difference flux relative to the reference epoch of that filter (stated in the table: the faintest
                                epoch among those with error <= 1.5 x the median error; its own row has dflux = 0)
              lc_<id>.png       light curve;  cut_<id>.png  north-up cutouts (reference epoch, brightest epoch, difference)
           --recenter: shift each object's position by the median centroid offset of its S/N>10 detections before measuring."""
import sys, os, io, argparse, warnings, threading, json, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("cands"); ap.add_argument("tag"); ap.add_argument("--cap", type=int, default=3); ap.add_argument("--threads", type=int, default=2)
ap.add_argument("--stage", default="plan,fetch,measure"); ap.add_argument("--recenter", action="store_true"); ap.add_argument("--filters", default="")
ap.add_argument("--ids", default="", help="restrict to these ids (comma list)"); ap.add_argument("--nchunk", type=int, default=4)
a = ap.parse_args()
OUT = "work/transients2/cls/%s" % a.tag; os.makedirs(OUT, exist_ok=True)
cands = pd.read_csv(a.cands, dtype={"id": str})
if a.ids: cands = cands[cands.id.isin(a.ids.split(","))].reset_index(drop=True)
HALF = 60; R2 = 0.2 / 0.11; R4 = 0.4 / 0.11
stages = a.stage.split(",")
print = __import__("functools").partial(print, flush=True)

def apsum(img, x, y, r):
    x0, y0 = int(round(x)), int(round(y)); k = int(np.ceil(r)) + 1
    ys, xs = np.mgrid[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1]; sub = (np.arange(5) + 0.5) / 5 - 0.5; w = np.zeros(ys.shape)
    for dy in sub:
        for dx in sub: w += ((xs + dx - x) ** 2 + (ys + dy - y) ** 2) <= r * r
    w /= 25.0
    return float((img[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1] * w).sum()), w, (y0 - k, y0 + k + 1, x0 - k, x0 + k + 1)
_yy, _xx = np.mgrid[-18:19, -18:19]; _rr = np.hypot(_xx, _yy); _ANN = (_rr >= 9) & (_rr <= 18)
def annulus_bkg(img, x, y):
    x0, y0 = int(round(x)), int(round(y)); v = img[y0 - 18:y0 + 19, x0 - 18:x0 + 19]
    if v.shape != _ANN.shape: return np.nan
    v = v[_ANN]; v = v[np.isfinite(v)]
    for _ in range(3):
        if len(v) < 10: break
        m = np.median(v); s = 1.4826 * np.median(np.abs(v - m)); v = v[np.abs(v - m) < 3 * s + 1e-12]
    return float(np.median(v)) if len(v) else np.nan

# ------------------------------------------------------------------ plan
if "plan" in stages:
    import cls_cover
    pa = OUT + "/plan_all.csv"
    if os.path.exists(pa): P = pd.read_csv(pa, dtype={"id": str, "prog": str})
    else: P = cls_cover.cover(cands); P.to_csv(pa, index=False)
    P = P[P.id.isin(set(cands.id))].copy()
    if a.filters: P = P[P.filt.isin(a.filters.split(","))]
    P = P.sort_values(["id", "filt", "mjd"]).reset_index(drop=True)
    ep = np.zeros(len(P), int)
    for (i, f), g in P.groupby(["id", "filt"]):
        e = np.r_[0, np.cumsum(np.diff(g.mjd.values) > 0.5)]; ep[g.index] = e
    P["ep"] = ep; P["epoch"] = P.groupby(["id", "filt", "ep"]).start.transform("min").str[:10]
    nshare = P.groupby("key").id.nunique(); P["nshare"] = P.key.map(nshare)
    sel = set(); keep = np.zeros(len(P), bool)
    for (i, f, e), g in sorted(P.groupby(["id", "filt", "ep"]), key=lambda t: -t[1].nshare.max()):
        cap = a.cap + (1 if g.exptime.median() < 100 else 0)       # short exposures: one more
        g = g.assign(insel=g.key.isin(sel)).sort_values(["insel", "nshare", "mjd"], ascending=[False, False, True])
        chosen = []; pos = []
        for strict in (True, False):                                 # first pass: only new pixel positions (> 8 px from those chosen)
            for r in g.itertuples():
                if len(chosen) >= cap: break
                if r.Index in chosen: continue
                if strict and any(np.hypot(r.x - px, r.y - py) < 8 and d == r.det for px, py, d in pos): continue
                chosen.append(r.Index); pos.append((r.x, r.y, r.det)); sel.add(r.key)
        keep[chosen] = True
    S = P[keep].copy(); S.to_csv(OUT + "/plan.csv", index=False)
    print("plan: %d detector-exposures cover the %d positions; %d selected (cap %d) = %d distinct cal files" % (len(P), len(cands), len(S), a.cap, S.key.nunique()))
    print(S.groupby("id").agg(n=("key", "size"), progs=("prog", lambda v: ",".join(sorted(set(v)))), filters=("filt", lambda v: ",".join(sorted(set(v)))), epochs=("epoch", "nunique")).to_string())

# ------------------------------------------------------------------ fetch
if "fetch" in stages:
    import calio, cls_cover, pyarrow.parquet as pq, requests
    S = pd.read_csv(OUT + "/plan.csv", dtype={"id": str, "prog": str}); S = S[S.id.isin(set(cands.id))]
    os.makedirs(OUT + "/stars", exist_ok=True)
    CATCOLS = ["x_psf", "y_psf", "ra_psf", "dec_psf", "psf_flux", "psf_flux_err", "is_extended", "image_flags", "psf_flags", "nn_distance",
               "ra", "dec", "kron_flux", "kron_flux_err", "segment_flux", "aper04_flux", "aper04_flux_err", "aper08_flux", "aper08_flux_err", "fwhm", "semimajor", "semiminor",
               "kron_radius", "fluxfrac_radius_50", "ellipticity", "sharpness", "segment_area"]
    def load_cat(prog, exp, det, filt):
        for base in ("work/transients2/cat", "work/transients/cat"):
            f = "%s/%s/%s_%s.parquet" % (base, prog, exp, filt)
            if os.path.exists(f):
                try:
                    c = pd.read_parquet(f, columns=CATCOLS + ["det"]); return c[c.det == det]
                except Exception: pass
        k = "roman/public/%s/L4/%s_wfi%02d_%s_cat.parquet" % (prog, exp, det, filt)
        for t in range(4):
            try:
                r = requests.get(calio.B + k, headers=calio.UA, timeout=300); r.raise_for_status(); return pq.read_table(io.BytesIO(r.content), columns=CATCOLS).to_pandas()
            except Exception as e: err = e
        raise err
    def save_near(prog, g, name, rows_, c=None):
        """catalogue rows within 12 arcsec of each object (host identification), from the same L4 catalogue"""
        try:
            if c is None: c = load_cat(prog, g.exp.iloc[0], int(g.det.iloc[0]), g.filt.iloc[0])
            for r in rows_:
                q = cands[cands.id == r.id].iloc[0]; cd = np.cos(np.radians(q.dec))
                d = np.hypot((c.ra - q.ra) * cd, c.dec - q.dec) * 3600; n = c[d < 12].copy(); n["sep"] = d[d < 12]
                os.makedirs("%s/near/%s" % (OUT, r.id), exist_ok=True); n.to_parquet("%s/near/%s/%s.parquet" % (OUT, r.id, name))
        except Exception as e:
            print("  NEAR FAIL", name, repr(e)[:100])
    def work(item):
        key, g = item; name = os.path.basename(key)[:-9]; prog = g.prog.iloc[0]
        todo = [r for r in g.itertuples() if not os.path.exists("%s/cut/%s/%s.npz" % (OUT, r.id, name))]
        sf = "%s/stars/%s.parquet" % (OUT, name)
        nf = [r for r in g.itertuples() if not os.path.exists("%s/near/%s/%s.parquet" % (OUT, r.id, name))]
        if not todo and os.path.exists(sf):
            if nf: save_near(prog, g, name, nf)
            return 0
        try:
            arr, meta = calio.read_cal(key, nchunk=a.nchunk)
        except Exception as e:
            print("  CAL FAIL", name, repr(e)[:100]); return -1
        sc = meta["njy_per_pix"]; img = arr["data"].astype(np.float32) * np.float32(sc); dq = arr["dq"]; err = arr["err"].astype(np.float32) * np.float32(sc)
        bad = (dq & 1) > 0; med = float(np.nanmedian(img[::7, ::7][~bad[::7, ::7]])); imf = np.where(bad | ~np.isfinite(img), med, img)
        # stars
        if not os.path.exists(sf):
            try:
                c0 = load_cat(prog, g.exp.iloc[0], int(g.det.iloc[0]), g.filt.iloc[0]); save_near(prog, g, name, nf, c0)
                c = c0
                c = c[(~c.is_extended.astype(bool)) & (c.psf_flux / c.psf_flux_err > 50) & (c.image_flags == 0) & (c.psf_flags == 0) & (c.nn_distance > 2.5)
                      & (c.x_psf > 60) & (c.x_psf < 4027) & (c.y_psf > 60) & (c.y_psf < 4027)].nlargest(150, "psf_flux")
                rows = []
                for s in c.itertuples():
                    b = annulus_bkg(imf, s.x_psf, s.y_psf); o = dict(ra=s.ra_psf, dec=s.dec_psf, x=s.x_psf, y=s.y_psf, psf_flux=s.psf_flux, psf_flux_err=s.psf_flux_err)
                    for nm, r in (("ap02", R2), ("ap04", R4)):
                        sm, wt, (ya, yb, xa, xb) = apsum(imf, s.x_psf, s.y_psf, r); o[nm] = sm - b * wt.sum(); o["nbad_" + nm] = int(bad[ya:yb, xa:xb][wt > 0].sum())
                    rows.append(o)
                pd.DataFrame(rows, columns=["ra", "dec", "x", "y", "psf_flux", "psf_flux_err", "ap02", "nbad_ap02", "ap04", "nbad_ap04"]).to_parquet(sf)
            except Exception as e:
                print("  STAR FAIL", name, repr(e)[:100])
        # cutouts
        import asdf
        try:
            with asdf.open(cls_cover.wcs_path(prog, name)) as af:
                w = af["roman"]["wcs_l2"]
                for r in todo:
                    x0, y0 = int(round(r.x)), int(round(r.y))
                    def cut(A, fill):
                        o = np.full((2 * HALF + 1, 2 * HALF + 1), fill, dtype=A.dtype)
                        ya, yb, xa, xb = max(y0 - HALF, 0), min(y0 + HALF + 1, A.shape[0]), max(x0 - HALF, 0), min(x0 + HALF + 1, A.shape[1])
                        o[ya - (y0 - HALF):yb - (y0 - HALF), xa - (x0 - HALF):xb - (x0 - HALF)] = A[ya:yb, xa:xb]; return o
                    # local Jacobian: sky offsets (east, north; arcsec) per pixel step in x and in y
                    ra0, de0 = w(r.x, r.y); rax, dex = w(r.x + 1, r.y); ray, dey = w(r.x, r.y + 1); cd = np.cos(np.radians(de0))
                    J = np.array([[(rax - ra0) * cd * 3600, (ray - ra0) * cd * 3600], [(dex - de0) * 3600, (dey - de0) * 3600]])
                    os.makedirs("%s/cut/%s" % (OUT, r.id), exist_ok=True)
                    np.savez_compressed("%s/cut/%s/%s.npz" % (OUT, r.id, name), data=cut(img, np.float32(np.nan)), dq=cut(dq, np.uint32(1)), err=cut(err, np.float32(np.nan)),
                                        xy=np.array([r.x, r.y]), x0y0=np.array([x0, y0]), J=J, mjd=r.mjd, exptime=r.exptime, njy_per_pix=sc)
        except Exception as e:
            print("  CUT FAIL", name, repr(e)[:100]); return -1
        return 1
    items = sorted(S.groupby("key"), key=lambda t: (-t[1].id.nunique(), t[0]))
    print("fetch: %d cal files" % len(items))
    from concurrent.futures import ThreadPoolExecutor
    import time; t0 = time.time(); n = 0
    with ThreadPoolExecutor(a.threads) as pool:
        for k, r in enumerate(pool.map(work, items)):
            n += r == 1
            if k % 20 == 19: print("  %d / %d  (%d read, %.0f s)" % (k + 1, len(items), n, time.time() - t0))
    print("fetch done: %d read in %.0f s" % (n, time.time() - t0))

# ------------------------------------------------------------------ measure
if "measure" in stages:
    import cls_measure
    cls_measure.run(OUT, cands, recenter=a.recenter)
