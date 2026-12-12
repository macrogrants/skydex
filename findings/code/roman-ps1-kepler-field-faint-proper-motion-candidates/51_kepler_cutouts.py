"""Field C: cutouts for one object, PS1 stack image (about 2012) against a Roman F146 exposure (2026), on one grid centred
on the Roman position, and a pixel-level check of the first-epoch position: Gaussian-windowed centroids on the PS1 stack
cutout of the target and of nearby Gaia stars, the stars compared with their Gaia positions moved to the PS1 epoch.
usage: 51_kepler_cutouts.py <name> <idx | pos:ra_roman,dec_roman,ra_ps1,dec_ps1,epoch_ps1,pmE,pmN,band> <outdir> [band=auto] [fov=12] [noroman]
out: <outdir>/<name>_ps1_<band>_2012.webp, <name>_roman_f146_2026.webp; appends one line to <outdir>/pixel_check.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import io, asdf, glob
from astropy.io import fits
from astropy.wcs import WCS
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087")
name = sys.argv[1]; idx = int(sys.argv[2]) if not sys.argv[2].startswith("pos:") else -1; outdir = sys.argv[3]; band = sys.argv[4] if len(sys.argv) > 4 else "auto"; fov = float(sys.argv[5]) if len(sys.argv) > 5 else 12.0
os.makedirs(outdir, exist_ok=True); NPIX = 512; sc = fov / NPIX
if idx >= 0: o = pd.read_parquet(OUT + "/sel_all.parquet", filters=[("idx", "==", idx)]).iloc[0]
else:       # fast-channel object, not in the selection table: pos:<ra_roman>,<dec_roman>,<ra_ps1>,<dec_ps1>,<epoch_ps1>,<pmE>,<pmN>,<band>
    v = sys.argv[2][4:].split(","); o = pd.Series(dict(rra=float(v[0]), rdec=float(v[1]), raMean=float(v[2]), decMean=float(v[3]), epoch=float(v[4]), pmE=float(v[5]), pmN=float(v[6]), dt=2026.8 - float(v[4])))
    band = v[7] if band == "auto" else band
    F = pd.read_csv(W + "/kepler1087/footprint_det.csv"); cra = F[["ra1", "ra2", "ra3", "ra4"]].mean(1); cdec = F[["dec1", "dec2", "dec3", "dec4"]].mean(1)
    d = np.hypot((cra - o.rra) * np.cos(np.radians(o.rdec)), cdec - o.rdec); k = d.idxmin(); o["exp"] = F.exp[k]; o["det"] = F.det[k]; print("exposure", F.exp[k], "detector", F.det[k], "centre distance %.3f deg" % d[k])
ra, dec, ra_a, dec_a = o.rra, o.rdec, o.raMean, o.decMean
jj, ii = np.mgrid[0:NPIX, 0:NPIX]; xi = -(ii - NPIX / 2 + 0.5) * sc; eta = -(jj - NPIX / 2 + 0.5) * sc; gra, gdec = tan_deproject(xi, eta, ra, dec)
def stretch(img, hi=40):
    v = img[np.isfinite(img)]; lo = np.percentile(v, 30); s = mad_sigma(v)
    return (255 * np.clip(np.nan_to_num(np.arcsinh((img - lo) / (2 * s)) / np.arcsinh(hi), nan=0), 0, 1)).astype(np.uint8)
def save(img8, fn):
    im = Image.fromarray(img8).convert("RGB"); d = ImageDraw.Draw(im); c = NPIX / 2 - 0.5; g = 0.8 / sc; l = 1.2 / sc
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]: d.line([c + dx * g, c + dy * g, c + dx * (g + l), c + dy * (g + l)], fill=(0, 220, 255), width=2)      # Roman position
    x, y = tan_project(ra_a, dec_a, ra, dec); px = c - x / sc; py = c - y / sc; g2 = 0.35 / sc; l2 = 0.5 / sc
    for dx, dy in [(0.7071, 0.7071), (-0.7071, 0.7071)]: d.line([px + dx * g2, py + dy * g2, px + dx * (g2 + l2), py + dy * (g2 + l2)], fill=(255, 170, 0), width=2)   # PS1 mean position (ticks below it)
    q = 90
    while True:
        b = io.BytesIO(); im.save(b, "WEBP", quality=q)
        if b.tell() < 150_000 or q <= 30: break
        q -= 10
    open(fn, "wb").write(b.getvalue()); print(fn, b.tell(), "bytes", flush=True)
def wcentroid(img, x, y, sig=2.0, it=15):
    Y, X = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    for _ in range(it):
        w = np.exp(-0.5 * ((X - x) ** 2 + (Y - y) ** 2) / sig ** 2) * img; s = w.sum()
        if not np.isfinite(s) or s <= 0: return np.nan, np.nan
        nx = x + 2 * ((w * (X - x)).sum() / s); ny = y + 2 * ((w * (Y - y)).sum() / s)
        if np.hypot(nx - x, ny - y) < 1e-3: return nx, ny
        x, y = nx, ny
    return x, y
def get(url, par, ctx):
    t0 = time.time(); r = requests.get(url, params=par, headers=UA, timeout=300); log_query(ctx, url, str(par)[:200], r.status_code, len(r.content), time.time() - t0); r.raise_for_status(); return r
# ---------- PS1 stack ----------
if band == "auto":
    mags = {b: (o[b + "MeanPSFMagErr"] if o[b + "MeanPSFMag"] > 0 and o[b + "MeanPSFMagErr"] > 0 else 9) for b in "rizy"}; band = min(mags, key=mags.get)
tab = get("https://ps1images.stsci.edu/cgi-bin/ps1filenames.py", {"ra": "%.6f" % ra, "dec": "%.6f" % dec, "filters": band}, "ps1 filenames").text.split("\n")
fn = tab[1].split()[tab[0].split().index("filename")]
h = fits.open(io.BytesIO(get("https://ps1images.stsci.edu/cgi-bin/fitscut.cgi", {"ra": "%.6f" % ra, "dec": "%.6f" % dec, "size": 480, "format": "fits", "red": fn}, "ps1 cutout").content))
img = h[0].data.astype(float); w = WCS(h[0].header); px, py = w.all_world2pix(gra, gdec, 0)
save(stretch(map_coordinates(np.nan_to_num(img), [py, px], order=1, cval=np.nan)), "%s/%s_ps1_%s_2012.webp" % (outdir, name, band))
# pixel check: Gaia stars within 55" moved to the PS1 epoch against their windowed centroids on the stack cutout
G = pd.read_parquet(OUT + "/gaia_all.parquet", columns=["ra", "dec", "pmra", "pmdec", "tie", "phot_g_mean_mag"]); g = G[G.tie & (np.abs(G.dec - dec) < 55 / 3600.) & (np.abs(G.ra - ra) * np.cos(np.radians(dec)) < 55 / 3600.)]
dtp = o.epoch - 2016.0; gr = g.ra.values + g.pmra.values * dtp / 3.6e6 / np.cos(np.radians(g.dec.values)); gd = g.dec.values + g.pmdec.values * dtp / 3.6e6
bg = np.nanmedian(img); im0 = np.nan_to_num(img - bg); res = []
for a, b in zip(gr, gd):
    x0, y0 = w.all_world2pix(a, b, 0); x1, y1 = wcentroid(im0, float(x0), float(y0))
    if np.isfinite(x1) and np.hypot(x1 - x0, y1 - y0) < 2: a1, b1 = w.all_pix2world(x1, y1, 0); res.append(((a1 - a) * np.cos(np.radians(dec)) * 3.6e6, (b1 - b) * 3.6e6))
res = np.array(res); tie = np.median(res, 0) if len(res) >= 5 else np.array([np.nan, np.nan])
x0, y0 = w.all_world2pix(ra_a, dec_a, 0); x1, y1 = wcentroid(im0, float(x0), float(y0)); a1, b1 = w.all_pix2world(x1, y1, 0)
pE = ((ra - a1) * np.cos(np.radians(dec)) * 3.6e6 + tie[0]) / o["dt"]; pN = ((dec - b1) * 3.6e6 + tie[1]) / o["dt"]        # Roman minus PS1-pixel centroid (tied to Gaia)
line = "%s,%d,%s,%d,%.1f,%.1f,%.1f,%.1f,%.2f,%.2f,%.2f,%.2f" % (name, idx, band, len(res), tie[0], tie[1], mad_sigma(res[:, 0]) if len(res) > 4 else np.nan, mad_sigma(res[:, 1]) if len(res) > 4 else np.nan, pE, pN, o.pmE, o.pmN)
hdr = "name,idx,band,n_gaia,tieE_mas,tieN_mas,scatE_mas,scatN_mas,pix_pmE,pix_pmN,cat_pmE,cat_pmN\n"; f = outdir + "/pixel_check.csv"
open(f, "a").write(("" if os.path.exists(f) else hdr) + line + "\n"); print(hdr + line, flush=True)
if "noroman" in sys.argv: sys.exit()
# ---------- Roman: the exposure in which the object was measured ----------
exp = o["exp"] if idx < 0 else pd.read_csv(OUT + "/det_stats.csv").query("ie == %d" % int(o.ie)).exp.iloc[0]; key = "roman/public/1087/L2/%s_wfi%02d_f146_cal.asdf" % (exp, int(o.det))
t0 = time.time(); rq = requests.get("https://stpubdata.s3.amazonaws.com/" + key, headers=UA, timeout=900); rq.raise_for_status(); log_query("roman_cal", key, "", rq.status_code, len(rq.content), time.time() - t0)
with asdf.open(io.BytesIO(rq.content)) as af:
    R = af["roman"]; im = np.asarray(R["data"], dtype=float); px, py = R["meta"]["wcs"].invert(gra, gdec)
del rq
save(stretch(map_coordinates(np.nan_to_num(im), [np.asarray(py), np.asarray(px)], order=1, cval=np.nan)), "%s/%s_roman_f146_2026.webp" % (outdir, name))
print("centre = Roman position %.6f %.6f, field %.1f arcsec; cyan cross-hair = Roman position; orange ticks = PS1 mean position" % (ra, dec, fov))
