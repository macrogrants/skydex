"""Apparent motion a Solar System object would have at the position of the program-1020 candidates on 2026-11-01 11:45 UT, for
heliocentric distances 2-200 AU: circular orbits through the line of sight, prograde, with the orbit plane tilted so that it passes
through the position (ecliptic latitude 11 deg) at a set of position angles of the velocity; observer = geocentre (Roman at L2 moves
with the Earth to within 0.3 km/s, which changes the rates by < 2 percent beyond 5 AU).  Also the Sun's AB colours in the Roman bandpasses
(sncosmo bandpasses of cls_fit.py, a 5772 K blackbody and, if available, a solar spectrum) for comparison with reflected sunlight.
usage: c1020_sso.py  -> work/transients2/c1020_t/sso_rates.txt"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, numpy as np
import astropy.units as u
from astropy.time import Time
from astropy.coordinates import SkyCoord, get_body_barycentric_posvel, get_sun, solar_system_ephemeris
L = []; P = lambda s: (L.append(s), print(s))
t = Time("2026-11-01T11:45:00"); ra, dec = 140.951956, 26.979311
sc = SkyCoord(ra * u.deg, dec * u.deg); sun = get_sun(t); el = sc.separation(SkyCoord(sun.ra, sun.dec)).deg
ecl = sc.barycentrictrueecliptic; P("2026-11-01 11:45 UT, RA %.4f Dec %.4f: solar elongation %.1f deg; ecliptic longitude %.1f latitude %.1f deg" % (ra, dec, el, ecl.lon.deg, ecl.lat.deg))
pe, ve = get_body_barycentric_posvel("earth", t); ps, vs = get_body_barycentric_posvel("sun", t)
E = (pe - ps).xyz.to(u.au).value; VE = (ve - vs).xyz.to(u.au / u.day).value          # heliocentric, equatorial frame
n = sc.cartesian.xyz.value                                                           # line of sight
# sky basis: east, north
east = np.array([-np.sin(np.radians(ra)), np.cos(np.radians(ra)), 0.0]); north = np.cross(n, east)
k = 0.01720209895; rows = []
P("heliocentric distance r (AU), geocentric distance (AU), apparent rate (arcsec/h) for the orbit-plane orientation giving the smallest and the largest rate among prograde circular orbits (orbit normal within 60 deg of the ecliptic pole), and the rate for the lowest-inclination orbit:")
eps = np.radians(23.4392911); pole = np.array([0, -np.sin(eps), np.cos(eps)])
for r in (2.5, 5, 10, 15, 20, 30, 40, 50, 70, 100, 200):
    # geocentric distance along n such that |E + d n| = r
    b = E @ n; c = E @ E - r * r; d = -b + np.sqrt(b * b - c); X = E + d * n; xh = X / r; v = k / np.sqrt(r)
    rates = []; incl = []
    for th in np.radians(np.arange(0, 360, 2.0)):
        # velocity direction perpendicular to xh, parametrised by angle th
        a1 = np.cross(pole, xh); a1 /= np.linalg.norm(a1); a2 = np.cross(xh, a1); vd = np.cos(th) * a1 + np.sin(th) * a2; hn = np.cross(xh, vd); inc = np.degrees(np.arccos(np.clip(hn @ pole, -1, 1)))
        if inc > 60: continue
        rel = v * vd - VE; mu = np.array([rel @ east, rel @ north]) / d; rates.append(np.hypot(*mu) * 206265 / 24); incl.append(inc)
    rates = np.array(rates); incl = np.array(incl); i0 = incl.argmin()
    P("  r %6.1f  delta %6.2f  rate min %6.3f  max %6.3f  lowest-inclination (i=%.0f deg) %6.3f arcsec/h" % (r, d, rates.min(), rates.max(), incl[i0], rates[i0])); rows.append((r, rates.min()))
P("any orbit direction (prograde or retrograde), circular speed: smallest apparent rate over all velocity directions perpendicular to the radius vector, and the smallest for any bound orbit (speed up to sqrt(2) x circular, any direction):")
for r in (5, 10, 20, 30, 40, 50, 70, 100, 200, 500, 1000):
    b = E @ n; c = E @ E - r * r; d = -b + np.sqrt(b * b - c); X = E + d * n; xh = X / r; v = k / np.sqrt(r); a1 = np.cross(pole, xh); a1 /= np.linalg.norm(a1); a2 = np.cross(xh, a1); rr = []
    for th in np.radians(np.arange(0, 360, 0.25)):
        rel = v * (np.cos(th) * a1 + np.sin(th) * a2) - VE; rr.append(np.hypot(rel @ east, rel @ north) / d * 206265 / 24)
    refl = np.hypot(VE @ east, VE @ north); mb = max(0.0, refl - np.sqrt(2) * v) / d * 206265 / 24
    P("  r %6.0f  circular, any direction: min %6.3f max %6.3f   bound, any direction: min %6.3f arcsec/h   (Earth reflex alone %6.3f; circular orbital motion alone %6.3f)" % (r, min(rr), max(rr), mb, refl / d * 206265 / 24, v / d * 206265 / 24))
P("(a body on a bound orbit of any eccentricity has a speed below sqrt(2) times the circular one; the reflex motion of the Earth alone gives %.2f arcsec/h at 40 AU and %.2f at 100 AU at this elongation)" % tuple(np.hypot((-VE) @ east, (-VE) @ north) / dd * 206265 / 24 for dd in (40.0, 100.0)))
# Sun colour in the Roman bands
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cls_fit as cf
    def abmag_bb(T, f):
        bnd = cf.band(f); w = np.linspace(bnd.minwave(), bnd.maxwave(), 400); tr = bnd(w); fl = 1 / (w ** 5 * np.expm1(1.43877688e8 / (w * T))); fnu = np.trapz(fl * tr * w, w) / np.trapz(tr / w, w); return -2.5 * np.log10(fnu)
    m = {f: abmag_bb(5772.0, f) for f in ("f062", "f087", "f106", "f129", "f158", "f184")}
    P("5772 K blackbody, AB colours: F062-F087 %+.2f, F062-F106 %+.2f, F062-F129 %+.2f, F062-F158 %+.2f (positive = fainter in F062, i.e. red)" % (m["f062"] - m["f087"], m["f062"] - m["f106"], m["f062"] - m["f129"], m["f062"] - m["f158"]))
    P("(no solar spectrum file was available, so the blackbody stands in for the Sun; standard solar colours V-J = 1.1, V-H = 1.4 Vega, quoted from memory and not verified here, correspond to AB(V)-AB(J) about +0.2 and AB(V)-AB(H) about 0.0, close to the blackbody; distant minor bodies are neutral to red relative to the Sun)")
except Exception as e: P("Sun colour: not computed (%r)" % e)
open("work/transients2/c1020_t/sso_rates.txt", "w").write("\n".join(L) + "\n")
