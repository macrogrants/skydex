"""Data for the publication figure of the Orion Trapezium (theta1 Ori A-E) in Roman WFI images.
Fetches one calibrated exposure per filter (program 1083, the exposures already used for the plates), resamples each onto
a common north-up, east-left tangent grid centred on the mean position of A-D, registers the filters to F158 by
cross-correlation, and stores the result with the Gaia DR3 star table.
Inputs : work/trapezium/orion_products.json, work/trapezium/other_fields/gaia_05353-0523.parquet, WDS query response,
         L2 images of program 1083 (HTTP range requests on the public bucket), their WCS files in work/trapezium/images/l2wcs
Outputs: figures/orion_trapezium/orion_trapezium_data.npz, figures/orion_trapezium/stars.csv
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/24_orion_figure_data.py
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wdslib import *
import qlog, vz, l2cut
from astropy.time import Time
from scipy import ndimage

WID = "05353-0523"; OUT = "figures/orion_trapezium"
N = 1400; S = 0.04                       # output grid: pixels and arcsec per pixel (56 arcsec field)
FILTS = ["f062", "f106", "f158", "f213"]
meta = json.load(open(os.path.join(W, "orion_products.json")))
gd = pd.read_parquet(os.path.join(W, "other_fields", "gaia_%s.parquet" % WID))
ws = prep_wds(vz.parse_tsv(open(os.path.join(qlog.QDIR, "other_fields/wds_system_%s.tsv" % WID), errors="replace").read())[0]["B/wds/wds"])
cat = Cat(gd, tangent=(float(ws._RAJ2000.iloc[0]), float(ws._DEJ2000.iloc[0]))); cat.trees()
sd = build_system(cat, WID, ws)
lab = ["A", "B", "C", "D", "E"]
idx = np.array([sd["gm"][l][0] for l in lab])
df = cat.df.iloc[idx]
ep = Time(meta["plates"]["f158"]["start"]).jyear
rae, dece = propagate(df.ra.values.astype(float), df.dec.values.astype(float), np.nan_to_num(cat.pmra[idx]), np.nan_to_num(cat.pmdec[idx]), ep - EPOCH_GAIA)
ra0, dec0 = float(rae[:4].mean()), float(dece[:4].mean())
cosd = np.cos(np.radians(dec0))
st = pd.DataFrame(dict(label=lab, source_id=df.source_id.astype(str).values, ra_2016=df.ra.values, dec_2016=df.dec.values, ra_epoch=rae, dec_epoch=dece,
                       xi_arcsec=(rae - ra0) * cosd * 3600, eta_arcsec=(dece - dec0) * 3600, parallax=df.parallax.values, parallax_error=df.parallax_error.values,
                       pmra=df.pmra.values, pmra_error=df.pmra_error.values, pmdec=df.pmdec.values, pmdec_error=df.pmdec_error.values,
                       G=df.phot_g_mean_mag.values, ruwe=df.ruwe.values))
st.to_csv(os.path.join(OUT, "stars.csv"), index=False)
print(st.to_string())

jj, ii = np.meshgrid(np.arange(N), np.arange(N))
xi = (N / 2 - 0.5 - jj) * S; eta = (N / 2 - 0.5 - ii) * S          # east to the left, north up
g = np.linspace(-N * S / 2 * 1.05, N * S / 2 * 1.05, 25); gx, gy = np.meshgrid(g, g)


def design(a, b): return np.stack([np.ones_like(a), a, b, a * a, a * b, b * b], -1)


out = {}; info = {}
for f in FILTS:
    p = meta["plates"][f]; w = l2cut.detector_wcs(p["file"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        X, Y = w.invert(ra0 + gx.ravel() / 3600 / cosd, dec0 + gy.ravel() / 3600)
        xc, yc = w.invert(ra0, dec0)
    A = design(gx.ravel(), gy.ravel()); cxp = np.linalg.lstsq(A, X, rcond=None)[0]; cyp = np.linalg.lstsq(A, Y, rcond=None)[0]
    res = np.hypot(A @ cxp - X, A @ cyp - Y).max()
    half = int(np.ceil(N * S / 0.11 / 2 * 1.45)) + 6
    c = l2cut.fetch_cutout(p["key_cal"], float(xc), float(yc), half, want_dq=True)
    D = design(xi, eta); px = D @ cxp - c["x0"]; py = D @ cyp - c["y0"]
    d = c["data"].astype("f8") * c["mjy_sr_per_dn_s"]; bad = ~np.isfinite(d)
    img = ndimage.map_coordinates(np.where(bad, 0.0, d), [py, px], order=1, mode="constant", cval=0.0)
    wgt = ndimage.map_coordinates((~bad).astype("f8"), [py, px], order=1, mode="constant", cval=0.0)
    sat = ndimage.map_coordinates(((c["dq"] & 2) > 0).astype("f8"), [py, px], order=1, mode="constant", cval=0.0)
    img = np.where(wgt > 0.5, img / np.maximum(wgt, 1e-3), np.nan)
    out[f] = img.astype("f4"); out[f + "_sat"] = (sat > 0.5)
    info[f] = dict(file=p["file"], start=p["start"], exptime=p["exptime"], poly_max_residual_px=float(res), frac_invalid=float(np.isnan(img).mean()), frac_saturated_flag=float((sat > 0.5).mean()),
                   mjy_sr_per_dn_s=float(c["mjy_sr_per_dn_s"]))
    print(f, info[f])


def hp(a):
    a = np.nan_to_num(a, nan=np.nanpercentile(a, 99.5)); a = np.clip(a, None, np.percentile(a, 99.5))
    return a - ndimage.gaussian_filter(a, 12)


ref = hp(out["f158"]); F0 = np.fft.rfft2(ref)
for f in FILTS:
    if f == "f158": info[f]["shift_px"] = [0.0, 0.0]; continue
    cc = np.fft.irfft2(F0 * np.conj(np.fft.rfft2(hp(out[f]))), s=ref.shape)
    k = 15; sub = np.roll(np.roll(cc, k, 0), k, 1)[:2 * k + 1, :2 * k + 1]
    iy, ix = np.unravel_index(np.argmax(sub), sub.shape)
    def par(v): return 0.5 * (v[0] - v[2]) / (v[0] - 2 * v[1] + v[2])
    dy = iy - k + (par(sub[iy - 1:iy + 2, ix]) if 0 < iy < 2 * k else 0); dx = ix - k + (par(sub[iy, ix - 1:ix + 2]) if 0 < ix < 2 * k else 0)
    info[f]["shift_px"] = [float(dy), float(dx)]
    nanm = np.isnan(out[f])
    sh = ndimage.shift(np.nan_to_num(out[f], nan=0.0), (dy, dx), order=1, mode="constant", cval=0.0)
    m = ndimage.shift(nanm.astype("f4"), (dy, dx), order=1, mode="constant", cval=1.0) > 0.5
    out[f] = np.where(m, np.nan, sh).astype("f4"); out[f + "_sat"] = ndimage.shift(out[f + "_sat"].astype("f4"), (dy, dx), order=0) > 0.5
    print(f, "shift to f158 (output px of %.2f arcsec): dy %.2f dx %.2f" % (S, dy, dx))
np.savez_compressed(os.path.join(OUT, "orion_trapezium_data.npz"), **out, N=N, S=S, ra0=ra0, dec0=dec0, epoch=ep, info=json.dumps(info))
print("saved", os.path.getsize(os.path.join(OUT, "orion_trapezium_data.npz")) // 1024, "KB")
