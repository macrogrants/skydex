"""Largest-baseline pixel check for a field-B candidate: DECam (Legacy Surveys DR10 coadd, about 2016), Euclid VIS (2024.68)
and Roman (2026.76) on the same grid, north up, east left, centred on the Roman position, 512x512 WebP. A cyan cross-hair
gap marks the Roman position in all three; an orange tick pair marks the DR10 catalogue position. Also measures a
Gaussian-windowed centroid of the target and of the other DR10 point sources in the DECam cutout, to give the
DECam-to-Roman displacement from pixels rather than from the Tractor catalogue.
usage: 30_decam_cutouts.py <name> <ra_roman> <dec_roman> <ra_dr10> <dec_dr10> <outdir> <bands e.g. rz> [roman filter=f106] [fov=8] [noroman]"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import io, re, asdf
from astropy.io import fits
from astropy.wcs import WCS
from astropy.table import Table
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
name = sys.argv[1]; ra, dec, ra_a, dec_a = map(float, sys.argv[2:6]); outdir = sys.argv[6]; bands = sys.argv[7]
filt = sys.argv[8] if len(sys.argv) > 8 else "f106"; fov = float(sys.argv[9]) if len(sys.argv) > 9 else 8.0
os.makedirs(outdir, exist_ok=True); NPIX = 512; sc = fov / NPIX
jj, ii = np.mgrid[0:NPIX, 0:NPIX]; xi = -(ii - NPIX / 2 + 0.5) * sc; eta = -(jj - NPIX / 2 + 0.5) * sc
gra, gdec = tan_deproject(xi, eta, ra, dec)


def stretch(img, hi=40):
    v = img[np.isfinite(img)]; lo = np.percentile(v, 30); s = mad_sigma(v)
    return (255 * np.clip(np.nan_to_num(np.arcsinh((img - lo) / (2 * s)) / np.arcsinh(hi), nan=0), 0, 1)).astype(np.uint8)


def save(img8, fn):
    im = Image.fromarray(img8).convert("RGB"); d = ImageDraw.Draw(im); c = NPIX / 2 - 0.5
    g = 0.55 / sc; l = 0.9 / sc
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]: d.line([c + dx * g, c + dy * g, c + dx * (g + l), c + dy * (g + l)], fill=(0, 220, 255), width=2)      # Roman position
    x, y = tan_project(ra_a, dec_a, ra, dec); px = c - x / sc; py = c - y / sc; g2 = 0.2 / sc; l2 = 0.25 / sc
    for dx, dy in [(0.7071, 0.7071), (-0.7071, 0.7071)]: d.line([px + dx * g2, py + dy * g2, px + dx * (g2 + l2), py + dy * (g2 + l2)], fill=(255, 170, 0), width=2)   # DR10 catalogue position (ticks below it)
    q = 90
    while True:
        b = io.BytesIO(); im.save(b, "WEBP", quality=q)
        if b.tell() < 150_000 or q <= 30: break
        q -= 10
    open(fn, "wb").write(b.getvalue()); print(fn, b.tell(), "bytes, quality", q)


def wcentroid(img, x, y, sig=1.7, it=12):
    """Gaussian-windowed centroid (pixels), iterated from a starting position"""
    Y, X = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    for _ in range(it):
        w = np.exp(-0.5 * ((X - x) ** 2 + (Y - y) ** 2) / sig ** 2) * img; s = w.sum()
        if not np.isfinite(s) or s <= 0: return np.nan, np.nan
        nx = x + 2 * ((w * (X - x)).sum() / s); ny = y + 2 * ((w * (Y - y)).sum() / s)
        if np.hypot(nx - x, ny - y) < 1e-3: x, y = nx, ny; break
        x, y = nx, ny
    return x, y


# ---------- DECam (Legacy Surveys DR10 coadd, 0.262 arcsec/pixel) ----------
S = 240; t0 = time.time()
r = requests.get("https://www.legacysurvey.org/viewer/fits-cutout", params=dict(ra="%.6f" % ra, dec="%.6f" % dec, layer="ls-dr10", pixscale="0.262", bands=bands, size=S), headers=UA, timeout=300)
log_query("ls_dr10_cutout", "legacysurvey viewer fits-cutout", "%.5f %.5f %s" % (ra, dec, bands), r.status_code, len(r.content), time.time() - t0)
with fits.open(io.BytesIO(r.content)) as hd:
    cube = hd[0].data.astype(float); h = hd[0].header; w = WCS(h).celestial
if cube.ndim == 2: cube = cube[None]
sig = np.array([mad_sigma(p[np.isfinite(p)]) for p in cube]); img = (cube / sig[:, None, None] ** 2).sum(0) / (1 / sig ** 2).sum()      # inverse-variance sum of the bands
px, py = w.all_world2pix(gra, gdec, 0); out = map_coordinates(np.nan_to_num(img), [py, px], order=3, cval=np.nan)
save(stretch(out, 25), "%s/%s_decam_%s_2016.webp" % (outdir, name, bands))
# centroids: target and other DR10 point sources against their Roman positions
cd = np.cos(np.radians(dec)); b = 0.262 * S / 2 / 3600
k = Table.read(io.BytesIO(requests.get("https://www.legacysurvey.org/viewer/ls-dr10/cat.fits", params=dict(ralo="%.6f" % (ra - b / cd), rahi="%.6f" % (ra + b / cd), declo="%.6f" % (dec - b), dechi="%.6f" % (dec + b)), headers=UA, timeout=120).content)).to_pandas()
M = pd.read_parquet(W + "/edfs1062/roman_master.parquet", columns=["rid", "xi", "eta", "ra0", "dec0", "nexp", "ra", "dec", "ext", "sharp"]); M = M[M.nexp >= 2]
ra0, dec0 = M.ra0.values[0], M.dec0.values[0]; kx, ky = tan_project(k.ra.values, k.dec.values, ra0, dec0); tx, ty = tan_project(ra, dec, ra0, dec0)
m = M[(np.abs(M.xi - tx) < 40) & (np.abs(M.eta - ty) < 40)]; d, i = cKDTree(np.c_[m.xi, m.eta]).query(np.c_[kx, ky], distance_upper_bound=0.4)
img0 = np.nan_to_num(img - np.nanmedian(img)); res = []
for j in np.where(np.isfinite(d))[0]:
    x0, y0 = w.all_world2pix(k.ra.values[j], k.dec.values[j], 0); cx, cy = wcentroid(img0, float(x0), float(y0))
    if not np.isfinite(cx) or np.hypot(cx - x0, cy - y0) > 3: continue
    cra, cdec = w.all_pix2world(cx, cy, 0); ex, ey = tan_project(float(cra), float(cdec), ra0, dec0)
    snr = img0[int(round(cy)), int(round(cx))] / mad_sigma(img0)
    res.append(dict(dx=ex - m.xi.values[i[j]], dy=ey - m.eta.values[i[j]], snr=snr, sep=np.hypot(m.xi.values[i[j]] - tx, m.eta.values[i[j]] - ty), ptlike=(m.ext.values[i[j]] <= 0.5)))
Rz = pd.DataFrame(res); tg = Rz[Rz.sep < 0.05]; ot = Rz[(Rz.sep > 2) & (Rz.snr > 8)]
x0, y0 = w.all_world2pix(ra_a, dec_a, 0); cx, cy = wcentroid(img0, float(x0), float(y0)); cra, cdec = w.all_pix2world(cx, cy, 0); ex, ey = tan_project(float(cra), float(cdec), ra0, dec0)
print("DECam pixel centroid of the target minus Roman position: (%+.0f, %+.0f) mas; DR10 catalogue position minus Roman: (%+.0f, %+.0f) mas" % (1e3 * (ex - tx), 1e3 * (ey - ty), *(1e3 * np.array(tan_project(ra_a, dec_a, ra, dec)))))
if len(ot) >= 5: print("same centroid for %d other sources in the cutout (S/N > 8): median (%+.0f, %+.0f) mas, robust scatter (%.0f, %.0f) mas" % (len(ot), 1e3 * ot.dx.median(), 1e3 * ot.dy.median(), 1e3 * mad_sigma(ot.dx), 1e3 * mad_sigma(ot.dy)))
print("DR10 sources within 3 arcsec of the target:"); kk = k[np.hypot(kx - tx, ky - ty) < 3]
for _, s in kk.iterrows(): print("   offset (%+.2f, %+.2f) arcsec type %s r %.2f z %.2f" % (*tan_project(s.ra, s.dec, ra, dec), s.type.decode() if isinstance(s.type, bytes) else s.type, 22.5 - 2.5 * np.log10(max(s.flux_r, 1e-3)), 22.5 - 2.5 * np.log10(max(s.flux_z, 1e-3))))
# ---------- Euclid VIS ----------
sia = requests.get("https://irsa.ipac.caltech.edu/SIA", params=dict(COLLECTION="euclid_DpdMerBksMosaic", POS="circle %.6f %.6f 0.0005" % (ra, dec), RESPONSEFORMAT="CSV"), headers=UA, timeout=120)
for url in sorted(set(re.findall(r"https[^,]*BGSUB-MOSAIC-VIS[^,]*fits", sia.text))):
    url = url.replace("irsacloud.ipac.caltech.edu", "irsa.ipac.caltech.edu"); t0 = time.time()
    r = requests.get(url, params=dict(center="%.6f,%.6f" % (ra, dec), size="%darcsec" % int(np.ceil(fov * 1.6)), gzip="false"), headers=UA, timeout=300); log_query("euclid_cutout", url, "", r.status_code, len(r.content), time.time() - t0)
    if r.status_code != 200: continue
    with fits.open(io.BytesIO(r.content)) as hd: data = hd[0].data.astype(float); we = WCS(hd[0].header)
    px, py = we.all_world2pix(gra, gdec, 0); o = map_coordinates(np.nan_to_num(data), [py, px], order=1, cval=np.nan)
    if np.isfinite(o).mean() > 0.9 and (o != 0).mean() > 0.9: save(stretch(o), "%s/%s_euclid_vis_2024.webp" % (outdir, name)); break
if len(sys.argv) > 10 and sys.argv[10] == "noroman": sys.exit()
# ---------- Roman ----------
det = pd.read_parquet(W + "/edfs1062/roman_det.parquet"); E = pd.read_csv(W + "/edfs1062/exposures.csv")
rid = M.rid.values[np.argmin(np.hypot(M.xi - tx, M.eta - ty))]
d = det[(det.lab == rid) & (det.filt == filt)].sort_values("sn", ascending=False); d = d[d.edge > 60] if (d.edge > 60).sum() >= 1 else d
stack = []
for _, r0 in d.head(3).iterrows():
    e = E[E.ie == r0.ie].iloc[0]; key = "roman/public/1062/L2/%s_wfi%02d_%s_cal.asdf" % (e.exp.rsplit("_", 1)[0], r0.det, e.filt)
    t0 = time.time(); rq = requests.get("https://stpubdata.s3.amazonaws.com/" + key, headers=UA, timeout=900); rq.raise_for_status(); log_query("roman_cal", key, "", rq.status_code, len(rq.content), time.time() - t0)
    with asdf.open(io.BytesIO(rq.content)) as af:
        R = af["roman"]; im = np.asarray(R["data"], dtype=float); px, py = R["meta"]["wcs"].invert(gra, gdec)
    del rq
    o = map_coordinates(np.nan_to_num(im), [np.asarray(py), np.asarray(px)], order=1, cval=np.nan); stack.append(o - np.nanmedian(o)); print("Roman exposure", key, flush=True)
out = np.nanmedian(np.array(stack), axis=0) if len(stack) >= 3 else np.nanmin(np.array(stack), axis=0)
save(stretch(out), "%s/%s_roman_%s_2026.webp" % (outdir, name, filt))
print("centre = Roman position %.6f %.6f, field %.1f arcsec; cyan cross-hair = Roman position in every panel; orange ticks = DR10 catalogue position" % (ra, dec, fov))
