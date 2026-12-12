"""Multi-filter master catalogue of a Roman field from the L4 per-exposure source catalogues (romancal source_catalog, detection
significance >= 5 per exposure). One row per sky object (friends-of-friends, 0.15 arcsec, all filters and exposures together).
usage: 10_master.py <field> <catdir> [<catdir> ...] [--max-per-filter N]
catdir holds <exposure>_<filter>.parquet (18 detectors merged, 'det' column) as cached by the transient/mover searches of this
project from https://stpubdata.s3.amazonaws.com/roman/public/<program>/L4/, and footprints.csv.
Output in work/ucd/<field>/: master.parquet, det.parquet (per detection), exposures.csv, noise.csv (per exposure and detector),
footprints.csv (copy with exposure index)."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import glob, pyarrow.parquet as pq
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from astropy.time import Time

args = sys.argv[1:]; maxpf = None
if "--max-per-filter" in args:
    i = args.index("--max-per-filter"); maxpf = int(args[i + 1]); del args[i:i + 2]
flist = None
if "--list" in args:                         # explicit list of catalogue files (one pointing of a multi-pointing program)
    i = args.index("--list"); flist = [l.strip() for l in open(args[i + 1]) if l.strip()]; del args[i:i + 2]
field = args[0]; dirs = args[1:]
OUT = W + "/" + field; os.makedirs(OUT, exist_ok=True)
COLS = ["ra_psf", "dec_psf", "ra", "dec", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper01_flux", "aper02_flux", "aper02_flux_err", "aper04_flux",
        "aper04_flux_err", "aper08_flux", "aper08_flux_err", "kron_flux", "sharpness", "is_extended", "fwhm", "ellipticity", "fluxfrac_radius_50", "nn_distance",
        "image_flags", "warning_flags", "psf_flags", "psf_gof", "det", "det_significance"]
R_LINK = 0.15

files = sorted(sum([glob.glob(d + "/*.parquet") for d in dirs], []))
if flist is not None:
    files = sorted(flist); dirs = sorted(set(os.path.dirname(f) for f in files))
if maxpf:                                    # thin a very deep filter (time-ordered, evenly spaced) to bound memory
    byf = {}
    for f in files: byf.setdefault(f.rsplit("_", 1)[1], []).append(f)
    files = sorted(sum([v if len(v) <= maxpf else [v[int(round(k))] for k in np.linspace(0, len(v) - 1, maxpf)] for v in byf.values()], []))
rows = []; expinfo = []; noise = []; _FPX = {}
for i, f in enumerate(files):
    pf = pq.ParquetFile(f); md = pf.schema_arrow.metadata
    if md is None or b"roman.meta.exposure.start_time" not in md:
        # merged catalogue written without the Roman schema metadata: times and filter from the footprints table beside it
        fpx = _FPX.setdefault(os.path.dirname(f), pd.read_csv(os.path.dirname(f) + "/footprints.csv").drop_duplicates("exp").set_index("exp"))
        r_ = fpx.loc[os.path.basename(f).replace(".parquet", "").rsplit("_", 1)[0]]
        md = {b"roman.meta.exposure.start_time": str(r_.t0).encode(), b"roman.meta.exposure.end_time": str(r_.t1).encode(), b"roman.meta.instrument.optical_element": str(r_.filt).upper().encode(),
              b"roman.meta.exposure.exposure_time": str(float(r_.get("exptime", np.nan))).encode(), b"roman.meta.observation.program": os.path.basename(os.path.dirname(f)).encode()}
    t0 = md[b"roman.meta.exposure.start_time"].decode(); t1 = md[b"roman.meta.exposure.end_time"].decode()
    filt = md[b"roman.meta.instrument.optical_element"].decode().lower()
    have_ = set(pf.schema_arrow.names); d = pf.read(columns=[c for c in COLS if c in have_]).to_pandas()
    for c in COLS:                               # some cached catalogues keep a subset of columns; the missing ones are descriptive only
        if c not in d: d[c] = np.float32(np.nan)
    nraw = len(d)
    # position: PSF-fit position, falling back to the centroid when the fit position is missing
    bad = ~(np.isfinite(d.ra_psf) & np.isfinite(d.dec_psf))
    d.loc[bad, "ra_psf"] = d.loc[bad, "ra"]; d.loc[bad, "dec_psf"] = d.loc[bad, "dec"]
    d = d[np.isfinite(d.ra_psf) & np.isfinite(d.dec_psf) & np.isfinite(d.psf_flux) & np.isfinite(d.psf_flux_err) & (d.psf_flux_err > 0)].copy()
    d["ie"] = np.int32(i); d["sn"] = (d.psf_flux / d.psf_flux_err).astype("float32")
    for c in COLS:
        if d[c].dtype == np.float64 and c not in ("ra_psf", "dec_psf"): d[c] = d[c].astype("float32")
    d = d.drop(columns=["ra", "dec"])
    for det, g in d.groupby("det"):
        m = (g.sn > 4) & (g.sn < 8)
        noise.append(dict(ie=i, det=int(det), n=len(g), nfaint=int(m.sum()), sig_psf=float(np.median(g.psf_flux_err[m])) if m.sum() >= 20 else np.nan,
                          m5_faint=float(np.median(abmag(g.psf_flux[(g.sn > 4.5) & (g.sn < 5.5)]))) if ((g.sn > 4.5) & (g.sn < 5.5)).sum() >= 5 else np.nan))
    rows.append(d)
    expinfo.append(dict(ie=i, exp=os.path.basename(f).replace(".parquet", "").rsplit("_", 1)[0], filt=filt, mjd=0.5 * (Time(t0).mjd + Time(t1).mjd), t0=t0,
                        exptime=float(md[b"roman.meta.exposure.exposure_time"]), prog=md[b"roman.meta.observation.program"].decode(), nraw=nraw, nkept=len(d)))
    if i % 20 == 0: print(i, len(files), os.path.basename(f), nraw, len(d), flush=True)
E = pd.DataFrame(expinfo)
o = np.argsort(E.mjd.values); ep = np.zeros(len(E), int); k = 0
for a, b in zip(o[:-1], o[1:]):
    if E.mjd.values[b] - E.mjd.values[a] > 0.5: k += 1          # a new "date" after a gap of half a day
    ep[b] = k
E["epoch"] = ep; E.to_csv(OUT + "/exposures.csv", index=False)
pd.DataFrame(noise).to_csv(OUT + "/noise.csv", index=False)
print(E.groupby(["epoch", "filt"]).agg(n=("ie", "size"), mjd=("mjd", "mean"), t=("exptime", "median")).to_string(), flush=True)
fps = []
for dd in dirs:
    fp = pd.read_csv(dd + "/footprints.csv"); fps.append(fp)
fp = pd.concat(fps, ignore_index=True).merge(E[["exp", "filt", "ie"]], on=["exp", "filt"], how="inner")
fp.to_csv(OUT + "/footprints.csv", index=False)

D = pd.concat(rows, ignore_index=True); del rows
ra0 = float(np.median(D.ra_psf)); dec0 = float(np.median(D.dec_psf))
xi, eta = tan_project(D.ra_psf.values, D.dec_psf.values, ra0, dec0)
D["xi"] = xi; D["eta"] = eta
print("detections", len(D), "centre", ra0, dec0, flush=True)


def fof_chunked(xi, eta, r, width=400.0):
    n = len(xi); order = np.argsort(xi); xs = xi[order]; I = []; J = []; lo = xs[0]
    while lo < xs[-1]:
        a = np.searchsorted(xs, lo - r); b = np.searchsorted(xs, lo + width)
        idx = order[a:b]
        if len(idx) > 1:
            pr = cKDTree(np.c_[xi[idx], eta[idx]]).query_pairs(r, output_type="ndarray")
            I.append(idx[pr[:, 0]]); J.append(idx[pr[:, 1]])
        lo += width
    I = np.concatenate(I); J = np.concatenate(J)
    return connected_components(coo_matrix((np.ones(len(I), np.int8), (I, J)), shape=(n, n)), directed=False)


nobj, lab = fof_chunked(D.xi.values, D.eta.values, R_LINK)
D["lab"] = lab.astype(np.int64); print("objects", nobj, flush=True)
filt_of = E.filt.values[D.ie.values]; D["filt"] = pd.Categorical(filt_of); D["epoch"] = E.epoch.values[D.ie.values].astype(np.int16)


def bsum(w, m=None):
    if m is None: return np.bincount(lab, weights=w, minlength=nobj)
    return np.bincount(lab[m], weights=w[m], minlength=nobj)


sn = D.sn.values.astype(float); w = np.clip(sn, 0.5, 50) ** 2
sw = bsum(w); M = pd.DataFrame({"rid": np.arange(nobj)})
M["n"] = np.bincount(lab, minlength=nobj)
M["xi"] = bsum(w * D.xi.values) / sw; M["eta"] = bsum(w * D.eta.values) / sw
M["ra"], M["dec"] = tan_deproject(M.xi.values, M.eta.values, ra0, dec0)
M["mjd"] = bsum(w * E.mjd.values[D.ie.values]) / sw
M["nn"] = pd.Series(D.nn_distance.values).groupby(lab).min().reindex(np.arange(nobj)).values
# distinct exposures and distinct detector positions (detector, 16-pixel cell)
key = D.ie.values.astype(np.int64)
M["nexp"] = pd.Series(key).groupby(lab).nunique().reindex(np.arange(nobj)).values
cell = D.det.values.astype(np.int64) * 10 ** 6 + (np.clip(D.x_psf.values, 0, 4095) // 16).astype(np.int64) * 1000 + (np.clip(D.y_psf.values, 0, 4095) // 16).astype(np.int64)
M["ndpos"] = pd.Series(cell).groupby(lab).nunique().reindex(np.arange(nobj)).values
M["nep"] = pd.Series(D.epoch.values).groupby(lab).nunique().reindex(np.arange(nobj)).values
edge = np.minimum.reduce([D.x_psf.values, D.y_psf.values, 4087 - D.x_psf.values, 4087 - D.y_psf.values])
D["edge"] = edge.astype("float32")
M["edge_min"] = pd.Series(edge).groupby(lab).min().reindex(np.arange(nobj)).values
M["imflag_or"] = pd.Series(D.image_flags.values.astype(np.int64)).groupby(lab).agg(lambda v: np.bitwise_or.reduce(v.values)).reindex(np.arange(nobj)).values if nobj < 3e5 else 0
M["frac_imflag0"] = bsum((D.image_flags.values == 0).astype(float)) / M.n.values
M["frac_psfflag_le1"] = bsum((D.psf_flags.values <= 1).astype(float)) / M.n.values

iv = 1.0 / D.psf_flux_err.values.astype(float) ** 2
for f in sorted(E.filt.unique()):
    m = filt_of == f
    n_f = np.bincount(lab[m], minlength=nobj)
    nexp_f = pd.Series(key[m]).groupby(lab[m]).nunique().reindex(np.arange(nobj)).fillna(0).values.astype(int)
    s = bsum(iv, m)
    with np.errstate(invalid="ignore", divide="ignore"):
        fl = bsum(iv * D.psf_flux.values, m) / s
        M["n_" + f] = nexp_f; M["nrow_" + f] = n_f
        M["f_" + f] = fl; M["e_" + f] = 1 / np.sqrt(s)
        M["chi2_" + f] = bsum(iv * (D.psf_flux.values - fl[lab]) ** 2, m)
        M["snmax_" + f] = pd.Series(sn[m]).groupby(lab[m]).max().reindex(np.arange(nobj)).values
        for ap in ("aper01", "aper02", "aper04", "aper08"):
            M[ap[:2] + ap[-1] + "_" + f] = bsum(iv * D[ap + "_flux"].values, m) / s
        for ap in ("aper02", "aper04", "aper08"):
            M["e" + ap[:2] + ap[-1] + "_" + f] = np.sqrt(bsum(iv ** 2 * D[ap + "_flux_err"].values.astype(float) ** 2, m)) / s
        M["kron_" + f] = bsum(iv * D.kron_flux.values, m) / s
        for c, nm in (("sharpness", "sharp"), ("fwhm", "fwhm"), ("fluxfrac_radius_50", "r50"), ("ellipticity", "ell"), ("psf_gof", "gof")):
            v = D[c].values.astype(float); okv = m & np.isfinite(v) & (np.abs(v) < 1e3)
            M[nm + "_" + f] = bsum(iv * v, okv) / bsum(iv, okv)
        M["ext_" + f] = bsum(D.is_extended.values.astype(float), m) / n_f
        M["xi_" + f] = bsum(w * D.xi.values, m) / bsum(w, m); M["eta_" + f] = bsum(w * D.eta.values, m) / bsum(w, m)
for e in sorted(E.epoch.unique()):
    m = D.epoch.values == e
    with np.errstate(invalid="ignore", divide="ignore"):
        M["n_ep%d" % e] = np.bincount(lab[m], minlength=nobj)
        M["xi_ep%d" % e] = bsum(w * D.xi.values, m) / bsum(w, m); M["eta_ep%d" % e] = bsum(w * D.eta.values, m) / bsum(w, m)
M["ra0"] = ra0; M["dec0"] = dec0
M.to_parquet(OUT + "/master.parquet")
D[["lab", "ie", "det", "filt", "epoch", "xi", "eta", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "sn", "aper02_flux", "aper04_flux", "aper02_flux_err", "aper04_flux_err",
   "sharpness", "is_extended", "fwhm", "image_flags", "psf_flags", "warning_flags", "nn_distance", "edge", "det_significance"]].to_parquet(OUT + "/det.parquet")
print("objects", len(M), "n>nexp", int((M.n > M.nexp).sum()), "nexp>=2", int((M.nexp >= 2).sum()))
