#!/usr/bin/env python3
"""Roman J165559.40+335337.3: an arc-shaped galaxy at z = 1.355 beside a nearer red galaxy.

Reads public data only, by HTTP range requests (no large downloads), and writes every number on the page to results.json:
 1. Cut 7" stamps from the 16 Roman WFI Level-3 coadds of Program 1009 that cover the position (8 bands, 2 visits each).
 2. Fit and remove the front galaxy (two Sersic components, arc masked); measure the arc in each visit and band.
 3. Read the DESI DR1 redshift and spectrum of target 39632961913491693, which lies on the arc; fit the [O II] pair.
 4. Look for the front galaxy's light in the same fibre (template scan; chance level from slid residuals and noise).
 5. Inject the second image a round lens would make, refit, and compare with the data.
 6. Compare the lens strength needed for a second image with the strength expected from the front galaxy's light.
 7. Known-object checks. A source that fails is UNCHECKED, never "no match".
 8. Figures.

Needs numpy, scipy, astropy, lz4, requests, matplotlib, pillow, git.
    python -I reproduce_j165559_335337.py [--skip-known-check]
"""
from __future__ import annotations
import argparse, csv, io, json, math, pathlib, re, struct, subprocess, tempfile, threading, time
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import lz4.block
import numpy as np
import requests
from astropy.cosmology import FlatLambdaCDM
from astropy.io import fits
from numpy.polynomial import legendre
from scipy import ndimage as ni
from scipy.optimize import curve_fit, least_squares

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "assets/roman-j165559-335337"
UA = {"User-Agent": "python-requests"}
S3 = "https://stpubdata.s3.amazonaws.com/roman/public/1009/L3/"
CELL, X0, Y0, HALF = "253p34x44y65", 1422, 2538, 64           # skycell, galaxy pixel, half stamp size
VISITS = {"f062": ("02028", "03036"), "f087": ("02034", "03042"), "f106": ("02029", "03037"), "f129": ("02030", "03038"),
          "f146": ("02033", "03041"), "f158": ("02031", "03039"), "f184": ("02032", "03040"), "f213": ("02027", "03035")}
BANDS = tuple(VISITS)
FWHM_PX = dict(f062=2.4, f087=2.5, f106=2.6, f129=2.8, f146=2.9, f158=3.1, f184=3.4, f213=3.8)   # approximate coadd PSF widths
PIX, UJY = 0.055, 1e12 * (math.radians(0.055 / 3600)) ** 2          # arcsec per pixel; MJy/sr times pixel area, in uJy
DESI = "https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/healpix/sv3/dark/93/9341/"
TARGET = 39632961913491693
SDSS_T = "https://classic.sdss.org/dr7/algorithms/spectemplates/spDR2-0%d.fit"
ZAHID = dict(log_Mb=10.26, log_sigma_b=2.073, alpha1=0.403, alpha2=0.293)     # Zahid et al. 2016, arXiv:1607.04275, Table 1
MIN_SCAN_PX = 400                                                   # the scan must cover every trial redshift
M_SUN_J_AB, ML = 4.54, (0.4, 0.7, 1.0)                              # assumed solar magnitude and mass-to-light range near rest 1.1 um
YY, XX = np.mgrid[:2 * HALF, :2 * HALF].astype(float)
_local = threading.local()


def http(url, timeout_s=60, tries=4, params=None, data=None):
    """GET, or POST when data is given; retries network errors and 429/502/503/504 only."""
    s = _local.__dict__.setdefault("s", requests.Session())
    for i in range(tries):
        last = i == tries - 1
        try:
            r = s.request("POST" if data else "GET", url, headers=UA, params=params, data=data, timeout=timeout_s)
            if r.status_code not in (429, 502, 503, 504) or last:
                r.raise_for_status()
                return r
        except (requests.ConnectionError, requests.Timeout):
            if last:
                raise
        time.sleep(4 * (i + 1))


def get_range(url, a, b):
    for i in range(4):
        try:
            r = _local.__dict__.setdefault("s", requests.Session()).get(url, headers={**UA, "Range": f"bytes={a}-{b - 1}"}, timeout=60)
            r.raise_for_status()
            if r.status_code != 206 or len(r.content) != b - a:
                raise requests.ConnectionError(f"range read gave status {r.status_code}, {len(r.content)} of {b - a} bytes")
            return r.content
        except (requests.ConnectionError, requests.Timeout):
            if i == 3:
                raise
            time.sleep(2 * (i + 1))


# ---------------------------------------------------------------- 1. Roman stamps
def stamp(job):
    """One visit: 128 x 128 px stamp (MJy/sr, sky removed), sky noise per pixel, pixel-to-sky function."""
    band, visit = job
    url = f"{S3}r01009_p_v{visit}001{'009' if visit[:2] == '02' else '003'}001_{CELL}_{band}_coadd.asdf"
    for n in (400_000, 3_000_000):
        h = get_range(url, 0, n); e = h.find(b"\n...\n"); q = h.find(b"\xd3BLK", e)
        if e > 0 and q > 0:
            break
    else:
        raise ValueError(f"{url}: header too long")
    txt = h[:e].decode("utf8", "replace")
    m = re.search(r"(?m)^  data: !core/ndarray\S*\n    source: (\d+)\n    datatype: float32\n    byteorder: little\n    shape: \[5000, 5000\]", txt)
    if not m:
        raise ValueError(f"{url}: unexpected file layout")
    if int(m[1]):                                                     # small blocks come first: use the block index at the end of the file
        size = int(requests.head(url, headers=UA, timeout=60).headers["content-length"]); tail = get_range(url, size - 60_000, size); ix = [int(v) for v in re.findall(rb"(?m)^- (\d+)", tail[tail.rindex(b"#ASDF BLOCK INDEX"):])]
        if ix[0] != q:
            raise ValueError(f"{url}: block index does not match the header")
        q = ix[int(m[1])]
    hd = get_range(url, q, q + 60); hs, = struct.unpack(">H", hd[4:6]); _, comp, _, used, size = struct.unpack(">I4sQQQ", hd[6:38])
    if comp != b"lz4\0" or size != 10 ** 8:
        raise ValueError(f"{url}: unexpected data block")
    lo, hi = (Y0 - HALF) * 20000, (Y0 + HALF) * 20000; pos, end, off, first, buf = q + 6 + hs, q + 6 + hs + used, 0, None, []
    while pos < end and off < hi:                                     # walk the compressed chunks; fetch only those with our rows
        c = get_range(url, pos, pos + 8); n, raw = struct.unpack(">I", c[:4])[0], struct.unpack("<I", c[4:])[0]
        if off + raw > lo:
            first = off if first is None else first; buf.append(lz4.block.decompress(get_range(url, pos + 4, pos + 4 + n)))
        off += raw; pos += 4 + n
    d = np.frombuffer(b"".join(buf), "<f4"); x = d[np.isfinite(d) & (d != 0)][::7]
    for _ in range(6):
        med = np.median(x); s = 1.4826 * np.median(np.abs(x - med)); x = x[np.abs(x - med) < 3 * s]
    out = np.stack([d[(Y0 - HALF + r) * 5000 + X0 - HALF - first // 4:][:2 * HALF] for r in range(2 * HALF)]).astype(float)
    if not np.isfinite(out).all() or (out == 0).any():
        raise ValueError(f"{url}: blank pixels in the stamp")
    out -= med; edge = np.r_[out[:14].ravel(), out[-14:].ravel()]
    return band, visit, out - np.median(edge), float(s), txt


def pixel_to_sky(txt):
    t = txt[txt.index("\n    wcsinfo:\n"):][:1500]; f = lambda k: float(re.search(rf"\n      {k}: (\S+)", t)[1])
    r = [float(v) for v in re.search(r"rotation_matrix:\s+- \[([^,\]]+),\s*([^\]]+)\]\s+- \[([^,\]]+),\s*([^\]]+)\]", t).groups()]
    a0, d0, s = (math.radians(f(k)) for k in ("ra_ref", "dec_ref", "pixel_scale_ref"))

    def sky(x, y):                                                    # stamp pixels to degrees
        p, q = (x + X0 - HALF - f("x_ref")) * s, (y + Y0 - HALF - f("y_ref")) * s; u, v = r[0] * p + r[1] * q, r[2] * p + r[3] * q
        den = math.cos(d0) - v * math.sin(d0)
        return math.degrees(a0 + math.atan2(u, den)) % 360, math.degrees(math.atan2(math.sin(d0) + v * math.cos(d0), math.hypot(u, den)))
    return sky


def offset(ra, dec, ra0, dec0):
    """East and north offset in arcsec."""
    return ((ra - ra0 + 180) % 360 - 180) * math.cos(math.radians(dec0)) * 3600, (dec - dec0) * 3600


# ---------------------------------------------------------------- 2. front galaxy and arc
class Geo:
    """Pixel geometry around the galaxy centre; the arc direction comes from the DESI target position."""
    def __init__(g, cx, cy, arc_x, arc_y):
        g.cx, g.cy = cx, cy; g.r = np.hypot(XX - cx, YY - cy) * PIX; g.pa = math.degrees(math.atan2(arc_y - cy, arc_x - cx))
        g.dphi = (np.degrees(np.arctan2(YY - cy, XX - cx)) - g.pa + 180) % 360 - 180
        g.fitmask = ~((np.abs(g.dphi) < 62) & (g.r > .75) & (g.r < 2.6)) & (g.r < 3.4); g.arc = (np.abs(g.dphi) < 50) & (g.r > 1.1) & (g.r < 2.2)


def sersic(p):
    a, re_, n, q, th, x0, y0 = p; c, s = math.cos(th), math.sin(th); u, v = (XX - x0) * c + (YY - y0) * s, -(XX - x0) * s + (YY - y0) * c
    return a * np.exp(-(1.9992 * n - .3271) * ((np.sqrt(q * u * u + v * v / q + .15) / re_) ** (1 / n) - 1))


def galaxy(img, s, fwhm, g):
    """Two Sersic components with one centre, smoothed to the image width; the arc is masked."""
    mod = lambda p: ni.gaussian_filter(sersic(p[:7]) + sersic(np.r_[p[7:12], p[5:7]]), fwhm / 2.355)
    f = lambda p: (mod(p) - img)[g.fitmask] / np.sqrt(s ** 2 + (.03 * img[g.fitmask].clip(0)) ** 2); best = None
    for n1, n2, r1, r2 in ((3, 1, 8, 16), (1.5, 1, 4, 14), (4, 1, 14, 22)):
        x0 = np.r_[img[64, 64] / 6, r1, n1, .6, .9, g.cx, g.cy, img[64, 64] / 20, r2, n2, .6, .9]
        r = least_squares(f, x0, bounds=(np.r_[0, .7, .5, .2, -4, g.cx - 2, g.cy - 2, 0, 3, .4, .2, -4], np.r_[1e3, 60, 8, 1, 4, g.cx + 2, g.cy + 2, 1e3, 90, 6, 1, 4]), max_nfev=60)
        best = r if best is None or r.cost < best.cost else best
    return mod(best.x), 2 * best.cost / g.fitmask.sum()


def mag(ujy): return 23.9 - 2.5 * math.log10(ujy)


def measure_band(a):
    band, stamps, g = a; img = np.mean([v for _, v, _ in stamps], 0); far = img[g.r > 2.9]; s = 1.4826 * float(np.median(np.abs(far - np.median(far))))
    mod, chi2 = galaxy(img, s, FWHM_PX[band], g); res = img - mod; mirror = (np.abs(np.abs(g.dphi) - 180) < 50) & (g.r > 1.1) & (g.r < 2.2); core = g.r < .25
    k = 4; q = np.where(g.r > 2.7, res, np.nan)[:128 // k * k, :128 // k * k].reshape(128 // k, k, 128 // k, k).sum((1, 3)); err = 1.4826 * float(np.nanmedian(np.abs(q - np.nanmedian(q)))) * math.sqrt(g.arc.sum() / k ** 2)   # noise from 4 x 4 px blocks
    fl = lambda x, m: float(x[m].sum()) * UJY
    return band, dict(arc_uJy=fl(res, g.arc), arc_err_uJy=err * UJY, arc_AB=mag(fl(res, g.arc)), arc_uJy_by_visit={v: fl(d - mod, g.arc) for v, d, _ in stamps},
                      galaxy_total_AB=mag(fl(mod, g.r < 99)), galaxy_core_uJy=fl(img, core), galaxy_mirror_uJy=fl(img, mirror), galaxy_fit_chi2=chi2, noise=s), img, mod


def arc_shape(img, g):
    """Ridge of the arc in (tangential, radial) coordinates: length, distance and bending."""
    a = math.radians(g.pa); d, e = (XX - g.cx) * PIX, (YY - g.cy) * PIX; rad, tan = d * math.cos(a) + e * math.sin(a), -d * math.sin(a) + e * math.cos(a); T, Y, E = [], [], []
    for t in np.arange(-1.2, 1.21, .11):
        m = (np.abs(tan - t) < .055) & (rad > .4) & (rad < 2.4); w = ni.gaussian_filter(img, 1)[m]; x = rad[m]; bins = np.arange(.4, 2.41, .11); p = np.array([w[(x >= b) & (x < b + .11)].mean() for b in bins[:-1]]); c = bins[:-1] + .055
        n = float(np.std(ni.gaussian_filter(img, 1)[g.r > 2.9])); j = int(p.argmax())
        if p[j] < 4 * n or not 1 < j < len(p) - 2:
            continue
        k = slice(j - 2, j + 3); u = p[k].clip(0); T.append(t); Y.append(float((u * c[k]).sum() / u.sum())); E.append(max(.02, .11 * n / p[j]))
    T, Y, E = map(np.array, (T, Y, E)); co, cv = np.polyfit(T, Y, 2, w=1 / E, cov="unscaled"); x2 = float((((Y - np.polyval(co, T)) / E) ** 2).sum()) / max(1, len(T) - 3); sg = math.sqrt(cv[0, 0] * max(1, x2))
    return dict(ridge_t=T.tolist(), ridge_r=Y.tolist(), ridge_err=E.tolist(), length_arcsec=float(np.ptp(T)), distance_arcsec=float(np.polyval(co, 0)), bend_per_arcsec=float(-2 * co[0]), bend_err=2 * sg, bend_if_centred_on_galaxy=1 / float(np.polyval(co, 0)), chi2_per_dof=x2)


# ---------------------------------------------------------------- 3 and 4. DESI
def desi():
    b = http(DESI + "redrock-sv3-dark-9341.fits", 120).content; h = fits.open(io.BytesIO(b)); z = h["REDSHIFTS"].data; f = h["FIBERMAP"].data; i, j = int(np.where(z["TARGETID"] == TARGET)[0][0]), int(np.where(f["TARGETID"] == TARGET)[0][0])
    row = dict(z=float(z["Z"][i]), z_err=float(z["ZERR"][i]), zwarn=int(z["ZWARN"][i]), delta_chi2=float(z["DELTACHI2"][i]), spectype=str(z["SPECTYPE"][i]), ra=float(f["TARGET_RA"][j]), dec=float(f["TARGET_DEC"][j]),
               exposure_s=float(f["COADD_EXPTIME"][j]), secondary_target_bits=int(f["SV3_SCND_TARGET"][j]), sv3_desi_target=int(f["SV3_DESI_TARGET"][j]))
    url = DESI + "coadd-sv3-dark-9341.fits"; size = int(requests.head(url, headers=UA, timeout=60).headers["content-length"]); pos, H = 0, {}
    while pos < size:
        b = get_range(url, pos, min(size, pos + 86400)); k = 0
        while not any(b[k:k + 2880][c:c + 8] == b"END     " for c in range(0, 2880, 80)): k += 2880
        k += 2880; hd = fits.Header.fromstring(b[:k].decode("ascii")); n = abs(hd["BITPIX"]) // 8 * math.prod(hd[f"NAXIS{q + 1}"] for q in range(hd["NAXIS"])) if hd["NAXIS"] else 0
        n += hd.get("PCOUNT", 0) if hd.get("XTENSION", "").strip() == "BINTABLE" else 0; H[hd.get("EXTNAME", "PRIMARY")] = (hd, pos + k); pos += k + (n + 2879) // 2880 * 2880
    hd, o = H["FIBERMAP"]; n = hd["NAXIS1"] * hd["NAXIS2"] + hd.get("PCOUNT", 0); ids = fits.open(io.BytesIO(fits.PrimaryHDU().header.tostring().encode() + hd.tostring().encode() + get_range(url, o, o + n) + b"\0" * (-n % 2880)))[1].data["TARGETID"]; i = int(np.where(ids == TARGET)[0][0]); S = {}
    for a in "BRZ":
        v = []
        for w in ("WAVELENGTH", "FLUX", "IVAR", "MASK"):
            hd, o = H[f"{a}_{w}"]; dt = {-64: ">f8", -32: ">f4", 32: ">i4"}[hd["BITPIX"]]; m = hd["NAXIS1"] * np.dtype(dt).itemsize; q = 0 if w == "WAVELENGTH" else i; v.append(np.frombuffer(get_range(url, o + q * m, o + q * m + m), dt).astype(float))
        S[a] = (v[0], v[1], np.where(v[3] == 0, v[2], 0))
    return row, S


def oii(S, z):
    w, f, v = S["Z"]; m = (np.abs(w - 3728.5 * (1 + z)) < 45) & (v > 0); e = v[m] ** -.5; G = lambda x, c, s: np.exp(-.5 * ((x - c) / s) ** 2)
    two = lambda x, c, s, a, b, k: c + a * G(x, 3727.09 * k, s) + b * G(x, 3729.88 * k, s); one = lambda x, c, s, a, k: c + a * G(x, 3728.5 * k, s)
    p, C = curve_fit(two, w[m], f[m], [.3, 1.8, 5, 6, 1 + z], e); q, _ = curve_fit(one, w[m], f[m], [.3, 3, 7, 1 + z], e); X = lambda g, u: float((((f[m] - g(w[m], *u)) / e) ** 2).sum()); out = dict(z=p[4] - 1, z_err=C[4, 4] ** .5, peak_sn_3727=p[2] / C[2, 2] ** .5, peak_sn_3730=p[3] / C[3, 3] ** .5, chi2_pair=X(two, p), chi2_single_line=X(one, q), n_pixels=int(m.sum()))
    for nm, l, a in (("NeIII_3869", 3869.86, "Z"), ("MgII_2796", 2796.35, "R"), ("MgII_2803", 2803.53, "R")):
        x, y, iv = S[a]; c = l * (1 + z); k = (np.abs(x - c) < 4) & (iv > 0); s = (np.abs(x - c) > 12) & (np.abs(x - c) < 60) & (iv > 0); b = np.average(y[s], weights=iv[s]); out[nm + "_sn"] = ((y[k] - b) * iv[k]).sum() / iv[k].sum() ** .5
    return {k: float(v) if not isinstance(v, int) else v for k, v in out.items()}, dict(w=w[m].tolist(), f=f[m].tolist(), e=e.tolist(), model=two(w[m], *p).tolist())


class Front:
    """Chi2 gain of a galaxy template over a polynomial alone, against redshift, with the arc's own features masked."""
    def __init__(s, S, zs):
        W, F, V = [], [], []
        for a in "BRZ":
            w, f, v = S[a]; n = len(w) // 3 * 3; v3 = v[:n].reshape(-1, 3).sum(1); W.append(w[:n].reshape(-1, 3).mean(1)); V.append(v3); F.append((f[:n] * v[:n]).reshape(-1, 3).sum(1) / np.maximum(v3, 1e-30))
        s.W, s.F, s.V = map(np.concatenate, (W, F, V)); g = (s.V > 0) & (s.W > 3750) & (s.W < 9300)
        for l in (3727.1, 3729.9, 3869.9, 3889.7, 2796.35, 2803.53, 2852.96, 2600.17, 2586.65, 2382.76, 2374.46, 2344.21, 1909, 2326): g &= np.abs(s.W - l * (1 + zs)) > (18 if l < 3000 else 14)
        for a, b in ((6864, 6950), (7590, 7710), (5570, 5585), (5885, 5900), (8930, 9250)): g &= ~((s.W > a) & (s.W < b))       # air and sky lines
        s.good = g; s.x = (s.W - 6750) / 3000

    def scan(s, F, zz, tw, tf, order=14):
        out = np.zeros(len(zz)); P = legendre.legvander(s.x, order)
        for i, z in enumerate(zz):
            m = s.good & (s.W > tw[0] * (1 + z)) & (s.W < tw[-1] * (1 + z))
            if m.sum() < MIN_SCAN_PX: raise RuntimeError(f"only {m.sum()} usable pixels at z = {z:.3f}")
            r = s.V[m] ** .5; t = np.interp(s.W[m] / (1 + z), tw, tf); t = t / t.mean() * r; B = P[m] * r[:, None]; y = F[m] * r; Q = np.linalg.qr(B)[0]; y -= Q @ (Q.T @ y); t -= Q @ (Q.T @ t); c = (t @ y) / (t @ t); gain = c * (t @ y)
            out[i] = gain / ((y @ y - gain) / m.sum()) if c > 0 else 0
        return out


def chance(a):
    fr, tw, tf, zz, seed = a; r = np.random.default_rng(seed); m = fr.good; s = fr.V[m] ** .5; P = legendre.legvander(fr.x, 14); base = P @ np.linalg.lstsq(P[m] * s[:, None], fr.F[m] * s, rcond=None)[0]; u = (fr.F - base) * fr.V ** .5 * m
    n = np.roll(u, int(r.integers(150, len(u) - 150))) if seed % 2 else r.normal(size=len(u)) * u[m].std(); return float(fr.scan(base + np.where(fr.V > 0, n / np.maximum(fr.V, 1e-9) ** .5, 0), zz, tw, tf).max())


# ---------------------------------------------------------------- 5. second image
def blob(r, frac, phi, flux, d_arc, g, fwhm):
    a = math.radians(g.pa + phi); d, e = XX - g.cx - r / PIX * math.cos(a), YY - g.cy - r / PIX * math.sin(a); t, q = -d * math.sin(a) + e * math.cos(a), d * math.cos(a) + e * math.sin(a); s = fwhm / 2.355
    k = np.exp(-.5 * (q ** 2 / (s * s + 1.5 ** 2) + t ** 2 / (s * s + (9 * r / d_arc) ** 2))); return flux * frac * k / k.sum(), k > .3


def second(a):
    """Matched flux at radius r and direction phi, as a fraction of the arc, after refitting the galaxy."""
    img, s, fwhm, g, flux, d_arc, r, phi, inj = a
    if inj: img = img + blob(r, r / d_arc, phi, flux, d_arc, g, fwhm)[0]
    res = img - galaxy(img, s, fwhm, g)[0]; T, m = blob(r, 1, phi, flux, d_arc, g, fwhm); return float((res * T * m).sum() / (T * T * m).sum())


# ---------------------------------------------------------------- 7. known-object checks
def known(ra, dec):
    out = {}; sep = lambda a, d: math.hypot(*offset(float(a), float(d), ra, dec)); csvd = lambda t: list(csv.DictReader(io.StringIO(t)))

    def near(rows, a, d, name, least, rad=60):
        if len(rows) < least: raise RuntimeError(f"only {len(rows)} rows")
        h = sorted((round(sep(x[a], x[d]), 1), str(x[name])) for x in rows if x[a] not in ("", None)); return dict(rows=len(rows), within_60as=[v for v in h if v[0] <= rad], nearest=h[0])

    def tap(url, q):
        t = http(url, 60, 2, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q)).text
        if t.lstrip().startswith("<"): raise RuntimeError("TAP error: " + re.sub(r"\s+", " ", t)[:160])
        return csvd(t)

    def zen(rec, end):
        f = next(x for x in http(f"https://zenodo.org/api/records/{rec}").json()["files"] if x["key"].endswith(end)); return http(f["links"]["self"], 120).content

    def simbad(host):
        def f():
            q = "SELECT main_id, otype, ra, dec FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%s,%s,%s))"
            if not tap(host, q % (187.70593, 12.39112, .001)): raise RuntimeError("control object M87 not returned")
            return dict(within_60as=[(round(sep(x["ra"], x["dec"]), 1), x["main_id"], x["otype"]) for x in tap(host, q % (ra, dec, 60 / 3600))])
        return f

    def ned():
        x = tap("https://ned.ipac.caltech.edu/tap/sync", f"SELECT prefname, prefphytype, ra, dec, z FROM NEDTAP.objdir WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{60 / 3600}))=1")
        if not x: raise RuntimeError("no rows, not even the front galaxy")
        s = sorted((round(sep(r["ra"], r["dec"]), 1), r["prefname"], r["prefphytype"], r["z"]) for r in x); return dict(n_60as=len(s), within_5as=[v for v in s if v[0] < 5], lens_types=[v for v in s if "lens" in (v[2] or "").lower()])

    def vizier():
        def one(cat, a, d):
            t = http("https://vizier.cds.unistra.fr/viz-bin/asu-tsv", 60, 2, params={"-source": cat, "-c": f"{a} {d}", "-c.rs": "60", "-out.add": "_r"}).text
            if "#INFO\tError=" in t or "#RESOURCE" not in t[:6000]: raise RuntimeError(f"{cat}: error reply")
            return sum(1 for l in t.splitlines() if re.match(r"\s*[\d.]+\t", l))
        if one("J/ApJ/682/964", 146.73617, 10.11461) < 1: raise RuntimeError("control lens J0946+1006 not returned")
        return dict(rows_60as={c: one(c, ra, dec) for c in ("J/ApJ/682/964", "J/ApJ/894/78", "J/ApJ/909/27", "J/A+A/666/A1", "V/154")})

    def rivals():
        import gzip, tarfile
        b = http("https://arxiv.org/e-print/2612.33956", 120).content; t = ""
        for m in (tf := tarfile.open(fileobj=io.BytesIO(b))).getmembers():
            if m.isfile() and m.name.endswith((".tex", ".txt", ".csv", ".dat")): t += tf.extractfile(m).read().decode("utf8", "replace")
        N = {(m[1], m[2], m[3], m[4], m[5], m[6], m[7]) for m in re.finditer(r"J(\d\d)(\d\d)(\d\d\.\d+)\D{0,6}?([+-])\D{0,3}?(\d\d)(\d\d)(\d\d\.?\d*)", t)}
        P = [(15 * (int(a) + int(b_) / 60 + float(c) / 3600), (-1 if s == "-" else 1) * (int(d) + int(e) / 60 + float(f) / 3600)) for a, b_, c, s, d, e, f in N]
        if not any(math.hypot(*offset(a, d, 316.3086, -7.3386)) < 2 for a, d in P): raise RuntimeError(f"known listed object not found among {len(P)} positions")
        return dict(positions_in_paper=len(P), nearest_arcsec=round(min(sep(a, d) for a, d in P), 1), note="grade A table only; the grade B and C positions are not in the e-print", names_program_1009=bool(re.search(r"\b1009\b", t)))

    def fibre():
        t = fits.open(io.BytesIO(zen(20616755, ".fits")))[1].data; return near([dict(a=a, d=d, n=n) for a, d, n in zip(t["TARGET_RA"], t["TARGET_DEC"], t["DESINAME"])], "a", "d", "n", 4000)

    def pairwise():
        L = zen(17153224, ".mrt").decode("utf8", "replace").splitlines(); i = max(k for k, l in enumerate(L) if l.startswith("-----")); return near([dict(n=l[:21].strip(), a=l[22:31], d=l[32:41]) for l in L[i + 1:] if l.strip()], "a", "d", "n", 2000)

    def arxiv():
        ns = {"a": "http://www.w3.org/2005/Atom", "o": "http://a9.com/-/spec/opensearch/1.1/"}

        def q(**p):
            r = ET.fromstring(http("https://export.arxiv.org/api/query", 60, 4, params=dict(max_results=200, sortBy="submittedDate", sortOrder="descending", **p)).content); time.sleep(3)
            return int(r.find("o:totalResults", ns).text), [(e.find("a:id", ns).text.split("/")[-1], e.find("a:published", ns).text[:10], re.sub(r"\s+", " ", e.find("a:title", ns).text), e.find("a:summary", ns).text) for e in r.findall("a:entry", ns)]
        if "strong" not in q(id_list="2612.29317")[1][0][2].lower(): raise RuntimeError("known paper not parsed")
        n, E = q(search_query="all:Roman AND all:lens"); by = {t: q(search_query=t)[0] for t in ('all:"J1655+3353"', 'all:"J165559"', 'all:"DESI-253.9"')}
        return dict(roman_lens_papers=n, read=len(E), newest=[e[:3] for e in E[:3]], mention_this_object=[e[0] for e in E if re.search(r"J?1655\d\d|253\.99", e[2] + e[3])], by_name=by)

    def skydex():
        with tempfile.TemporaryDirectory() as d:
            g = lambda *a, t=300: subprocess.run(["git", *a], check=True, timeout=t, capture_output=True, text=True).stdout
            g("clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "--sparse", "https://github.com/macrogrants/skydex.git", d + "/s"); g("-C", d + "/s", "sparse-checkout", "set", "--no-cone", "/findings/*.md"); g("-C", d + "/s", "checkout", "-q")
            F = sorted(pathlib.Path(d, "s/findings").glob("*.md")); T = {p.name: p.read_text(errors="replace") for p in F}; sha = g("-C", d + "/s", "rev-parse", "HEAD").strip()
        if len(T) < 500: raise RuntimeError(f"only {len(T)} findings")
        return dict(commit=sha[:8], **scan_text(T))

    def scan_text(T):
        h = set()
        for n, t in T.items():
            for m in re.finditer(r"(25[34]\.\d{2,})\D{1,40}?(3[34]\.\d{2,})", t):
                if sep(m[1], m[2]) < 60: h.add(n)
            if re.search(r"J165559|J1655\+3353|39632961913491693", t): h.add(n)
        return dict(files=len(T), within_60as_or_named=sorted(h))

    def prs():
        P = http("https://api.github.com/repos/macrogrants/skydex/pulls", params=dict(state="open", per_page=100)).json()
        if len(P) == 100: raise RuntimeError("100 or more open PRs: read more pages")
        T = {}
        for p in P:
            F = http(f"https://api.github.com/repos/macrogrants/skydex/pulls/{p['number']}/files", params=dict(per_page=100)).json(); T[f"PR {p['number']}"] = "\n".join(f.get("patch") or "" for f in F)
        return dict(open_prs=len(P), **scan_text(T))
    jobs = {"SIMBAD (CDS)": simbad("https://simbad.cds.unistra.fr/simbad/sim-tap/sync"), "SIMBAD (CfA mirror)": simbad("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"), "NED": ned, "VizieR lens catalogues": vizier,
            "lenscat": lambda: near(csvd(http("https://raw.githubusercontent.com/lenscat/lenscat/main/lenscat/data/catalog.csv").text), "RA [deg]", "DEC [deg]", "name", 30000),
            "Lines et al. 2026": lambda: near(csvd(zen(25235257, "roman_lens_candidates.csv").decode()), "ra", "dec", "name", 500), "Nagam & Kelly 2026": rivals, "DESI single-fibre lenses": fibre, "DESI pairwise lenses": pairwise,
            "UNIONS and Euclid lenses": lambda: near(csvd(zen(20601415, ".csv").decode()), "ra", "dec", "sys_name", 1000), "arXiv": arxiv, "Skydex main": skydex, "Skydex open PRs": prs}

    def run(kv):
        try: return kv[0], dict(status="OK", **kv[1]())
        except Exception as e: return kv[0], dict(status="UNCHECKED", error=f"{type(e).__name__}: " + re.sub(r"( for url)?:? ?https?://\S+", "", str(e))[:90].split(" (read")[0])      # noqa: BLE001
    with ThreadPoolExecutor(5) as ex: out = dict(ex.map(run, jobs.items()))
    return out


def photoz(ra, dec):
    q = f"SELECT p.ra,p.dec,p.modelMag_r,z.z,z.zErr FROM PhotoObj p JOIN Photoz z ON z.objid=p.objid WHERE p.ra BETWEEN {ra - .0006} AND {ra + .0006} AND p.dec BETWEEN {dec - .0005} AND {dec + .0005}"
    s = list(csv.DictReader(io.StringIO(http("https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch", params=dict(cmd=q, format="csv")).text.split("\n", 1)[1])))
    if len(s) != 1: raise RuntimeError(f"{len(s)} SDSS matches")
    q = f"SELECT t.ra,t.dec,t.mag_r,p.z_phot_median,p.z_phot_l68,p.z_phot_u68 FROM ls_dr9.tractor AS t JOIN ls_dr9.photo_z AS p ON t.ls_id=p.ls_id WHERE t.ra BETWEEN {ra - .0004} AND {ra + .0004} AND t.dec BETWEEN {dec - .0003} AND {dec + .0003}"
    out = dict(sdss=dict(z=float(s[0]["z"]), err=float(s[0]["zErr"]), r_mag=float(s[0]["modelMag_r"])))
    for i in range(5):                                                # this service often reports a full connection pool
        t = http("https://datalab.noirlab.edu/tap/sync", 60, 2, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q)).text
        if not t.lstrip().startswith("<"): break
        time.sleep(8)
    else: return {**out, "legacy_surveys_dr9": "UNCHECKED: service error"}
    r = list(csv.DictReader(io.StringIO(t)))
    if len(r) != 1: raise RuntimeError(f"{len(r)} Legacy Surveys matches")
    return {**out, "legacy_surveys_dr9": dict(z=float(r[0]["z_phot_median"]), lo=float(r[0]["z_phot_l68"]), hi=float(r[0]["z_phot_u68"]))}


# ---------------------------------------------------------------- 8. figures
def figures(im, mod, g, R, oplot, curve, fibre_xy, sky):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from PIL import Image
    ASSETS.mkdir(parents=True, exist_ok=True); a, b = sky(g.cx, g.cy); J = np.array([offset(*sky(g.cx + 1, g.cy), a, b), offset(*sky(g.cx, g.cy + 1), a, b)]).T
    if not (J[0, 0] > .05 and J[1, 1] > .05): raise RuntimeError("unexpected image orientation")
    s = slice(10, 118); e = lambda c, k: (c - (k - .5)) * PIX; ext = (e(117, g.cx) + .055, e(10, g.cx), e(10, g.cy), e(117, g.cy) + .055)      # flipped so north is up and east is left (field rotation under 1 degree)

    def save(fig, name):
        t = io.BytesIO(); fig.savefig(t, dpi=100, format="png", facecolor=fig.get_facecolor()); plt.close(fig); q = 88
        while True:
            Image.open(t).convert("RGB").save(ASSETS / name, quality=q)
            if (ASSETS / name).stat().st_size < 150_000: break
            q -= 8
    r_, g_, b_ = im["f158"], im["f106"] * 1.2, (im["f062"] * 2 + im["f087"] * 1.5) / 2; I = (r_ + g_ + b_) / 3; k = np.arcsinh(8 * I.clip(0) / 1.2) / math.asinh(64) / np.maximum(I, 1e-6); rgb = np.dstack([r_ * k, g_ * k, b_ * k]).clip(0, 1)[s, s]
    flip = lambda x: x[::-1, ::-1]; ext = (ext[0], ext[1], ext[2], ext[3])

    def deco(ax, bar=True):
        ax.set_xlim(2.9, -2.9); ax.set_ylim(-2.9, 2.9); ax.set_xticks([]); ax.set_yticks([])
        if bar:
            ax.plot([2.6, 1.6], [-2.6, -2.6], color="w", lw=3, solid_capstyle="butt"); ax.text(2.1, -2.5, '1"', color="w", ha="center", va="bottom", fontsize=13)
            for dx, dy, t in ((0, .6, "N"), (.6, 0, "E")): ax.annotate("", (-2.3 + dx, -2.6 + dy), (-2.3, -2.6), arrowprops=dict(arrowstyle="-|>", color="w", lw=1.8)); ax.text(-2.3 + dx * 1.35, -2.6 + dy * 1.35, t, color="w", ha="center", va="center", fontsize=13)
    show = lambda ax, x, **kw: ax.imshow(flip(x), extent=ext, origin="upper", interpolation="nearest", **kw)
    fig = plt.figure(figsize=(5.4, 5.4)); ax = fig.add_axes((0, 0, 1, 1)); show(ax, rgb); deco(ax); save(fig, "roman_rgb.webp")
    fig, ax = plt.subplots(1, 3, figsize=(13.5, 4.9)); show(ax[0], rgb); show(ax[1], (im["f158"] - mod["f158"])[s, s], cmap="gray", vmin=-.12, vmax=.5); show(ax[2], (im["f106"] - mod["f106"])[s, s], cmap="gray", vmin=-.15, vmax=.5)
    for x, t in zip(ax, ("Colour (F158, F106, F062+F087)", "F158, front galaxy removed", "F106, front galaxy removed")): x.set_title(t); deco(x)
    ax[0].add_patch(plt.Circle(fibre_xy, .75, fill=False, color="cyan", lw=2)); ax[0].text(fibre_xy[0], fibre_xy[1] - .82, "DESI fibre", color="cyan", ha="center", va="top", fontsize=11); fig.tight_layout(); save(fig, "arc_and_fibre.webp")
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6)); ax[0].step(oplot["w"], oplot["f"], where="mid", color="k", lw=1.2, label="DESI spectrum on the arc"); ax[0].plot(oplot["w"], oplot["model"], color="tab:red", label=f"[O II] pair at z = {R['desi_oii_fit']['z']:.4f}"); ax[0].fill_between(oplot["w"], 0, oplot["e"], color="0.8", label="1-sigma noise"); ax[0].set(xlabel="Observed wavelength (angstrom)", ylabel="Flux (1e-17 erg/s/cm2/A)", title="Arc: oxygen line pair", ylim=(-.8, 3.9)); ax[0].legend(loc="upper left", fontsize=9)
    ax[1].plot(*curve, color="k", lw=.8); ax[1].axhline(R["front_galaxy_z"]["chance_95pc"], color="0.5", ls=":", label="exceeded by 5% of chance tests"); ax[1].axvspan(R["photo_z"]["sdss"]["z"] - R["photo_z"]["sdss"]["err"], R["photo_z"]["sdss"]["z"] + R["photo_z"]["sdss"]["err"], color="tab:orange", alpha=.25, label="SDSS photometric redshift, 1 sigma"); ax[1].set(xlabel="Trial redshift of the front galaxy", ylabel="Chi-square gain", title="Front-galaxy light in the same fibre (tentative)"); ax[1].legend(fontsize=9); fig.tight_layout(); save(fig, "spectrum.webp")
    I2 = R["second_image"]["tests"]; fig, ax = plt.subplots(figsize=(7.5, 4.8)); x = [t["radius_arcsec"] for t in I2]; ax.plot(x, [t["expected_fraction"] for t in I2], "--", color="0.6", label="predicted by a round lens"); ax.plot(x, [t["recovered_fraction"] for t in I2], "o-", color="tab:blue", label="what we would measure"); ax.errorbar(x, [t["seen_fraction"] for t in I2], [t["scatter"] for t in I2], fmt="s", color="tab:red", label="what we do measure"); ax.axhline(0, color="k", lw=.6); ax.set(xlabel="Distance of the second image from the galaxy centre (arcsec)", ylabel="Brightness / arc brightness", title="No second image is seen (F106)"); ax.legend(); fig.tight_layout(); save(fig, "second_image.webp")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--skip-known-check", action="store_true"); A = ap.parse_args(); t0 = time.time(); R = dict(started_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())); say = lambda *a: print(f"[{time.time() - t0:5.0f}s]", *a, flush=True)
    with ThreadPoolExecutor(8) as ex: ST = list(ex.map(stamp, [(b, v) for b in BANDS for v in VISITS[b]]))
    say("stamps read:", len(ST)); row, S = desi(); say("DESI z", row["z"]); I = np.mean([d for b, _, d, _, _ in ST if b == "f158"], 0); w = np.where(np.hypot(XX - 64, YY - 64) < 4, I.clip(0), 0); cx, cy = float((w * XX).sum() / w.sum()), float((w * YY).sum() / w.sum()); sky = pixel_to_sky(ST[0][4]); ra, dec = sky(cx, cy)
    J = np.array([offset(*sky(cx + 1, cy), ra, dec), offset(*sky(cx, cy + 1), ra, dec)]).T; fx = offset(row["ra"], row["dec"], ra, dec); p = np.linalg.solve(J, fx); g = Geo(cx, cy, cx + p[0], cy + p[1]); R.update(ra_deg=ra, dec_deg=dec, desi=dict(row, targetid=str(TARGET), east_arcsec=fx[0], north_arcsec=fx[1], separation_arcsec=math.hypot(*fx)))
    B = {b: [(v, d, s) for bb, v, d, s, _ in ST if bb == b] for b in BANDS}
    with ProcessPoolExecutor(4) as ex: M = list(ex.map(measure_band, [(b, B[b], g) for b in BANDS]))
    R["bands"] = {b: q for b, q, _, _ in M}; im, mod = {b: i for b, _, i, _ in M}, {b: m for b, _, _, m in M}; res = im["f158"] - mod["f158"]; pk = np.unravel_index(np.argmax(np.where(g.arc, ni.gaussian_filter(res, 1.5), 0)), res.shape); q = J @ np.array([pk[1] - cx, pk[0] - cy]); R["arc_peak"] = dict(radius_arcsec=float(math.hypot(*q)), to_desi_position_arcsec=float(math.hypot(q[0] - fx[0], q[1] - fx[1]))); R["arc_shape"] = {b: arc_shape(im[b] - mod[b], g) for b in ("f106", "f158")}
    c = lambda k, a, b: -2.5 * math.log10(R["bands"][a][k] / R["bands"][b][k]); side = np.where(J[0, 0] * (XX - cx) + J[0, 1] * (YY - cy) < fx[0], 1, 0) > 0; wm = (np.abs(g.dphi) > 28) & (np.abs(g.dphi) < 60) & side & (g.r > 1.3) & (g.r < 2.1); fw = {b: float((im[b] - mod[b])[wm].sum()) * UJY for b in ("f087", "f158")}; ew = {b: R["bands"][b]["arc_err_uJy"] * math.sqrt(wm.sum() / g.arc.sum()) for b in fw}
    R["west_extension"] = dict(f158_uJy=fw["f158"], fraction_of_arc=fw["f158"] / R["bands"]["f158"]["arc_uJy"], f087_f158=-2.5 * math.log10(fw["f087"] / fw["f158"]), err=1.086 * math.hypot(*(ew[b] / fw[b] for b in fw)), galaxy_model_same_place=-2.5 * math.log10(float(mod["f087"][wm].sum() / mod["f158"][wm].sum())), share_inside_fibre=float((np.hypot(XX - cx - p[0], YY - cy - p[1]) * PIX < .75)[wm].mean()))
    R["colours"] = {f"{a}-{b}".upper(): {n: c(k, a, b) for n, k in (("arc", "arc_uJy"), ("galaxy_same_radius", "galaxy_mirror_uJy"), ("galaxy_core", "galaxy_core_uJy"))} | {"arc_err": 1.086 * math.hypot(*(R["bands"][x]["arc_err_uJy"] / R["bands"][x]["arc_uJy"] for x in (a, b)))} for a, b in (("f062", "f158"), ("f087", "f158"), ("f106", "f158"))}; say("arc measured")
    R["desi_oii_fit"], op = oii(S, row["z"]); fr = Front(S, row["z"]); zz = np.arange(.05, 1, .0004); R["photo_z"] = photoz(ra, dec); T, best = {}, None
    for k in (23, 24, 25, 26, 27):
        h = fits.open(io.BytesIO(http(SDSS_T % k).content)); f = h[0].data[0].astype(float); tw = 10 ** (h[0].header["COEFF0"] + h[0].header["COEFF1"] * np.arange(len(f))); y = fr.scan(fr.F, zz, tw, f); j = int(y.argmax()); o = np.abs(zz - zz[j]) > .01; T[f"spDR2-0{k}"] = dict(z=float(zz[j]), gain=float(y[j]), next_peak_gain=float(y[o].max())); best = (tw, f, y) if k == 23 else best
    tw, f, y = best; z2 = np.arange(.05, 1, .0008); own = float(fr.scan(fr.F, z2, tw, f).max())
    with ProcessPoolExecutor(5) as ex: n = np.array(list(ex.map(chance, [(fr, tw, f, z2, s) for s in range(400)], chunksize=20)))
    j = int(y.argmax()); zl = float(zz[j]); near = zz[(y > y[j] - 1) & (np.abs(zz - zl) < .01)]; R["front_galaxy_z"] = dict(z=zl, z_err=float(np.ptp(near) / 2), gain=own, templates=T, scan_range=[float(zz[0]), float(zz[-1])], chance_tests=len(n), chance_as_good=int((n >= own).sum()), chance_as_good_noise=int((n[0::2] >= own).sum()), chance_as_good_slid=int((n[1::2] >= own).sum()), chance_95pc=float(np.quantile(n, .95))); say("front galaxy z", zl, "chance", int((n >= own).sum()), "of", len(n))
    d_arc = R["arc_shape"]["f106"]["distance_arcsec"]; s = R["bands"]["f106"]["noise"]; fl = R["bands"]["f106"]["arc_uJy"] / UJY; rr, ph = (.15, .25, .35, .5, .65, .8, 1.0), (100., 140., 180., 220., 260.); Q = [(r, a, i) for r in rr for a in ph for i in (0, 1)]
    with ProcessPoolExecutor(5) as ex: V = dict(zip(Q, ex.map(second, [(im["f106"], s, FWHM_PX["f106"], g, fl, d_arc, *q) for q in Q])))
    tests = []
    for r in rr:
        o = np.array([V[r, a, 0] for a in ph if a != 180.]); rec = V[r, 180., 1] - V[r, 180., 0]; sc = max(float(o.std(ddof=1)), .003); tests.append(dict(radius_arcsec=r, einstein_radius_arcsec=(d_arc + r) / 2, expected_fraction=r / d_arc, recovered_fraction=rec, seen_fraction=V[r, 180., 0], scatter=sc, detectable_sigma=rec / sc))
    ok = [t for t in tests if t["recovered_fraction"] > .05 and t["detectable_sigma"] > 5 and t["recovered_fraction"] - t["seen_fraction"] > 5 * t["scatter"]]; lim = min(t["radius_arcsec"] for t in ok if all(u in ok for u in tests if u["radius_arcsec"] >= t["radius_arcsec"])); R["second_image"] = dict(arc_distance_arcsec=d_arc, tests=tests, would_be_seen_beyond_arcsec=lim, einstein_radius_needed_arcsec=d_arc / 2, einstein_radius_max_if_two_images_arcsec=(d_arc + lim) / 2); say("second image limit", lim)
    C = FlatLambdaCDM(H0=70, Om0=.3); ratio = float(C.angular_diameter_distance_z1z2(zl, row["z"]) / C.angular_diameter_distance(row["z"])); th = lambda v: 4 * math.pi * (v / 299792.458) ** 2 * ratio * 206264.806; Mj = R["bands"]["f158"]["galaxy_total_AB"] - 5 * math.log10(C.luminosity_distance(zl).value * 1e5) + 2.5 * math.log10(1 + zl); W = []
    for m in ML: l = math.log10(m) - .4 * (Mj - M_SUN_J_AB); v = 10 ** (ZAHID["log_sigma_b"] + (ZAHID["alpha2"] if l > ZAHID["log_Mb"] else ZAHID["alpha1"]) * (l - ZAHID["log_Mb"])); W.append(dict(mass_to_light=m, log_stellar_mass=l, sigma_kms=v, einstein_radius_arcsec=th(v), magnification_if_single_image=1 / (1 - th(v) / d_arc)))
    R["lens_strength"] = dict(distance_ratio=ratio, sigma_needed_for_second_image_kms=299792.458 * math.sqrt(d_arc / 2 / 206264.806 / 4 / math.pi / ratio), expected=W, assumptions="round isothermal lens; H0 = 70, Om = 0.3; light within the two-component model; Zahid et al. 2016 relation, whose scatter is not included")
    figures(im, mod, g, R, op, (zz, y), fx, sky); say("figures written")
    R["oii_plot"] = {k: [round(x, 3) for x in v] for k, v in op.items()}
    if not A.skip_known_check: R["known_check"] = known(ra, dec); say("known-object checks:", {k: v["status"] for k, v in R["known_check"].items()})
    R["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()); R["run_seconds"] = round(time.time() - t0)
    rnd = lambda x: float(f"{x:.6g}") if isinstance(x, (float, np.floating)) and abs(x) < 10 else round(float(x), 7) if isinstance(x, (float, np.floating)) else {k: rnd(v) for k, v in x.items()} if isinstance(x, dict) else [rnd(v) for v in x] if isinstance(x, (list, tuple)) else x
    out = HERE / "results.json"; old = json.loads(out.read_text()) if out.exists() else {}
    if A.skip_known_check and "known_check" in old: R["known_check"] = old["known_check"]
    out.write_text(json.dumps(rnd(R), indent=1, default=float) + "\n"); say("wrote results.json")


if __name__ == "__main__":
    main()
