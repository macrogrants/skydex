"""Known small bodies in the DECam field of one night, as seen from Cerro Tololo (JPL sb_ident, two-pass, observatory code W84), at the
night's reference time; and a match of the night's 'bound' survivors against them and against Neptune's moons.
usage: B6_known.py <caldat>  -> work/satellite/B6_known_<caldat>.csv, B6_sbident_<caldat>.json, B6_match_<caldat>.csv"""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")          # one thread per process, set before numpy is imported
import sys, os, json, datetime, numpy as np, pandas as pd, requests
from astropy.coordinates import SkyCoord
import astropy.units as u
night = sys.argv[1]; W = "work/satellite"; UA = {"User-Agent": "python-requests"}; C = pd.read_csv("%s/B4/ccdmap_%s.csv" % (W, night)); mo = pd.read_csv("%s/B4/moons_%s.csv" % (W, night)); mjd = float(mo.mjd.iloc[0])
ra0 = float((((C.ra + 180.0) % 360.0) - 180.0).mean()) % 360.0; dec0 = float(C.dec.mean()); hw = 1.25; cache = "%s/B6_sbident_%s.json" % (W, night)
from astropy.time import Time
t = Time(mjd, format="mjd", scale="utc"); c0 = SkyCoord(ra0 * u.deg, dec0 * u.deg)
if os.path.exists(cache): j = json.load(open(cache))
else:
    h = c0.ra.hms; d = c0.dec.signed_dms; p = {"mpc-code": "W84", "obs-time": t.strftime("%Y-%m-%d_%H:%M:%S"), "fov-ra-center": "%02d-%02d-%05.2f" % (h.h, h.m, h.s), "fov-dec-center": "%s%02d-%02d-%05.2f" % ("M" if d.sign < 0 else "", d.d, d.m, d.s),
         "fov-ra-hwidth": hw, "fov-dec-hwidth": hw, "two-pass": "true", "suppress-first-pass": "true", "mag-required": "false"}
    r = requests.get("https://ssd-api.jpl.nasa.gov/sb_ident.api", params=p, headers=UA, timeout=(30, 900)); print(r.status_code, r.url[:300])
    if r.status_code != 200: print("sb_ident FAILED: not checked", r.text[:300]); sys.exit(1)
    j = r.json(); j["_query_time_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(); j["_params"] = p; json.dump(j, open(cache, "w"))
import re
def f(s):
    m = re.match(r"^\s*([-+0-9.eE]+)", str(s)); return float(m.group(1)) if m else np.nan
rows = []; rows = []
for o in j.get("data_second_pass") or []:
    c = SkyCoord(o[1], o[2].replace("'", " ").replace('"', ""), unit=(u.hourangle, u.deg)); rows.append(dict(name=o[0], ra=c.ra.deg, dec=c.dec.deg, V=f(o[6]), ra_rate=f(o[7]), dec_rate=f(o[8])))
K = pd.DataFrame(rows, columns=["name", "ra", "dec", "V", "ra_rate", "dec_rate"]); K.to_csv("%s/B6_known_%s.csv" % (W, night), index=False)
nr = (float(mo.ra_rate.median()), float(mo.dec_rate.median())); K["d_rate"] = np.hypot(K.ra_rate - nr[0], K.dec_rate - nr[1])
print("%s: sb_ident for W84 at %s, +-%.2f deg around (%.4f, %.4f): %d known small bodies; %d within 1 arcsec/h of Neptune's rate" % (night, t.isot[:16], hw, ra0, dec0, len(K), (K.d_rate < 1.0).sum()))
print(K[K.d_rate < 1.0].sort_values("d_rate").round(4).to_string(index=False)); K[K.d_rate < 1.0].sort_values("d_rate").to_csv("%s/B6_slow_%s.csv" % (W, night), index=False)
sf = "%s/B5_%s_survivors.csv" % (W, night)
if os.path.exists(sf) and os.path.getsize(sf) > 10:
    S = pd.read_csv(sf); out = []
    for s in S.itertuples():
        d = np.hypot((((K.ra - s.ra + 180.0) % 360.0) - 180.0) * np.cos(np.radians(s.dec)), K.dec - s.dec) * 3600 if len(K) else pd.Series([np.inf]); i = d.idxmin() if len(K) else None
        out.append(dict(ccd=s.ccd, ra=s.ra, dec=s.dec, sn=s.sn, mag=s.mag, known_moon=s.known, nearest_small_body=K.name[i] if i is not None else "", sep_arcsec=float(d[i]) if i is not None else np.nan, V=K.V[i] if i is not None else np.nan))
    pd.DataFrame(out).to_csv("%s/B6_match_%s.csv" % (W, night), index=False); print(pd.DataFrame(out).round(4).to_string(index=False))
