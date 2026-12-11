"""Page assets for one candidate: single-survey cutouts (clean pixels, CDS hips2fits, 256 px WebP) centred on the
companion's position at the survey epoch, plus the vetting sheet converted to WebP.
usage: python3 11_assets.py <ra> <dec> <pmra> <pmdec> <fov_arcsec> <outdir> <vetting_sheet.png> survey:label:epoch ..."""
import sys, io, os, time, urllib.request, urllib.parse
import numpy as np
from PIL import Image
UA = {"User-Agent": "Mozilla/5.0 (generic research client)"}
ra, dec, pmra, pmdec, fov = map(float, sys.argv[1:6]); out, sheet = sys.argv[6], sys.argv[7]
os.makedirs(out, exist_ok=True)
for spec in sys.argv[8:]:
    hips, name, ep = spec.split("|"); ep = float(ep)
    a = ra + pmra * (ep - 2017.5) / 3.6e6 / np.cos(np.radians(dec)); d = dec + pmdec * (ep - 2017.5) / 3.6e6
    p = dict(hips=hips, width=256, height=256, fov=fov / 3600, projection="TAN", coordsys="icrs", ra=a, dec=d, format="fits")
    url = "https://alasky.cds.unistra.fr/hips-image-services/hips2fits?" + urllib.parse.urlencode(p)
    raw = None
    for k in range(3):
        try: raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read(); break
        except Exception: time.sleep(3)
    if raw is None: print("failed", name); continue
    # minimal FITS reader (single HDU, BITPIX -32/-64/16/32)
    hdr = {}; i = 0
    while True:
        card = raw[i:i + 80].decode("ascii", "replace"); i += 80
        k_ = card[:8].strip()
        if "=" in card[:10]: hdr[k_] = card[10:].split("/")[0].strip()
        if k_ == "END": break
    i = ((i + 2879) // 2880) * 2880
    bp = int(hdr["BITPIX"]); nx, ny = int(hdr["NAXIS1"]), int(hdr["NAXIS2"])
    dt = {-32: ">f4", -64: ">f8", 16: ">i2", 32: ">i4", 8: "u1"}[bp]
    img = np.frombuffer(raw[i:i + nx * ny * abs(bp) // 8], dtype=dt).reshape(ny, nx).astype(float)
    img = img * float(hdr.get("BSCALE", 1)) + float(hdr.get("BZERO", 0))
    img = np.flipud(img)  # FITS row 0 is the bottom -> north up
    if os.environ.get("BGSUB"):  # remove the bright primary's halo with a wide median filter
        from scipy.ndimage import median_filter
        img = np.nan_to_num(img) - median_filter(np.nan_to_num(img), size=int(os.environ["BGSUB"]))
    c = img[96:160, 96:160]; good = np.isfinite(c)
    lo, hi = np.nanpercentile(c[good], 30), np.nanpercentile(c[good], 99.5)
    x = np.clip((img - lo) / (hi - lo + 1e-12), 0, 1); x = np.arcsinh(8 * x) / np.arcsinh(8)
    x = np.nan_to_num(x)
    Image.fromarray((255 * (1 - x)).astype("uint8")).save(os.path.join(out, name + ".webp"), "WEBP", quality=82)
    print("saved", name)
im = Image.open(sheet).convert("RGB")
im.save(os.path.join(out, "vetting_sheet.webp"), "WEBP", quality=80)
print("sheet", os.path.getsize(os.path.join(out, "vetting_sheet.webp")))
