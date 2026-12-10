"""Fallback image sources used because CADC (VLASS) and the NRAO VLASS cache were both offline on 2026-12-10 UTC:
  FIRST 1.4 GHz   - NASA SkyView (1.8"/pixel, 8' field)
  NVSS 1.4 GHz    - NASA SkyView (15"/pixel, 16' field)
  VLASS 1.2 QL    - Legacy Surveys viewer layer 'vlass1.2' (1"/pixel, 6.7' field; resampled by the viewer)
Every attempt is logged in tables/radio_fetch_log.txt."""
import os, requests
from common import *
os.makedirs("data/radio", exist_ok=True)
ra, dec = HOST_RA + 0.0095, HOST_DEC + 0.011      # centre between host and NE peak
J = [("first_skyview.fits", "https://skyview.gsfc.nasa.gov/current/cgi/runquery.pl", {"Position": f"{ra},{dec}", "Survey": "VLA FIRST (1.4 GHz)", "Return": "FITS", "Pixels": 267, "Size": 267*1.8/3600, "Sampler": "NN", "Projection": "Sin"}),
     ("nvss_skyview.fits", "https://skyview.gsfc.nasa.gov/current/cgi/runquery.pl", {"Position": f"{ra},{dec}", "Survey": "NVSS", "Return": "FITS", "Pixels": 64, "Size": 64*15/3600, "Sampler": "NN", "Projection": "Sin"}),
     ("vlass1.2_legacyviewer.fits", "https://www.legacysurvey.org/viewer/fits-cutout", {"ra": ra, "dec": dec, "layer": "vlass1.2", "pixscale": 1.0, "size": 400})]
with open("tables/radio_fetch_log.txt", "a") as log:
    for fn, url, par in J:
        try:
            r = requests.get(url, params=par, headers=UA, timeout=300); r.raise_for_status()
            assert r.content[:6] == b"SIMPLE", r.content[:80]
            open("data/radio/" + fn, "wb").write(r.content); log.write(f"OK\t{fn}\t{r.url}\t{len(r.content)} bytes\n"); print("ok", fn, len(r.content))
        except Exception as e:
            log.write(f"FAIL\t{fn}\t{url}\t{e!r}\n"); print("FAIL", fn, repr(e)[:200])
