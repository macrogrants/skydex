"""Assets for the finding page: stacked vetting sheet (WebP <= 150 KB) and three 30-arcsec cutouts of the lead object.
Usage: 15_assets.py res vetdir outdir lead other..."""
import sys, os, csv, time, io
import numpy as np, requests
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import fl, UA
res, vet, out = sys.argv[1:4]; names = sys.argv[4:]; os.makedirs(out, exist_ok=True)
ims = [Image.open(os.path.join(vet, n + ".png")).convert("RGB") for n in names]
W = max(i.width for i in ims); H = sum(i.height for i in ims)
sheet = Image.new("RGB", (W, H), (250, 250, 250)); y = 0
for i in ims: sheet.paste(i, (0, y)); y += i.height
for q in (82, 70, 60, 50, 40):
    b = io.BytesIO(); sheet.save(b, "WEBP", quality=q)
    if b.tell() <= 145 * 1024: break
open(os.path.join(out, "vetting_sheet.webp"), "wb").write(b.getvalue()); print("vetting_sheet.webp", b.tell(), "bytes q", q, sheet.size)
s4 = {r["source_name"]: r for r in csv.DictReader(open(os.path.join(res, "stage4.csv")))}
r = s4[names[0]]; a, d = fl(r["v_ra2000"]), fl(r["v_dec2000"])
for hips, fn in (("wfau.roe.ac.uk/P/VISTA/VHS/J", "vhs_j.webp"), ("CDS/P/DESI-Legacy-Surveys/DR10/z", "ls_dr10_z.webp"), ("CDS/P/unWISE/W2", "unwise_w2.webp")):
    q = requests.get("https://alasky.cds.unistra.fr/hips-image-services/hips2fits", params=dict(hips=hips, width=512, height=512, fov=30 / 3600, projection="TAN", coordsys="icrs", ra=a, dec=d, format="jpg", stretch="linear", min_cut="20%", max_cut="99.7%", cmap="Greys"), headers={"User-Agent": UA}, timeout=90)
    if q.status_code != 200: print(fn, "FAILED", q.status_code); continue
    im = Image.open(io.BytesIO(q.content)).convert("L"); b = io.BytesIO(); im.save(b, "WEBP", quality=80)
    open(os.path.join(out, fn), "wb").write(b.getvalue()); print(fn, b.tell()); time.sleep(1.5)
