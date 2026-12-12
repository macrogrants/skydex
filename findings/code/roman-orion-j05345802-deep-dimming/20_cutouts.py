"""Cutouts for a draft entry: archival image(s) beside the Roman image, same sky area, north up, east left.
usage: 20_cutouts.py <field> <ra> <dec> <outdir> <fov_arcsec> <survey:band,...> <roman filter,...>
Each output is a 512x512 WebP (quality 82, at most 150 KB), grey scale, asinh stretch, bright = dark sky inverted
(sources white on black).  Roman: one L2 exposure per filter (the first covering one without DO_NOT_USE pixels in the
core), resampled bilinearly to the tangent plane with the WCS fit of 03_master.py.  Writes cutouts.json with labels."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, hips, l2cut
from PIL import Image
from scipy.ndimage import map_coordinates, zoom
field, ra, dec, outdir, fov = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], float(sys.argv[5])
arch_list = [s.split(":") for s in sys.argv[6].split(",") if s]; rfilts = [f for f in sys.argv[7].split(",") if f]
os.makedirs(outdir, exist_ok=True); N = 512; meta = []


def save(img, name):
    v = img[np.isfinite(img)]; lo = np.percentile(v, 25); hi = np.percentile(v, 99.8); s = max(hi - lo, 1e-9)
    g = np.arcsinh(np.clip((img - lo) / s, -0.02, 3) * 10); g = (g - np.arcsinh(-0.2)) / (np.arcsinh(30) - np.arcsinh(-0.2))
    g = np.nan_to_num(np.clip(g, 0, 1)); p = os.path.join(outdir, name)
    for q in (82, 70, 55, 40):
        Image.fromarray((g * 255).astype("u1")).save(p, "WEBP", quality=q)
        if os.path.getsize(p) <= 150000: break
    return os.path.getsize(p)


for sv, b in arch_list:
    im = hips.cutout(sv, b, ra, dec, fov)
    if im is None: print("no image", sv, b); continue
    im = zoom(np.nan_to_num(im, nan=np.nanmedian(im)), N / im.shape[0], order=1)[::-1]      # FITS row 0 is south: flip so north is up
    nm = "%s_%s.webp" % (sv, b.lower()); sz = save(im, nm); meta.append(dict(file=nm, survey=sv, band=b, bytes=sz)); print(nm, sz)
cov = l2cut.covering(field, ra, dec, margin=int(fov / 0.11 / 2) + 5)
half = int(fov / 0.11 / 2 * 1.45) + 4
for f in rfilts:
    done = False
    for c in sorted([c for c in cov if c["filt"] == f], key=lambda c: c["mjd"]):
        cu = l2cut.fetch_cutout(c["key"], c["x"], c["y"], half=half)
        x, y = c["x"] - cu["x0"], c["y"] - cu["y0"]
        if ((cu["dq"][int(y) - 3:int(y) + 4, int(x) - 3:int(x) + 4] & 1) > 0).sum() > 0: continue
        # output grid: column 0 = east (left), row 0 = north (top)
        t = (np.arange(N) + 0.5) / N - 0.5
        dx, dy = np.meshgrid(-t * fov / 3600.0, -t * fov / 3600.0)           # dx: +east at left ; dy: +north at top
        rr = ra + dx / np.cos(np.radians(dec)); dd = dec + dy
        px, py = l2cut.sky2pix(field, c["k"], rr.ravel(), dd.ravel())
        img = np.nan_to_num(cu["data"], nan=np.nanmedian(cu["data"]))
        out = map_coordinates(img, [py - cu["y0"], px - cu["x0"]], order=1, mode="nearest").reshape(N, N)
        nm = "roman_%s.webp" % f; sz = save(out, nm)
        meta.append(dict(file=nm, survey="roman", band=f.upper(), exposure=c["file"], mjd=c["mjd"], bytes=sz)); print(nm, sz, c["file"]); done = True; break
    if not done: print("no clean Roman exposure for", f)
json.dump(dict(ra=ra, dec=dec, fov_arcsec=fov, orientation="north up, east left", cutouts=meta), open(os.path.join(outdir, "cutouts.json"), "w"), indent=1)
