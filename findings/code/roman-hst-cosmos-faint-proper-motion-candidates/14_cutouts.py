"""Two-epoch cutouts for a candidate: HST ACS F814W (IRSA COSMOS ACS v2.0 tile, 2003-2005) and Roman WFI (L2 cal image).
Both north up, east left, same field of view, 512x512 WebP; tick marks at the first-epoch and Roman-epoch positions.
usage: 14_cutouts.py <name> <ra_roman> <dec_roman> <ra_acs> <dec_acs> <outdir> [filter=f158] [fov_arcsec=12]"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import io, asdf
from astropy.io import fits
from astropy.wcs import WCS
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
name = sys.argv[1]; ra, dec, ra_a, dec_a = map(float, sys.argv[2:6]); outdir = sys.argv[6]
filt = sys.argv[7] if len(sys.argv) > 7 else "f158"; fov = float(sys.argv[8]) if len(sys.argv) > 8 else 12.0
os.makedirs(outdir, exist_ok=True)
NPIX = 512; sc = fov / NPIX
rac = 0.5 * (ra + ra_a); decc = 0.5 * (dec + dec_a)          # centre between the two positions
jj, ii = np.mgrid[0:NPIX, 0:NPIX]
xi = -(ii - NPIX / 2 + 0.5) * sc; eta = -(jj - NPIX / 2 + 0.5) * sc       # row 0 = north, column 0 = east
gra, gdec = tan_deproject(xi, eta, rac, decc)


def stretch(img):
    v = img[np.isfinite(img)]
    lo = np.percentile(v, 30); s = mad_sigma(v)
    z = np.arcsinh((img - lo) / (2 * s)) / np.arcsinh(40)
    return (255 * np.clip(np.nan_to_num(z, nan=0), 0, 1)).astype(np.uint8)


def save(img8, fn, marks):
    im = Image.fromarray(img8).convert("RGB"); d = ImageDraw.Draw(im)
    for (r, dd, col) in marks:
        x, y = tan_project(r, dd, rac, decc); px = NPIX / 2 - 0.5 - x / sc; py = NPIX / 2 - 0.5 - y / sc
        g = 0.45 / sc; l = 0.6 / sc
        for dx, dy in [(1, 0), (0, -1)]:
            d.line([px + dx * g, py + dy * g, px + dx * (g + l), py + dy * (g + l)], fill=col, width=2)
    q = 90
    while True:
        b = io.BytesIO(); im.save(b, "WEBP", quality=q)
        if b.tell() < 150_000 or q <= 30: break
        q -= 10
    open(fn, "wb").write(b.getvalue()); print(fn, b.tell(), "bytes, quality", q)


marks = [(ra_a, dec_a, (255, 170, 0)), (ra, dec, (0, 220, 255))]        # orange = ACS-epoch position, cyan = Roman-epoch position
# ---------- ACS ----------
t = tap_sync(IRSA, "SELECT fname, ra, dec FROM cosmos.cosmos_acs_2_0 WHERE file_type='science' AND ra BETWEEN %f AND %f AND dec BETWEEN %f AND %f" % (rac - 0.06, rac + 0.06, decc - 0.06, decc + 0.06), ctx="acs_tiles")
x, y = tan_project(t.ra, t.dec, rac, decc); t["d"] = np.maximum(np.abs(x), np.abs(y)); t = t.sort_values("d")
ok = False
for fn in t.fname.values[:3]:
    # the IRSA file server has no cutout service for these tiles; the header and only the needed image rows are fetched with
    # HTTP byte ranges (uncompressed FITS, 7500 x 7500 float32)
    url = "https://irsa.ipac.caltech.edu/data/COSMOS/" + fn
    t0 = time.time(); r = requests.get(url, headers=dict(UA, Range="bytes=0-287999"), timeout=120); log_query("acs_header", url, "", r.status_code, len(r.content), time.time() - t0)
    if r.status_code not in (200, 206): continue
    cards = [r.content[k:k + 80] for k in range(0, len(r.content), 80)]
    kend = next(k for k, c in enumerate(cards) if c.rstrip() == b"END")
    hdr = fits.Header.fromstring(b"".join(cards[:kend + 1]).decode("ascii", "replace"))
    hlen = (kend * 80 // 2880 + 1) * 2880
    w = WCS(hdr); n1, n2 = hdr["NAXIS1"], hdr["NAXIS2"]
    px, py = w.all_world2pix(gra, gdec, 0)
    if px.min() < 2 or py.min() < 2 or px.max() > n1 - 3 or py.max() > n2 - 3: continue
    ya = int(np.floor(py.min())) - 2; yb = int(np.ceil(py.max())) + 3
    t0 = time.time(); r = requests.get(url, headers=dict(UA, Range="bytes=%d-%d" % (hlen + ya * n1 * 4, hlen + yb * n1 * 4 - 1)), timeout=600); log_query("acs_rows", url, "rows %d-%d" % (ya, yb), r.status_code, len(r.content), time.time() - t0)
    data = np.frombuffer(r.content, dtype=">f4").reshape(yb - ya, n1).astype(float)
    img = map_coordinates(np.nan_to_num(data), [py - ya, px], order=1, cval=np.nan)
    if np.isfinite(img).mean() > 0.9 and np.nanstd(img) > 0 and (img != 0).mean() > 0.9:
        save(stretch(img), "%s/%s_acs_f814w_2004.webp" % (outdir, name), marks); ok = True
        print("ACS tile", fn); break
if not ok: print("ACS cutout failed")
# ---------- Roman ----------
det = pd.read_parquet(W + "/cosmos/roman_det.parquet"); E = pd.read_csv(W + "/cosmos/exposures.csv"); M = pd.read_parquet(W + "/cosmos/roman_master.parquet", columns=["rid", "xi", "eta", "ra0", "dec0"])
x0, y0 = tan_project(ra, dec, M.ra0[0], M.dec0[0])
rid = M.rid.values[np.argmin(np.hypot(M.xi - x0, M.eta - y0))]
d = det[(det.lab == rid) & (det.filt == filt)].sort_values("sn", ascending=False)
if len(d) == 0: d = det[det.lab == rid].sort_values("sn", ascending=False)
d = d[d.edge > 60] if (d.edge > 60).sum() >= 1 else d
stack = []; used = []
for _, r0 in d.head(4).iterrows():          # median of up to 4 exposures removes cosmic rays and hot pixels
    e = E[E.ie == r0.ie].iloc[0]
    key = "roman/public/1049/L2/%s_wfi%02d_%s_cal.asdf" % (e.exp.rsplit("_", 1)[0], r0.det, e.filt)
    print("Roman exposure", key, "mjd", e.mjd, "S/N", r0.sn, "pixel", r0.x_psf, r0.y_psf, flush=True)
    t0 = time.time(); rq = requests.get("https://stpubdata.s3.amazonaws.com/" + key, headers=UA, timeout=900); rq.raise_for_status()
    log_query("roman_cal", key, "", rq.status_code, len(rq.content), time.time() - t0)
    with asdf.open(io.BytesIO(rq.content)) as af:
        R = af["roman"]; img = np.asarray(R["data"], dtype=float); w = R["meta"]["wcs"]
        px, py = w.invert(gra, gdec)
    del rq
    o = map_coordinates(np.nan_to_num(img), [np.asarray(py), np.asarray(px)], order=1, cval=np.nan)
    stack.append(o - np.nanmedian(o)); used.append(e.exp)
out = np.nanmedian(np.array(stack), axis=0) if len(stack) >= 3 else np.nanmin(np.array(stack), axis=0) if len(stack) == 2 else stack[0]
save(stretch(out), "%s/%s_roman_%s_2026.webp" % (outdir, name, e.filt), marks)
print("Roman cutout: %s of %d exposures: %s" % ("median" if len(stack) >= 3 else "minimum" if len(stack) == 2 else "single", len(stack), ", ".join(used)))
print("cutout centre %.6f %.6f fov %.1f arcsec; orange ticks = first-epoch position, cyan ticks = Roman position; filter %s" % (rac, decc, fov, e.filt))
