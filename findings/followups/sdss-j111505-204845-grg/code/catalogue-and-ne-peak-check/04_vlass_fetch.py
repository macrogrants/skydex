"""List every public VLASS image plane covering the field at CADC and download 3' cutouts (Stokes I tt0)."""
import os, sys, requests
from astroquery.cadc import Cadc
from astropy.coordinates import SkyCoord
import astropy.units as u
from common import *
os.makedirs("data/vlass", exist_ok=True)
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
# centre between host and NE peak so both are inside the cutout
cen = SkyCoord((HOST_RA+0.0095)*u.deg, (HOST_DEC+0.011)*u.deg)
cadc = Cadc()
res = cadc.query_region(cen, radius=0.02*u.deg, collection="VLASS")
print(len(res), "planes"); 
res["observationID", "productID", "calibrationLevel", "time_bounds_lower", "dataProductType", "position_sampleSize"].pprint(max_lines=-1, max_width=-1)
res.write("tables/vlass_cadc_planes.csv", overwrite=True)
urls = cadc.get_image_list(res, cen, 0.03*u.deg)
print(len(urls), "cutout urls")
with open("tables/vlass_cutout_urls.txt", "w") as f:
    for uu in urls: f.write(uu + "\n")
for uu in urls:
    if "rms" in uu or "alpha" in uu or "tt1" in uu: continue
    name = [p for p in uu.split("ID=")[1].split("&")[0].split("%2F")][-1] if "ID=" in uu else uu.split("/")[-1].split("?")[0]
    name = requests.utils.unquote(name).split("/")[-1]
    fn = "data/vlass/" + name
    if os.path.exists(fn): continue
    try:
        r = requests.get(uu, headers=UA, timeout=300); r.raise_for_status()
        if r.content[:6] != b"SIMPLE": print("NOT FITS", name, r.content[:100]); continue
        open(fn, "wb").write(r.content); print("ok", name, len(r.content))
    except Exception as e:
        print("FAIL", name, repr(e)[:200])
