"""One 512 x 512 WebP per candidate: a 3 x 3 grid of north-up, east-left panels 4.4 arcsec across.
Rows 1-2: Roman WFI filters (median of all exposures, each resampled to north-up with the local affine transform stored by
20_forced.py). Row 3: Euclid Q1 MER mosaics (VIS, Y or J, H), epoch 2024-09, cut out by the IRSA file server (program 1062
only); a field without Euclid coverage gets Roman panels only.
Marks: cyan ticks at the Roman-epoch position on every panel; orange ticks at the Euclid-catalogue position (if given).
usage: 50_panels.py <field> <tag> <outdir> <name> [ra_euclid dec_euclid]      (name as in the forced table)"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import io, glob, re
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
field, tag, outdir, name = sys.argv[1:5]
pe = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else None
D = W + "/" + field; os.makedirs(outdir, exist_ok=True)
F = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(D + "/forced_%s*.parquet" % tag))], ignore_index=True)
F = F[(F.name == name) & (F.kind == "cand")].drop_duplicates(["ie", "det"])
cuts = {}
for f in sorted(glob.glob(D + "/cut_%s*.npz" % tag)):
    z = np.load(f)
    for k in z.files:
        if k.startswith(name + "|"): cuts[k] = z[k]
cand = pd.read_csv(D + "/stageA_candidates.csv"); c = cand[cand.name == name].iloc[0]; ra, dec = float(c.ra), float(c.dec)
NP = 170; FOV = 4.4; sc = FOV / NP
jj, ii = np.mgrid[0:NP, 0:NP]; xi = -(ii - NP / 2 + 0.5) * sc; eta = -(jj - NP / 2 + 0.5) * sc      # row 0 north, column 0 east


def stretch(img, sig=None):
    v = img[np.isfinite(img)]
    if not len(v): return np.zeros(img.shape, np.uint8)
    lo = np.median(v); s = sig if sig else mad_sigma(v); s = s if s > 0 else 1.0
    z = (img - lo) / s; z = np.arcsinh(np.clip(z, -3, None) / 3.0); z = (z - np.arcsinh(-1.0)) / (np.arcsinh(15.0) - np.arcsinh(-1.0))
    return (255 * (1 - np.clip(np.nan_to_num(z, nan=0.0), 0, 1))).astype(np.uint8)          # inverted: sources dark


panels = []
for f in ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]:
    q = F[F.filt == f]; st = []
    for _, r in q.iterrows():
        v = cuts.get("%s|%d|%d" % (name, r.ie, r.det))
        if v is None: continue
        n2 = 41 * 41; im = v[:n2].reshape(41, 41).astype(float); cx, cy = v[n2], v[n2 + 1]; px = v[n2 + 2:n2 + 5]; py = v[n2 + 5:n2 + 8]
        x = cx + px[1] * xi + px[2] * eta; y = cy + py[1] * xi + py[2] * eta
        bad = ~np.isfinite(im); im2 = np.where(bad, np.nanmedian(im), im)
        o = map_coordinates(im2, [y, x], order=1, cval=np.nan); b = map_coordinates(bad.astype(float), [y, x], order=1, cval=1.0)
        o[b > 0.3] = np.nan; st.append(o - np.nanmedian(o))
    if not len(q): continue
    if st:
        with np.errstate(all="ignore"): s_ = np.nanmedian(np.array(st), axis=0)
        sn = float(np.nansum(q.f02 / q.e02 ** 2) / np.sqrt(np.nansum(1 / q.e02 ** 2)))
        panels.append(("%s  n=%d  S/N %.1f" % (f.upper(), len(st), sn), stretch(s_)))
# ---------- Euclid ----------
if field == "edfs1062":
    from astropy.io import fits
    from astropy.wcs import WCS
    gra, gdec = tan_deproject(xi, eta, ra, dec)
    try:
        sia = requests.get("https://irsa.ipac.caltech.edu/SIA", params=dict(COLLECTION="euclid_DpdMerBksMosaic", POS="circle %.6f %.6f 0.0005" % (ra, dec), RESPONSEFORMAT="CSV"), headers=UA, timeout=120)
        log_query("euclid_sia", "https://irsa.ipac.caltech.edu/SIA", "circle %.6f %.6f" % (ra, dec), sia.status_code, len(sia.content), 0)
        for band, lab in (("VIS", "Euclid VIS 2024"), ("NIR-Y", "Euclid Y 2024"), ("NIR-J", "Euclid J 2024"), ("NIR-H", "Euclid H 2024")):
            urls = sorted(set(re.findall(r"https[^,]*BGSUB-MOSAIC-%s[^,]*fits" % band, sia.text))); done = False
            for url in urls:
                url = url.replace("irsacloud.ipac.caltech.edu", "irsa.ipac.caltech.edu")
                r = requests.get(url, params=dict(center="%.6f,%.6f" % (ra, dec), size="12arcsec", gzip="false"), headers=UA, timeout=300); log_query("euclid_cutout", url, "", r.status_code, len(r.content), 0)
                if r.status_code != 200: continue
                with fits.open(io.BytesIO(r.content)) as hd: data = hd[0].data.astype(float); w = WCS(hd[0].header)
                pxx, pyy = w.all_world2pix(gra, gdec, 0); img = map_coordinates(np.nan_to_num(data), [pyy, pxx], order=1, cval=np.nan)
                if np.isfinite(img).mean() > 0.9 and (img != 0).mean() > 0.9:
                    big = data[np.isfinite(data) & (data != 0)]; panels.append((lab, stretch(img, sig=mad_sigma(big)))); done = True; break
            if not done: print("no Euclid", band, "cutout for", name)
    except Exception as ex:
        print("Euclid cutouts failed:", repr(ex)[:200])
panels = panels[:9] if len(panels) <= 9 else panels[:6] + panels[-3:]
canvas = Image.new("RGB", (512, 512), (255, 255, 255)); d = ImageDraw.Draw(canvas)
for k, (lab, im8) in enumerate(panels):
    x0 = 1 + (k % 3) * 170; y0 = 1 + (k // 3) * 170
    canvas.paste(Image.fromarray(im8).convert("RGB"), (x0, y0))
    g = 0.35 / sc; l = 0.45 / sc; cxp = x0 + NP / 2 - 0.5; cyp = y0 + NP / 2 - 0.5
    for dx, dy in [(1, 0), (0, -1)]: d.line([cxp + dx * g, cyp + dy * g, cxp + dx * (g + l), cyp + dy * (g + l)], fill=(0, 150, 220), width=1)
    if pe is not None:
        ex, ey = tan_project(pe[0], pe[1], ra, dec); qx = cxp - float(ex) / sc; qy = cyp - float(ey) / sc
        for dx, dy in [(-1, 0), (0, 1)]: d.line([qx + dx * g, qy + dy * g, qx + dx * (g + l), qy + dy * (g + l)], fill=(230, 120, 0), width=1)
    d.rectangle([x0, y0, x0 + NP - 1, y0 + NP - 1], outline=(120, 120, 120)); d.text((x0 + 4, y0 + 3), lab, fill=(180, 0, 0))
q = 90
while True:
    b = io.BytesIO(); canvas.save(b, "WEBP", quality=q)
    if b.tell() < 150_000 or q <= 30: break
    q -= 10
fn = "%s/%s.webp" % (outdir, name.replace(" ", "_").replace("+", "p")); open(fn, "wb").write(b.getvalue()); print(fn, b.tell(), "bytes, quality", q, "panels", [p[0] for p in panels])
