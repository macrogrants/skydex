"""Build a Roman master catalogue (one row per sky object) from L4 per-exposure catalogues.
usage: 03_roman_master.py <name> <catdir> [<catdir> ...]   (catdir holds <exp>_<filt>.parquet merged over detectors, with a 'det' column)
Steps: load -> friends-of-friends clustering (0.15") -> per (exposure, detector) linear self-calibration of positions on the
cluster means (2 iterations, bright point-like sources) -> re-cluster -> per-object statistics.
Output: work/pm/<name>/roman_master.parquet, roman_det.parquet (per-detection, corrected), align_stats.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import glob, pyarrow.parquet as pq
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

name = sys.argv[1]; dirs = sys.argv[2:]
OUT = W + "/" + name; os.makedirs(OUT, exist_ok=True)
COLS = ["ra", "dec", "ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper02_flux", "aper02_flux_err", "aper04_flux",
        "kron_flux", "sharpness", "is_extended", "fwhm", "ellipticity", "fluxfrac_radius_50", "nn_distance", "image_flags", "warning_flags", "psf_flags", "det"]
R_LINK = 0.15     # arcsec
SN_MIN = 5.0

rows = []; expinfo = []
files = sorted(sum([glob.glob(d + "/*.parquet") for d in dirs], []))
for i, f in enumerate(files):
    pf = pq.ParquetFile(f); md = pf.schema_arrow.metadata
    t0 = md[b"roman.meta.exposure.start_time"].decode(); t1 = md[b"roman.meta.exposure.end_time"].decode()
    filt = md[b"roman.meta.instrument.optical_element"].decode().lower()
    from astropy.time import Time
    mjd = 0.5 * (Time(t0).mjd + Time(t1).mjd)
    d = pf.read(columns=COLS).to_pandas()
    d = d[np.isfinite(d.ra_psf) & np.isfinite(d.dec_psf) & (d.psf_flux > 0) & (d.psf_flux / d.psf_flux_err >= SN_MIN)].copy()
    d["ie"] = i
    rows.append(d)
    expinfo.append(dict(ie=i, exp=os.path.basename(f).replace(".parquet", ""), filt=filt, mjd=mjd,
                        exptime=float(md[b"roman.meta.exposure.exposure_time"]), prog=md[b"roman.meta.observation.program"].decode()))
E = pd.DataFrame(expinfo)
# epochs = groups of exposures separated by > 2 days
o = np.argsort(E.mjd.values); ep = np.zeros(len(E), int); k = 0
for a, b in zip(o[:-1], o[1:]):
    if E.mjd.values[b] - E.mjd.values[a] > 2.0: k += 1
    ep[b] = k
E["epoch"] = ep
E.to_csv(OUT + "/exposures.csv", index=False)
print(E.groupby(["epoch", "filt"]).agg(n=("ie", "size"), mjd=("mjd", "mean")).to_string(), flush=True)
D = pd.concat(rows, ignore_index=True); del rows
ra0 = float(np.median(D.ra_psf)); dec0 = float(np.median(D.dec_psf))
D["xi"], D["eta"] = tan_project(D.ra_psf, D.dec_psf, ra0, dec0)
D["sn"] = D.psf_flux / D.psf_flux_err
D["filt"] = E.filt.values[D.ie.values]; D["epoch"] = E.epoch.values[D.ie.values]
print("detections", len(D), "centre", ra0, dec0, flush=True)


def fof(xi, eta, r):
    """friends-of-friends labels, processed in strips to bound memory"""
    n = len(xi); lab = np.arange(n)
    tree = cKDTree(np.c_[xi, eta])
    pr = tree.query_pairs(r, output_type="ndarray")
    g = coo_matrix((np.ones(len(pr), np.int8), (pr[:, 0], pr[:, 1])), shape=(n, n))
    return connected_components(g, directed=False)[1]


def fof_chunked(xi, eta, r, width=600.0):
    """strips in xi with overlap handled by a global pair list built strip by strip"""
    n = len(xi); order = np.argsort(xi); xs = xi[order]
    I = []; J = []
    lo = xs[0]
    while lo < xs[-1]:
        a = np.searchsorted(xs, lo - r); b = np.searchsorted(xs, lo + width)
        idx = order[a:b]
        if len(idx) > 1:
            pr = cKDTree(np.c_[xi[idx], eta[idx]]).query_pairs(r, output_type="ndarray")
            I.append(idx[pr[:, 0]]); J.append(idx[pr[:, 1]])
        lo += width
    I = np.concatenate(I); J = np.concatenate(J)
    g = coo_matrix((np.ones(len(I), np.int8), (I, J)), shape=(n, n))
    return connected_components(g, directed=False)[1]


def self_cal(D, lab, it):
    """per (exposure, detector) linear correction onto the cluster means"""
    D["lab"] = lab
    ok = ((D.sn >= 30) & (~D.is_extended) & (D.psf_flags.isin([0, 1])) & (D.sharpness > 0.3) & (D.sharpness < 1.3)).values
    g = D[ok].groupby("lab")
    mx = g.xi.transform("mean"); my = g.eta.transform("mean"); cnt = g.xi.transform("size")
    nexp = g.ie.transform("nunique")
    S = D[ok].assign(dx=D.xi[ok] - mx, dy=D.eta[ok] - my, cnt=cnt, nexp=nexp)
    S = S[(S.cnt >= 3) & (S.cnt == S.nexp)]
    # remove the self-term bias: residual relative to mean of the others = r * n/(n-1)
    S["dx"] *= S.cnt / (S.cnt - 1); S["dy"] *= S.cnt / (S.cnt - 1)
    stats = []
    cx = np.zeros(len(D)); cy = np.zeros(len(D))
    key = D.ie.values.astype(np.int64) * 100 + D.det.values
    skey = S.ie.values.astype(np.int64) * 100 + S.det.values
    for kk in np.unique(key):
        m = skey == kk
        if m.sum() < 15:
            stats.append(dict(it=it, ie=kk // 100, det=kk % 100, n=int(m.sum()))); continue
        x = (S.x_psf.values[m] - 2044) / 2044; y = (S.y_psf.values[m] - 2044) / 2044
        A = np.c_[np.ones(m.sum()), x, y]
        sel = np.ones(m.sum(), bool)
        for _ in range(3):
            px = np.linalg.lstsq(A[sel], S.dx.values[m][sel], rcond=None)[0]; py = np.linalg.lstsq(A[sel], S.dy.values[m][sel], rcond=None)[0]
            rx = S.dx.values[m] - A @ px; ry = S.dy.values[m] - A @ py
            s = max(mad_sigma(np.r_[rx[sel], ry[sel]]), 1e-4)
            sel = (np.abs(rx) < 3 * s) & (np.abs(ry) < 3 * s)
            if sel.sum() < 10: break
        dm = key == kk
        xa = (D.x_psf.values[dm] - 2044) / 2044; ya = (D.y_psf.values[dm] - 2044) / 2044
        Aa = np.c_[np.ones(dm.sum()), xa, ya]
        cx[dm] = Aa @ px; cy[dm] = Aa @ py
        stats.append(dict(it=it, ie=kk // 100, det=kk % 100, n=int(m.sum()), ax=px[0], ay=py[0], bx=px[1], cx=px[2], by=py[1], cy=py[2], rms=s))
    D["xi"] -= cx; D["eta"] -= cy
    return pd.DataFrame(stats)


allstats = []
for it in range(3):
    lab = fof_chunked(D.xi.values, D.eta.values, R_LINK)
    if it < 2:
        st = self_cal(D, lab, it); allstats.append(st)
        print("iter", it, "median |shift| mas", 1e3 * np.nanmedian(np.hypot(st.ax, st.ay)), "median resid rms mas", 1e3 * np.nanmedian(st.rms), flush=True)
D["lab"] = lab
pd.concat(allstats).merge(E[["ie", "exp", "filt", "epoch"]], on="ie").to_csv(OUT + "/align_stats.csv", index=False)

# ---------- per-object statistics ----------
D["mag"] = abmag(D.psf_flux)
D["w"] = np.clip(D.sn, 0, 100) ** 2          # weights saturate at S/N 100 (systematics floor)
D["edge"] = np.minimum.reduce([D.x_psf.values, D.y_psf.values, 4087 - D.x_psf.values, 4087 - D.y_psf.values])
D["wx"] = D.w * D.xi; D["wy"] = D.w * D.eta
g = D.groupby("lab")
M = g.agg(n=("ie", "size"), nexp=("ie", "nunique"), nep=("epoch", "nunique"), sw=("w", "sum"), swx=("wx", "sum"), swy=("wy", "sum"),
          xmed=("xi", "median"), ymed=("eta", "median"), xstd=("xi", "std"), ystd=("eta", "std"),
          sharp=("sharpness", "median"), ext=("is_extended", "mean"), fwhm=("fwhm", "median"), ell=("ellipticity", "median"),
          r50=("fluxfrac_radius_50", "median"), nn=("nn_distance", "min"), edge_min=("edge", "min"), edge_med=("edge", "median"),
          snmax=("sn", "max"), ndet=("det", "nunique"), psfflag_max=("psf_flags", "max"), wflag_max=("warning_flags", "max"))
M["xi"] = M.swx / M.sw; M["eta"] = M.swy / M.sw
M["ra"], M["dec"] = tan_deproject(M.xi, M.eta, ra0, dec0)
filts = sorted(E.filt.unique())
for f in filts:
    m = D.filt == f; gf = D[m].groupby("lab")
    A = gf.agg(**{"n_" + f: ("ie", "nunique"), "mag_" + f: ("mag", "median"), "sn_" + f: ("sn", "median"), "sw": ("w", "sum"), "swx": ("wx", "sum"), "swy": ("wy", "sum"),
                  "xstd_" + f: ("xi", "std"), "ystd_" + f: ("eta", "std"), "magstd_" + f: ("mag", "std"),
                  "ap2_" + f: ("aper02_flux", "median"), "ap4_" + f: ("aper04_flux", "median"), "kron_" + f: ("kron_flux", "median"),
                  "sharp_" + f: ("sharpness", "median"), "ext_" + f: ("is_extended", "mean"), "fwhm_" + f: ("fwhm", "median")})
    A["xi_" + f] = A.swx / A.sw; A["eta_" + f] = A.swy / A.sw
    M = M.join(A.drop(columns=["sw", "swx", "swy"]))
for e in sorted(E.epoch.unique()):
    m = D.epoch == e; ge = D[m].groupby("lab")
    A = ge.agg(**{"n_ep%d" % e: ("ie", "nunique"), "sw": ("w", "sum"), "swx": ("wx", "sum"), "swy": ("wy", "sum"), "mjd_ep%d" % e: ("ie", "first")})
    A["xi_ep%d" % e] = A.swx / A.sw; A["eta_ep%d" % e] = A.swy / A.sw
    M = M.join(A.drop(columns=["sw", "swx", "swy", "mjd_ep%d" % e]))
# mean epoch of each object's detections (weighted like the positions)
D["wm"] = D.w * E.mjd.values[D.ie.values]
M["mjd"] = D.groupby("lab").wm.sum() / M.sw
M = M.drop(columns=["sw", "swx", "swy"]).reset_index().rename(columns={"lab": "rid"})
M.attrs = {}
M["ra0"] = ra0; M["dec0"] = dec0
M.to_parquet(OUT + "/roman_master.parquet")
D[["lab", "ie", "det", "filt", "epoch", "xi", "eta", "x_psf", "y_psf", "mag", "sn", "sharpness", "is_extended", "fwhm", "image_flags", "psf_flags", "warning_flags", "nn_distance", "edge"]].to_parquet(OUT + "/roman_det.parquet")
print("objects", len(M), "with nexp>=2:", (M.nexp >= 2).sum(), "nep>=2:", (M.nep >= 2).sum())
print("multiple detections in one exposure (n>nexp):", (M.n > M.nexp).sum())
