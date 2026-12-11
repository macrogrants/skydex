"""Could the COSMOS candidates be slow Solar System objects?  (1) Apparent rate on 2026-12-08 03:00 UT at the candidates' position for a
body on a circular heliocentric orbit of radius r = 3-1000 au (prograde, inclinations 0-180 deg scanned by rotating the velocity about
the Sun-object line), seen from the Earth's position and velocity (Roman at L2 differs by 0.01 au and by a few percent at most in velocity);
the minimum and maximum over orbit orientations are compared with the measured 2-sigma limits (work/transients2/cosmos_t/<id>_motion.json).
(2) AB colour F062-F158 of sunlight in the Roman bandpasses, from the CALSPEC solar reference spectrum if it can be fetched (public
STScI archive), otherwise from a 5772 K blackbody (flagged as an approximation).
usage: cos_motion.py  -> work/transients2/cosmos_t/motion_expected.txt, motion_expected.csv"""
import json, os, io, numpy as np, pandas as pd
import astropy.units as u, astropy.constants as const
from astropy.time import Time
from astropy.coordinates import SkyCoord, get_body_barycentric_posvel
W = "work/transients2/cosmos_t/"; L = []; P = lambda s: (L.append(s), print(s))
t = Time("2026-12-08T03:00:00"); pe, ve = get_body_barycentric_posvel("earth", t); ps, vs = get_body_barycentric_posvel("sun", t)
re = (pe - ps).xyz.to_value(u.au); vel_e = (ve - vs).xyz.to_value(u.au / u.d); GM = (const.GM_sun.to_value(u.au ** 3 / u.d ** 2))
rows = []; fine = {}
def rate_range(n, r, step=1.0):
    b = np.dot(re, n); c = np.dot(re, re) - r * r; D = -b + np.sqrt(b * b - c); pos = re + D * n; rh = pos / np.linalg.norm(pos); vc = np.sqrt(GM / r)
    e1 = np.cross(rh, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(rh, e1); ang = np.radians(np.arange(0, 360, step))
    v = vc * (np.cos(ang)[:, None] * e1 + np.sin(ang)[:, None] * e2); rel = v - vel_e; perp = rel - (rel @ n)[:, None] * n; return np.linalg.norm(perp, axis=1).min() / D * 206264.8 / 24
for cid, (ra, dec) in {"C1049_T07": (149.940998, 2.395029), "C1049_T08": (150.264663, 2.394148)}.items():
    n = SkyCoord(ra * u.deg, dec * u.deg).cartesian.xyz.value; el = np.degrees(np.arccos(np.dot(n, -re) / np.linalg.norm(re)))
    P("%s: solar elongation %.1f deg at %s UT" % (cid, el, t.isot[:16]))
    rr = np.concatenate([np.arange(3, 30, 0.02), np.arange(30, 3000, 1.0)]); fine[cid] = (rr, np.array([rate_range(n, r, 0.2) for r in rr]))
    for r in (3, 5, 8, 10, 12, 14, 15, 16, 17, 18, 19, 20, 22, 25, 30, 40, 50, 70, 100, 200, 500, 1000):
        b = np.dot(re, n); c = np.dot(re, re) - r * r; D = -b + np.sqrt(b * b - c); pos = re + D * n; rh = pos / np.linalg.norm(pos); vc = np.sqrt(GM / r)
        e1 = np.cross(rh, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(rh, e1); rates = []
        for ang in np.radians(np.arange(0, 360, 1.0)):
            v = vc * (np.cos(ang) * e1 + np.sin(ang) * e2); rel = v - vel_e; perp = rel - np.dot(rel, n) * n; rate = np.linalg.norm(perp) / D * 206264.8 / 24      # arcsec/h
            h = np.cross(pos, v); inc = np.degrees(np.arccos(h[2] / np.linalg.norm(h)))      # inclination to the equator of the frame (ICRS); converted below
            eps = np.radians(23.4393); pole = np.array([0, -np.sin(eps), np.cos(eps)]); inc = np.degrees(np.arccos(np.dot(h, pole) / np.linalg.norm(h)))
            rates.append((rate, inc))
        rates = np.array(rates); pro = rates[rates[:, 1] < 40]
        rows.append(dict(id=cid, r_au=r, delta_au=D, rate_min=rates[:, 0].min(), inc_at_min=rates[np.argmin(rates[:, 0]), 1], rate_max=rates[:, 0].max(), rate_min_i_lt_40=pro[:, 0].min() if len(pro) else np.nan, rate_max_i_lt_40=pro[:, 0].max() if len(pro) else np.nan, parallax_only=np.linalg.norm(vel_e - np.dot(vel_e, n) * n) / D * 206264.8 / 24))
T = pd.DataFrame(rows); T.to_csv(W + "motion_expected.csv", index=False, float_format="%.4f")
for cid, g in T.groupby("id"):
    m = json.load(open(W + cid + "_motion.json")); lim = m["both"]["lim2"]
    P(""); P("%s: measured 2-sigma limit %.3f arcsec/h (both filters, whole visit). Expected rate (arcsec/h) for circular orbits:" % (cid, lim))
    P(g[["r_au", "delta_au", "rate_min", "inc_at_min", "rate_min_i_lt_40", "rate_max_i_lt_40", "rate_max", "parallax_only"]].round(3).to_string(index=False))
    ok = g[g.rate_min > lim]; ok40 = g[g.rate_min_i_lt_40 > lim]
    P("  heliocentric distances (of those listed) at which EVERY circular orbit moves faster than the limit: %s" % (", ".join("%g" % x for x in ok.r_au) or "none"))
    P("  ... restricted to prograde orbits with inclination < 40 deg: %s" % (", ".join("%g" % x for x in ok40.r_au) or "none"))
    rr, mn = fine[cid]; ok = mn <= lim; edges = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0])); win = ["%.1f-%.1f au" % (rr[a], rr[b - 1]) for a, b in zip(edges[::2], edges[1::2])]
    P("  fine scan (0.02 au steps to 30 au, 1 au steps to 3000 au; orientation steps 0.2 deg): heliocentric distances at which some circular orbit is slower than the limit: %s (the upper end of the last window is the end of the scan)" % (", ".join(win) or "none"))
    P("  distances not excluded (some orientation is slower than the limit): any i: %s ; i < 40 deg: %s" % (", ".join("%g" % x for x in g[g.rate_min <= lim].r_au) or "none", ", ".join("%g" % x for x in g[g.rate_min_i_lt_40 <= lim].r_au) or "none"))
# (2) colour of sunlight
import sncosmo
def abmag(wave, flam, band):
    b = sncosmo.get_bandpass(band); w = np.linspace(b.minwave(), b.maxwave(), 2000); tr = b(w); f = np.interp(w, wave, flam); c = 2.99792458e18
    fnu = np.trapz(f * tr * w, w) / np.trapz(tr * c / w, w); return -2.5 * np.log10(fnu) - 48.6
src = None
try:
    import requests
    from astropy.io import fits
    for name in ("sun_reference_stis_002.fits", "sun_reference_stis_001.fits"):
        r = requests.get("https://archive.stsci.edu/hlsps/reference-atlases/cdbs/current_calspec/" + name, headers={"User-Agent": "python-requests"}, timeout=(20, 120))
        if r.status_code == 200:
            h = fits.open(io.BytesIO(r.content)); d = h[1].data; wave = np.array(d["WAVELENGTH"], float); flam = np.array(d["FLUX"], float); src = "CALSPEC " + name; break
except Exception as e: P("solar spectrum fetch failed: %r" % (e,))
if src is None:
    wave = np.linspace(3000, 30000, 5000); x = 1.4387769e8 / (wave * 5772.0); flam = wave ** -5.0 / (np.exp(x) - 1); src = "5772 K blackbody (approximation; the CALSPEC solar spectrum could not be fetched)"
P(""); P("colour of sunlight, AB, Roman bandpasses (%s):" % src)
m = {b: abmag(wave, flam, b) for b in ("f062", "f087", "f106", "f129", "f158", "f184")}; P("  " + " ".join("%s-F158 %+.3f" % (b.upper(), m[b] - m["f158"]) for b in m if b != "f158"))
for cid in ("C1049_T07", "C1049_T08"):
    g = pd.read_csv(W + cid + "_gained.csv"); col = float(g.gain_ab[0] - g.gain_ab[1]); ce = float(np.hypot(g.gain_ab_err[0], g.gain_ab_err[1])); s = m["f062"] - m["f158"]
    P("  %s: gained-flux colour F062-F158 = %+.2f +- %.2f; sunlight %+.2f; the source is %s than sunlight by %.2f mag (%.1f sigma)" % (cid, col, ce, s, "bluer" if col < s else "redder", abs(col - s), abs(col - s) / ce))
open(W + "motion_expected.txt", "w").write("\n".join(L) + "\n")
# (3) how special are the slow orientations?  Share of velocity directions (uniform in angle about the Sun-object line) slower than the limit
L2 = []
n_ = {"C1049_T07": SkyCoord(149.940998 * u.deg, 2.395029 * u.deg).cartesian.xyz.value, "C1049_T08": SkyCoord(150.264663 * u.deg, 2.394148 * u.deg).cartesian.xyz.value}
for cid in ("C1049_T07", "C1049_T08"):
    lim = json.load(open(W + cid + "_motion.json"))["both"]["lim2"]; n = n_[cid]; out = []
    for r in (9.0, 10.0, 10.5, 10.8, 11.0, 11.5, 12.0, 13.0, 14.0, 100.0, 150.0, 200.0, 300.0, 500.0, 600.0, 1000.0):
        b = np.dot(re, n); c = np.dot(re, re) - r * r; D = -b + np.sqrt(b * b - c); pos = re + D * n; rh = pos / np.linalg.norm(pos); vc = np.sqrt(GM / r)
        e1 = np.cross(rh, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(rh, e1); ang = np.radians(np.arange(0, 360, 0.05))
        v = vc * (np.cos(ang)[:, None] * e1 + np.sin(ang)[:, None] * e2); rel = v - vel_e; rate = np.linalg.norm(rel - (rel @ n)[:, None] * n, axis=1) / D * 206264.8 / 24
        out.append("%g au: %.1f%%" % (r, 100 * (rate < lim).mean()))
    s = "%s: share of circular-orbit orientations slower than the 2-sigma limit %.3f arcsec/h (H for AB 24 in F062 taken as V: at r au, H = 24 - 5 log10(r * delta)): %s" % (cid, lim, "; ".join(out)); print(s); L2.append(s)
for r in (11, 100, 530):
    s = "  absolute magnitude H of a body of apparent magnitude 24.0 at %d au: %.1f" % (r, 24.0 - 5 * np.log10(r * (r - 0.25))); print(s); L2.append(s)
open(W + "motion_expected.txt", "a").write("\n".join(L2) + "\n")
# (4) Roman rate on 2026-12-08 with a free position offset per filter (needed for C1049_T08, whose F158 centroid is pulled towards the
#     neighbouring galaxy): weighted fit of dE, dN = offset(filter) + rate * t; position error 0.106/SN arcsec with a 0.005 arcsec floor
L3 = []
for cid in ("C1049_T07", "C1049_T08"):
    x = pd.read_csv(W + cid + "_exposures.csv"); x = x[(x.epoch == "2026-12-08") & x.use & (x.sn > 4)]; t = (x.mjd.values - x.mjd.mean()) * 24; e = np.maximum(0.106 / x.sn.values, 0.005)
    A = np.vstack([(x.filt == "f062").astype(float), (x.filt == "f158").astype(float), t]).T; w = 1 / e ** 2; cov = np.linalg.inv((A * w[:, None]).T @ A); out = []
    for v in (x.dE.values, x.dN.values):
        p = cov @ ((A * w[:, None]).T @ v); chi = (((v - A @ p) / e) ** 2).sum(); sc = max(1.0, np.sqrt(chi / (len(t) - 3))); out.append((p[2], np.sqrt(cov[2, 2]) * sc))
    tot = np.hypot(out[0][0], out[1][0]); et = np.hypot(out[0][0] * out[0][1], out[1][0] * out[1][1]) / tot; lim = tot + 2 * max(et, min(out[0][1], out[1][1]))
    s = "%s: Roman rate with a free offset per filter, n = %d over %.2f h: east %+.3f +- %.3f, north %+.3f +- %.3f arcsec/h; total %.3f, 2 sigma upper limit %.3f arcsec/h" % (cid, len(t), t.max() - t.min(), out[0][0], out[0][1], out[1][0], out[1][1], tot, lim); print(s); L3.append(s)
    rr, mn = fine[cid]; ok = mn <= lim; edges = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0])); s = "   circular orbits not excluded by that limit: %s" % ", ".join("%.1f-%.1f au" % (rr[a], rr[b - 1]) for a, b in zip(edges[::2], edges[1::2])); print(s); L3.append(s)
open(W + "motion_expected.txt", "a").write("\n".join(L3) + "\n")
