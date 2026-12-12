"""Roman master source list for one field: cluster the per-exposure L4 detections of all filters (link 0.08 arcsec),
per-filter robust fluxes, and coverage counts from a polynomial WCS fitted to each catalogue.
usage: 03_master.py <field> [faint limit AB]
The optional faint limit (used for Carina, 22.5: 97 million detections do not fit in the memory allowance) drops fainter
detections after the WCS fit; stars that fade below it are then found by the disappearance channel (B).
Inputs : work/irvar/l4/<field>/*.parquet, work/irvar/l4/<field>_index.csv
Outputs: work/irvar/master/<field>_master.parquet  (one row per source; columns <stat>_<filter>)
         work/irvar/master/<field>_wcsfit.npz       (per detector-exposure polynomial sky->pixel, for coverage tests)
         work/irvar/master/<field>_det.parquet      (every detection with its cluster id, for light curves and beam sums)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, pyarrow.parquet as pq
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

field = sys.argv[1]
FAINT = float(sys.argv[2]) if len(sys.argv) > 2 else None
FMIN = 10 ** (-0.4 * (FAINT - 31.4)) if FAINT is not None else None      # nJy
LINK = 0.08            # arcsec, linking length between detections of one source
MARGIN = 12            # px from the detector edge for a position to count as covered
NX = 4088
OUT = os.environ.get("IRVAR_MASTER_OUT", os.path.join(W, "master")); os.makedirs(OUT, exist_ok=True)
ix = pd.read_csv(os.path.join(W, "l4", field + "_index.csv"))
ix = ix[ix.n > 50].reset_index(drop=True)
ix["filt"] = ix["instrument.optical_element"].str.lower()
ix["mjd"] = pd.to_datetime(ix["exposure.start_time"]).map(lambda t: t.to_julian_date() - 2400000.5)
COLS = ["ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper04_flux", "aper08_flux", "aper_bkg_flux",
        "sharpness", "fwhm", "is_extended", "image_flags", "psf_flags", "psf_gof", "ra_centroid", "dec_centroid"]


def powers(u, v, deg=3):
    return np.stack([u ** i * v ** j for i in range(deg + 1) for j in range(deg + 1 - i)], axis=1)


parts = []; wc = []
for k, r in ix.iterrows():
    t = pq.read_table(os.path.join(W, "l4", field, r.file + ".parquet"), columns=COLS).to_pandas()
    ra = t.ra_psf.values.copy(); dec = t.dec_psf.values.copy()
    bad = ~np.isfinite(ra) | ~np.isfinite(dec)
    ra[bad] = t.ra_centroid.values[bad]; dec[bad] = t.dec_centroid.values[bad]
    t["ra"] = ra; t["dec"] = dec
    P = np.array(r["wcsinfo.s_region"].replace("POLYGON ICRS", "").split(), float).reshape(-1, 2)
    rc, dc = P[:, 0].mean(), P[:, 1].mean()
    u = (ra - rc) * np.cos(np.radians(dc)) * 20.0; v = (dec - dc) * 20.0     # scaled to about +-1.5
    g = np.isfinite(u) & np.isfinite(t.x_psf.values) & (t.psf_flags.values == 0) & (t.psf_flux.values > 10 * t.psf_flux_err.values)
    A = powers(u[g], v[g])
    cx, *_ = np.linalg.lstsq(A, t.x_psf.values[g].astype(float), rcond=None)
    cy, *_ = np.linalg.lstsq(A, t.y_psf.values[g].astype(float), rcond=None)
    res = np.hypot(A @ cx - t.x_psf.values[g], A @ cy - t.y_psf.values[g])
    keep = res < 3 * np.median(res) + 0.05                                    # one clipping pass
    cx, *_ = np.linalg.lstsq(A[keep], t.x_psf.values[g][keep].astype(float), rcond=None)
    cy, *_ = np.linalg.lstsq(A[keep], t.y_psf.values[g][keep].astype(float), rcond=None)
    res = np.hypot(A[keep] @ cx - t.x_psf.values[g][keep], A[keep] @ cy - t.y_psf.values[g][keep])
    wc.append((rc, dc, cx, cy, float(np.median(res)), int(keep.sum())))
    t = t[np.isfinite(t.ra) & np.isfinite(t.psf_flux)].drop(columns=["ra_psf", "dec_psf", "ra_centroid", "dec_centroid"])
    if FMIN is not None:
        t = t[t.psf_flux.values >= FMIN]
        for c in ("x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper04_flux", "aper08_flux", "aper_bkg_flux", "sharpness", "fwhm", "psf_gof"):
            t[c] = t[c].astype(np.float32)
    t = t.assign(fi=np.int32(k))
    parts.append(t)
    if k % 200 == 0: print("read", k, len(ix), "wcs med resid px %.3f" % wc[-1][4], flush=True)
d = pd.concat(parts, ignore_index=True); del parts
np.savez(os.path.join(OUT, field + "_wcsfit.npz"), fname=ix.file.values.astype(str), filt=ix.filt.values.astype(str), mjd=ix.mjd.values,
         rc=np.array([w[0] for w in wc]), dc=np.array([w[1] for w in wc]), cx=np.array([w[2] for w in wc]), cy=np.array([w[3] for w in wc]),
         resid=np.array([w[4] for w in wc]), nfit=np.array([w[5] for w in wc]))
print("detections", len(d), "wcs fit resid px median/max", np.median([w[4] for w in wc]), np.max([w[4] for w in wc]), flush=True)

# ------------------------------------------------------------ clustering in declination strips
dec0 = d.dec.mean(); cosd = np.cos(np.radians(dec0))
X = ((d.ra.values - d.ra.mean()) * cosd * 3600.0); Y = (d.dec.values - dec0) * 3600.0
cid = np.full(len(d), -1, np.int64); nextid = 0
SW = 300.0
edges = np.arange(Y.min(), Y.max() + SW, SW)
order = np.argsort(Y); Ys = Y[order]
for a in edges[:-1]:
    i0, i1 = np.searchsorted(Ys, [a - 2.0, a + SW + 2.0]); sel = order[i0:i1]
    if len(sel) == 0: continue
    pts = np.c_[X[sel], Y[sel]]
    tr = cKDTree(pts); pr = tr.query_pairs(LINK, output_type="ndarray")
    n = len(sel)
    nc, lab = connected_components(coo_matrix((np.ones(len(pr), bool), (pr[:, 0], pr[:, 1])), shape=(n, n)), directed=False)
    ym = np.bincount(lab, weights=pts[:, 1], minlength=nc) / np.bincount(lab, minlength=nc)
    core = (ym >= a) & (ym < a + SW)                 # a cluster belongs to the strip that holds its mean declination
    m = core[lab]
    newid = np.full(nc, -1, np.int64); newid[core] = nextid + np.arange(core.sum()); nextid += int(core.sum())
    cid[sel[m]] = newid[lab[m]]
assert (cid >= 0).all(), "unassigned detections: %d" % (cid < 0).sum()
d["cid"] = cid
del X, Y, order, Ys, cid
print("clusters", nextid, flush=True)
rmean = d.ra.mean()

# ------------------------------------------------------------ per-cluster, per-filter statistics
# Computed in blocks of cluster ids (session 2, 2026-12-12: the one-pass version needed more than 19 GB for Carina;
# the statistics are the same, cluster by cluster).
filts = sorted(ix.filt.unique()); fcode_of_fi = np.array([filts.index(f) for f in ix.filt.values], np.int8)
NB = max(1, int(np.ceil(len(d) / 4_000_000)))
bounds = np.linspace(0, nextid, NB + 1).astype(np.int64)
Ms = []
for b0, b1 in zip(bounds[:-1], bounds[1:]):
    db = d[(d.cid.values >= b0) & (d.cid.values < b1)]
    fc = fcode_of_fi[db.fi.values]; sat = (db.image_flags.values & 2) > 0
    g = db.groupby("cid")
    Mb = pd.DataFrame(dict(ra=g.ra.median(), dec=g.dec.median(), ndet=g.size()))
    for k, f in enumerate(filts):
        s_ = db[fc == k].assign(sat=sat[fc == k]); gg = s_.groupby("cid")
        q = pd.DataFrame({"f_" + f: gg.psf_flux.median(), "e_" + f: gg.psf_flux_err.median(), "n_" + f: gg.size(),
                          "fmin_" + f: gg.psf_flux.min(), "fmax_" + f: gg.psf_flux.max(), "a4_" + f: gg.aper04_flux.median(),
                          "a8_" + f: gg.aper08_flux.median(), "bkg_" + f: gg.aper_bkg_flux.median(), "sharp_" + f: gg.sharpness.median(),
                          "fwhm_" + f: gg.fwhm.median(), "ext_" + f: gg.is_extended.mean(), "sat_" + f: gg.sat.mean(),
                          "pflag_" + f: gg.psf_flags.max(), "gof_" + f: gg.psf_gof.median(), "nexp_" + f: gg.fi.nunique()})
        so = np.argsort(s_.cid.values, kind="stable"); cs = s_.cid.values[so]                # OR of the image flags without a Python loop
        st = np.flatnonzero(np.r_[True, cs[1:] != cs[:-1]])
        if len(cs): q["iflag_" + f] = pd.Series(np.bitwise_or.reduceat(s_.image_flags.values[so].astype(np.int64), st), index=cs[st])
        else: q["iflag_" + f] = pd.Series(dtype=np.int64)
        Mb = Mb.join(q); del s_, gg, q
    Ms.append(Mb); del db, g
    print("stats block", b0, b1, flush=True)
M = pd.concat(Ms); del Ms
M = M.reset_index()

# ------------------------------------------------------------ coverage counts from the polynomial WCS
tr = cKDTree(np.c_[(M.ra.values - rmean) * cosd * 3600.0, (M.dec.values - dec0) * 3600.0])
cov = {f: np.zeros(len(M), np.int16) for f in ix.filt.unique()}
for k, r in ix.iterrows():
    rc, dc, cx, cy = wc[k][:4]
    near = np.array(tr.query_ball_point([(rc - rmean) * cosd * 3600.0, (dc - dec0) * 3600.0], 380.0))
    if len(near) == 0: continue
    u = (M.ra.values[near] - rc) * np.cos(np.radians(dc)) * 20.0; v = (M.dec.values[near] - dc) * 20.0
    A = powers(u, v); x = A @ cx; y = A @ cy
    ok = (x > MARGIN) & (x < NX - 1 - MARGIN) & (y > MARGIN) & (y < NX - 1 - MARGIN)
    cov[r.filt][near[ok]] += 1
for f in cov: M["cov_" + f] = cov[f]
M.to_parquet(os.path.join(OUT, field + "_master.parquet"))
DCOLS = ["cid", "fi", "ra", "dec", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper04_flux", "aper08_flux", "aper_bkg_flux", "sharpness", "image_flags", "psf_flags", "psf_gof"]
import pyarrow as pa
wr = None
for a0 in range(0, len(d), 4_000_000):
    tb = pa.Table.from_pandas(d.iloc[a0:a0 + 4_000_000][DCOLS], preserve_index=False)
    if wr is None: wr = pq.ParquetWriter(os.path.join(OUT, field + "_det.parquet"), tb.schema)
    wr.write_table(tb); del tb
wr.close()
print("master rows", len(M), {f: int((M["n_" + f] > 0).sum()) for f in cov}, flush=True)
