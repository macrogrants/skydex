# Page images (DES variant of 13_assets.py): three 512x512 WebP cutouts centred on the CatWISE2020 position (30 arcsec, N up, E left) from public
# HiPS surveys (CDS hips2fits), and the six-panel vetting sheet re-saved under 150 KB.
# usage: 13_assets.py <ra> <dec> <outdir> <sheet.png>
import sys, io, os, numpy as np, requests
from astropy.io import fits
from PIL import Image
S = requests.Session(); S.headers["User-Agent"] = "python-astro-client"
ra, dec, outdir, sheet = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4]
os.makedirs(outdir, exist_ok=True)
for hips, tag in (("CDS/P/2MASS/J", "2mass_j_2000"), ("CDS/P/DES-DR2/z", "des_z_2016"), ("CDS/P/unWISE/W2", "unwise_w2")):
    r = S.get("https://alasky.cds.unistra.fr/hips-image-services/hips2fits", params=dict(hips=hips, width=256, height=256, fov=30 / 3600, projection="TAN", coordsys="icrs", ra=ra, dec=dec, format="fits"), timeout=120)
    r.raise_for_status(); d = fits.open(io.BytesIO(r.content))[0].data.astype(float)
    med = np.nanmedian(d); sig = 1.4826 * np.nanmedian(np.abs(d - med)) + 1e-12
    v = np.clip((d - (med - 2 * sig)) / (16 * sig), 0, 1); v = np.nan_to_num(v)
    img = Image.fromarray((255 * (1 - v[::-1, :])).astype("uint8")).convert("RGB").resize((512, 512), Image.BICUBIC)   # FITS row 0 is south; TAN image already has East left
    fn = f"{outdir}/{tag}.webp"; img.save(fn, "WEBP", quality=82, method=6); print(fn, os.path.getsize(fn) // 1024, "KB")
im = Image.open(sheet).convert("RGB"); fn = f"{outdir}/vetting_sheet.webp"; im.save(fn, "WEBP", quality=80, method=6); print(fn, os.path.getsize(fn) // 1024, "KB")
