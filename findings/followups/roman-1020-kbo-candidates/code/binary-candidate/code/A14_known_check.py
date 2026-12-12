"""Known small bodies near the double-source candidate (SH-R1020-007) at mid-stare: JPL sb_ident, geocentric (code 500), half-width 0.15 deg
(Roman is 0.01 au from Earth: parallax 48 arcsec at 43 au, 69 arcsec at 30 au, so a known distant body would lie well inside the box).
-> work/satellite/A14_known_check.txt, A14_sbident.json"""
import json, datetime, numpy as np, requests
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u
W = "work/satellite"; ra, dec, mjd = 156.240553, 10.037895, 61337.54213; c0 = SkyCoord(ra * u.deg, dec * u.deg); t = Time(mjd, format="mjd", scale="utc"); h = c0.ra.hms; d = c0.dec.signed_dms
p = {"mpc-code": "500", "obs-time": t.strftime("%Y-%m-%d_%H:%M:%S"), "fov-ra-center": "%02d-%02d-%05.2f" % (h.h, h.m, h.s), "fov-dec-center": "%s%02d-%02d-%05.2f" % ("M" if d.sign < 0 else "", d.d, d.m, d.s),
     "fov-ra-hwidth": 0.15, "fov-dec-hwidth": 0.15, "two-pass": "true", "suppress-first-pass": "true", "mag-required": "false"}
r = requests.get("https://ssd-api.jpl.nasa.gov/sb_ident.api", params=p, headers={"User-Agent": "python-requests"}, timeout=(30, 600)); out = open(W + "/A14_known_check.txt", "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.write(s + "\n")
say("query", r.url, "status", r.status_code, "at", datetime.datetime.utcnow().isoformat()[:16], "UTC")
if r.status_code != 200: say("FAILED: not checked"); raise SystemExit(1)
j = r.json(); json.dump(j, open(W + "/A14_sbident.json", "w")); rows = j.get("data_second_pass") or []; f = lambda s: float(s) if s not in ("n.a.", "", None) else np.nan
say("%d known small bodies within +-0.15 deg of (%.6f, %+.6f) at %s (geocentric)" % (len(rows), ra, dec, t.isot[:16]))
for o in rows:
    c = SkyCoord(o[1], o[2].replace("'", " ").replace('"', ""), unit=(u.hourangle, u.deg)); say("  %-28s sep %6.1f arcsec  V %s  rates (RA*cosDec, Dec) %s %s arcsec/h" % (o[0], c.separation(c0).arcsec, o[6], o[7], o[8]))
say("target motion from Roman: +2.246, -0.848 arcsec/h (east, north); a match needs a distant body (rate below about 4 arcsec/h) within about 100 arcsec")
