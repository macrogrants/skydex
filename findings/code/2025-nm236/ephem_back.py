"""Geocentric ephemeris of 2025 NM236 back to 2005 with 1-sigma ellipse from clones of the fit.
Usage: ephem_back.py fits/2025_NM236.json out.csv [start_year end_date step_days nclones]"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbfit
from tnolib import core
from astropy.time import Time
f = json.load(open(sys.argv[1])); out = sys.argv[2]
y0 = int(sys.argv[3]) if len(sys.argv) > 3 else 2005
t1 = sys.argv[4] if len(sys.argv) > 4 else "2022-05-01"
step = float(sys.argv[5]) if len(sys.argv) > 5 else 5.0
K = int(sys.argv[6]) if len(sys.argv) > 6 else 100
x = np.array(f["state"]); C = np.array(f["cov"]); jd0 = f["jd0"]
rng = np.random.default_rng(7)
S = np.vstack([x, rng.multivariate_normal(x, C, K)])
ju = np.arange(Time(f"{y0}-01-01").jd, Time(t1).jd, step)
jt = Time(ju, format="jd", scale="utc").tdb.jd
R, _ = core.earth_bary(jt)
ra, dec, d = nbfit.predict(S, jd0, jt, R)
sun, _ = core.sun_bary(jt)
P = nbfit.positions(S[:1], jd0, jt - d[0] / core.C_AUD)[0]
r = np.linalg.norm(P - sun, axis=1); D = d[0]
es = np.linalg.norm(R - sun, axis=1)
ph = np.degrees(np.arccos(np.clip((r**2 + D**2 - es**2) / (2 * r * D), -1, 1)))
V = 13.4 + 5 * np.log10(r * D) + 0.04 * ph
# offsets of clones in tangent plane
dra = ((ra[1:] - ra[0] + np.pi) % (2 * np.pi) - np.pi) * np.cos(dec[0]) / core.ARCSEC
dde = (dec[1:] - dec[0]) / core.ARCSEC
import csv
with open(out, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["jd_utc", "date", "ra", "dec", "r_au", "delta_au", "phase", "V", "smaj_arcsec", "smin_arcsec", "pa_deg", "elong"])
    for i in range(len(ju)):
        c = np.cov(np.vstack([dra[:, i], dde[:, i]])); ev, evec = np.linalg.eigh(c)
        pa = np.degrees(np.arctan2(evec[0, 1], evec[1, 1])) % 180
        el = np.degrees(np.arccos(np.dot(P[i] - R[i], sun[i] - R[i]) / (np.linalg.norm(P[i] - R[i]) * np.linalg.norm(sun[i] - R[i]))))
        w.writerow([f"{ju[i]:.4f}", Time(ju[i], format="jd").iso[:10], f"{np.degrees(ra[0, i]):.6f}", f"{np.degrees(dec[0, i]):.6f}",
                    f"{r[i]:.3f}", f"{D[i]:.3f}", f"{ph[i]:.2f}", f"{V[i]:.2f}", f"{np.sqrt(ev[1]):.2f}", f"{np.sqrt(ev[0]):.2f}", f"{pa:.1f}", f"{el:.1f}"])
print("done", len(ju))
