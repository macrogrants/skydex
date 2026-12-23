#!/usr/bin/env python3
"""Roman J110406.99+714003.2: two arcs on opposite sides of a red galaxy.

Reads public data only, by HTTP range requests (no large downloads), and writes every number on the page to results.json:
 1. Cut 7" stamps from 30 Roman WFI Level-3 images of Program 1009 (5 bands, 6 exposures each); stack them without detector defects.
 2. Fit and remove the front galaxy (two Sersic components, both arcs masked); measure each arc per exposure and band.
 3. Colours of both arcs, and of the galaxy's own light at the same places, after matching the image widths.
 4. Shape tests: radii of the two arcs at opposite angles, winding direction, one ring through both arcs.
 5. Lens model: elliptical isothermal lens plus shear, free pixel source. Null test: the same fit with the inner arc put in 13 wrong places.
 6. Compare the lens strength needed with the strength expected from the front galaxy's light.
 7. Known-object checks. A source that fails is UNCHECKED, never "no match".
 8. Figures.

Needs numpy, scipy, astropy, lz4, requests, matplotlib, pillow, git.
    python -I reproduce_j110406_714003.py [--skip-known-check]
"""
from __future__ import annotations
import argparse, csv, io, json, math, os, pathlib, re, struct, subprocess, tempfile, threading, time
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import lz4.block
import numpy as np
import requests
from astropy.cosmology import FlatLambdaCDM
from astropy.io import fits
from scipy import ndimage as ni, sparse as sp
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import least_squares, minimize

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "assets/roman-j110406-714003"
OWN_PAGE = "roman-j110406-714003.md"                                 # left out of the Skydex duplicate search
UA = {"User-Agent": "python-requests"}
S3 = "https://stpubdata.s3.amazonaws.com/roman/public/1009/L3/"
CELL, X0, Y0, HALF = "162p72x47y67", 3801, 2344, 64           # skycell, galaxy pixel, half stamp size
VISIT = {"f106": "02012001", "f129": "02011001", "f158": "02010001", "f184": "02009001", "f213": "02013001"}
EXPOSURES = ("003", "006", "009", "012", "015", "018")
BANDS = tuple(VISIT)
FWHM_PX = dict(f106=2.6, f129=2.8, f158=3.1, f184=3.4, f213=3.8)    # approximate coadd PSF widths
MODEL_BANDS = ("f129", "f158", "f184")                              # the three deepest bands for the arcs
PIX, UJY = 0.055, 1e12 * (math.radians(0.055 / 3600)) ** 2          # arcsec per pixel; MJy/sr times pixel area, in uJy
ZAHID = dict(log_Mb=10.26, log_sigma_b=2.073, alpha1=0.403, alpha2=0.293)     # Zahid et al. 2016, arXiv:1607.04275, Table 1
M_SUN_J_AB, ML = 4.54, (0.4, 0.7, 1.0)                              # assumed solar magnitude and mass-to-light range near rest 1.0 um
KNOT = (216., 1.65)                                                  # bright clump at the end of the outer arc: angle (from east through north, degrees), distance (arcsec)
SOURCE_Z = (1.5, 2.0, 3.0)                                          # the arcs have no redshift: assumed values
LIMITS = dict(theta_min=.6, theta_max=1.6, q_min=.6, shear_max=.12, offset_max=.1)   # what we call a realistic lens; the null test is also run with the Einstein radius held between the two arcs
NS = 26                                                             # source grid, pixels per side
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


def datalab(q):
    """Astro Data Lab catalogue query as CSV text. The TAP service is often overloaded, so the query service with the public anonymous token is tried too."""
    for i in range(14):
        try:
            if i % 2: t = http("https://datalab.noirlab.edu/tap/sync", 40, 1, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q)).text
            else: r = requests.get("https://datalab.noirlab.edu/query/query", params={"sql": q, "ofmt": "csv", "async": "False"}, headers={**UA, "X-DL-AuthToken": "anonymous.0.0.anon_access"}, timeout=40); r.raise_for_status(); t = r.text
            if "," in t.split("\n", 1)[0] and not t.lstrip().startswith("<") or t.strip().isidentifier() or re.match(r"n\s", t): return t
        except requests.RequestException: pass
        time.sleep(15)
    raise RuntimeError("Astro Data Lab did not answer")


# ---------------------------------------------------------------- 1. Roman stamps
def stamp(job):
    """One visit: 128 x 128 px stamp (MJy/sr, sky removed), sky noise per pixel, pixel-to-sky function."""
    band, visit = job
    url = f"{S3}r01009_p_v{VISIT[band]}{visit}001_{CELL}_{band}_coadd.asdf"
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


# ---------------------------------------------------------------- 2. front galaxy and arcs
class Geo:
    """Pixel geometry around the galaxy centre. Angles run from +x (east) through +y (north)."""
    def __init__(g, cx, cy): g.cx, g.cy = cx, cy; g.r = np.hypot(XX - cx, YY - cy) * PIX; g.ang = np.degrees(np.arctan2(YY - cy, XX - cx)) % 360
    def dphi(g, a): return (g.ang - a + 180) % 360 - 180


def sersic(p):
    a, re_, n, q, th, x0, y0 = p; c, s = math.cos(th), math.sin(th); u, v = (XX - x0) * c + (YY - y0) * s, -(XX - x0) * s + (YY - y0) * c
    return a * np.exp(-(1.9992 * n - .3271) * ((np.sqrt(q * u * u + v * v / q + .15) / re_) ** (1 / n) - 1))


def stack(D, S):
    """Weighted mean of the exposures. A pixel far from the median of its exposures (detector defect, cosmic ray) is dropped. Also returns the dropped-pixel map."""
    D = np.stack(D); W = np.ones_like(D) / np.array(S)[:, None, None] ** 2; med = np.median(D, 0); bad = np.abs(D - med) > 6 / np.sqrt(W) + .3 * np.abs(med); W[bad] = 0
    if (W > 0).sum(0).min() < 3: raise RuntimeError("fewer than 3 good exposures at a pixel")
    return (W * D).sum(0) / W.sum(0), bad


def noise(x, g): f = x[g.r > 2.9]; return 1.4826 * float(np.median(np.abs(f - np.median(f))))


def mag(ujy): return 23.9 - 2.5 * math.log10(ujy)


def galaxy(a):
    """Two Sersic components with one centre, smoothed to the image width, fitted to the unmasked pixels."""
    img, fwhm, g, use = a; s = noise(img, g); mod = lambda p: ni.gaussian_filter(sersic(p[:7]) + sersic(np.r_[p[7:12], p[5:7]]), fwhm / 2.355)
    f = lambda p: (mod(p) - img)[use] / np.sqrt(s ** 2 + (.03 * img[use].clip(0)) ** 2); best = None
    for n1, n2, r1, r2 in ((3, 1, 8, 20), (1.5, 1, 4, 16), (4, 1, 16, 26)):
        r = least_squares(f, np.r_[img[64, 64] / 6, r1, n1, .8, .5, g.cx, g.cy, img[64, 64] / 20, r2, n2, .8, .5], bounds=(np.r_[0, .7, .5, .3, -4, g.cx - 2, g.cy - 2, 0, 3, .4, .3, -4], np.r_[1e3, 60, 8, 1, 4, g.cx + 2, g.cy + 2, 1e3, 90, 6, 1, 4]), max_nfev=80)
        best = r if best is None or r.cost < best.cost else best
    return mod(best.x), 2 * best.cost / use.sum()


def one_sersic(img, g, use):
    """Overall shape of the galaxy: Sersic index, half-light radius, axis ratio, angle."""
    r = least_squares(lambda v: (ni.gaussian_filter(sersic(v), FWHM_PX["f158"] / 2.355) - img)[use], [img[64, 64] / 6, 8, 3, .8, .5, g.cx, g.cy], bounds=([0, 1, .4, .3, -4, g.cx - 3, g.cy - 3], [1e3, 60, 8, 1, 4, g.cx + 3, g.cy + 3])).x
    return dict(sersic_index=r[2], half_light_arcsec=r[1] * PIX, axis_ratio=r[3], angle_deg=math.degrees(r[4]) % 180)


def block_err(x, g, n, k=4):
    """Error of a sum over n pixels, from the scatter of k x k blocks of blank sky."""
    q = np.where(g.r > 2.7, x, np.nan).reshape(128 // k, k, 128 // k, k).sum((1, 3)); return 1.4826 * float(np.nanmedian(np.abs(q - np.nanmedian(q)))) * math.sqrt(n / k ** 2)


# ---------------------------------------------------------------- 4. shape tests
def ridge(det, mask, g, step=5):
    """Angle and distance of the brightest line along an arc."""
    A, D = [], []
    for a in range(0, 360, step):
        w = np.where((np.abs(g.dphi(a)) < step / 2) & mask, det, 0)
        if w.max() > 6: A.append(a); D.append(float((w * g.r).sum() / w.sum()))
    return np.array(A, float), np.array(D)


def fit_rings(x, y):
    out = {}
    for name, free in (("centred_on_galaxy", 0), ("free_centre", 1)):
        def f(p):
            u0, v0 = (p[3], p[4]) if free else (0, 0); c, s = math.cos(p[2]), math.sin(p[2]); u, v = (x - u0) * c + (y - v0) * s, -(x - u0) * s + (y - v0) * c; return np.hypot(u * math.sqrt(p[1]), v / math.sqrt(p[1])) - p[0]
        r = min((least_squares(f, [1, .8, a] + [0, 0] * free, bounds=([.3, .2, -4] + [-1, -1] * free, [3, 1, 4] + [1, 1] * free)) for a in (0, .8, 1.6, 2.4)), key=lambda q: q.cost); q = r.x if free else np.r_[r.x, 0, 0]
        out[name] = dict(rms_arcsec=float(np.sqrt(np.mean(r.fun ** 2))), radius_arcsec=q[0], axis_ratio=q[1], angle_rad=q[2], x0=q[3], y0=q[4], centre_offset_arcsec=float(math.hypot(q[3], q[4])))
    return out


def shape_tests(det, sky, L, Rt, g):
    aL, rL = ridge(det, L, g); aR, rR = ridge(det, Rt, g); aR = np.where(aR > 180, aR - 360, aR); o = np.argsort(aR); aR, rR = aR[o], rR[o]; pitch = lambda a, r: math.degrees(math.atan(np.polyfit(np.radians(a), np.log(r), 1)[0]))
    P = [(a, r, float(np.interp(a - 180, aR, rR))) for a, r in zip(aL, rL) if aR.min() <= a - 180 <= aR.max()]; r1, r2 = np.array([p[1] for p in P]), np.array([p[2] for p in P]); x = np.r_[rL * np.cos(np.radians(aL)), rR * np.cos(np.radians(aR))]; y = np.r_[rL * np.sin(np.radians(aL)), rR * np.sin(np.radians(aR))]; ring = fit_rings(x, y)
    k = aL < 200; first = ring; x, y = np.r_[rL[k] * np.cos(np.radians(aL[k])), rR * np.cos(np.radians(aR))], np.r_[rL[k] * np.sin(np.radians(aL[k])), rR * np.sin(np.radians(aR))]; ring = fit_rings(x, y)
    p = first["free_centre"]; ph = np.linspace(0, 2 * np.pi, 720, endpoint=False); c, s = math.cos(p["angle_rad"]), math.sin(p["angle_rad"]); u, v = p["radius_arcsec"] / math.sqrt(p["axis_ratio"]) * np.cos(ph), p["radius_arcsec"] * math.sqrt(p["axis_ratio"]) * np.sin(ph); X, Y = p["x0"] + u * c - v * s, p["y0"] + u * s + v * c; A = np.degrees(np.arctan2(Y, X)) % 360; r_ = np.hypot(X, Y); val = ni.map_coordinates(ni.gaussian_filter(sky, 1), [g.cy + Y / PIX, g.cx + X / PIX], order=1); on = ni.map_coordinates(ni.binary_dilation(L | Rt, iterations=4).astype(float), [g.cy + Y / PIX, g.cx + X / PIX], order=0) > .5; gap = ~on & (r_ > .45)
    o = np.argsort(aR); at = lambda a_: float(np.interp(a_, A[np.argsort(A)], r_[np.argsort(A)])); rs = np.array([at(a) + at((a - 180) % 360) for a, _, _ in P])
    gaps = dict(gap_degrees=float(gap.sum() / 2), brightness_in_gaps_over_arcs=float(val[gap].mean() / val[on].mean()), brightest_gap_point_over_arcs=float(val[gap].max() / val[on].mean()), north_gap_over_arcs=float(val[gap & (A < 180)].mean() / val[on].mean()), south_gap_over_arcs=float(val[gap & (A > 180)].mean() / val[on].mean())); ringsum = dict(mean=float(rs.mean()), sd=float(rs.std()))
    return dict(outer_angle=aL.tolist(), outer_r=rL.tolist(), inner_angle=aR.tolist(), inner_r=rR.tolist(), opposite_pairs=len(P), sum_mean=float((r1 + r2).mean()), sum_sd=float((r1 + r2).std()), sum_range=[float((r1 + r2).min()), float((r1 + r2).max())], ratio_range=[float((r1 / r2).min()), float((r1 / r2).max())], pitch_outer_deg=pitch(aL, rL), pitch_outer_without_end_knot_deg=pitch(aL[k], rL[k]), pitch_inner_deg=pitch(aR, rR), ring=first, ring_without_end_knot=ring, ring_gaps=gaps, sum_from_free_ring=ringsum)


# ---------------------------------------------------------------- 5. lens model
class Lens:
    """Elliptical isothermal lens plus shear. The source is a free pixel grid with a smoothness prior, scored by Bayesian evidence."""
    def __init__(s, sig, g, fwhm):
        s.mask = (g.r > .38) & (g.r < 2.15); s.sig = sig[s.mask]; yy, xx = np.where(s.mask); s.n = len(yy); s.x, s.y = (xx - g.cx) * PIX, (yy - g.cy) * PIX; idx = np.full(s.mask.shape, -1); idx[s.mask] = np.arange(s.n); w = fwhm / 2.355; I, J, V = [], [], []
        for a in range(-4, 5):
            for b in range(-4, 5): j = idx[np.clip(yy + a, 0, 127), np.clip(xx + b, 0, 127)]; k = j >= 0; I.append(np.arange(s.n)[k]); J.append(j[k]); V.append(np.full(k.sum(), math.exp(-.5 * (a * a + b * b) / w ** 2) / (2 * math.pi * w * w)))
        s.blur = sp.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (s.n, s.n)); D = sp.diags([-1, 1], [0, 1], (NS - 1, NS)); E = sp.identity(NS); s.H = (sp.kron(E, D.T @ D) + sp.kron(D.T @ D, E)).toarray() + .01 * np.eye(NS * NS); s.ldH = np.linalg.slogdet(s.H)[1]

    def source_plane(s, p):
        b, q, ph, g1, g2, x0, y0 = p; c, d = math.cos(ph), math.sin(ph); x, y = s.x - x0, s.y - y0; u, v = x * c + y * d, -x * d + y * c; f = math.sqrt(1 - q * q); psi = np.sqrt(q * q * (u * u + 1e-4) + v * v) + 1e-9
        au, av = b * math.sqrt(q) / f * np.arctan(f * u / psi), b * math.sqrt(q) / f * np.arctanh(np.clip(f * v / psi, -.9999, .9999)); return s.x - (au * c - av * d) - (g1 * x + g2 * y), s.y - (au * d + av * c) - (g2 * x - g1 * y)

    def evidence(s, p, lam, d, full=False):
        bx, by = s.source_plane(p); w = np.clip(d / s.sig, 0, 8) ** 2 + 1e-6; cx, cy = np.average(bx, weights=w), np.average(by, weights=w); half = float(np.clip(2.6 * np.sqrt(np.average((bx - cx) ** 2 + (by - cy) ** 2, weights=w)), .25, 2.2)); st = 2 * half / (NS - 1); i, j = (bx - cx + half) / st, (by - cy + half) / st
        k = (i >= 0) & (i < NS - 1) & (j >= 0) & (j < NS - 1); i0, j0 = np.floor(i[k]).astype(int), np.floor(j[k]).astype(int); fi, fj = i[k] - i0, j[k] - j0; n = np.arange(s.n)[k]; o = j0 * NS + i0
        M = sp.csr_matrix((np.r_[(1 - fi) * (1 - fj), fi * (1 - fj), (1 - fi) * fj, fi * fj], (np.r_[n, n, n, n], np.r_[o, o + 1, o + NS, o + NS + 1])), (s.n, NS * NS)); A = sp.diags(1 / s.sig) @ (s.blur @ M); y = d / s.sig; C = cho_factor((A.T @ A).toarray() + lam * s.H, lower=True); S = cho_solve(C, A.T @ y); m = A @ S; chi = float(((y - m) ** 2).sum())
        e = -.5 * (chi + lam * S @ s.H @ S + 2 * np.log(np.diag(C[0])).sum() - NS * NS * math.log(lam) - s.ldH); return (e, chi / s.n, m * s.sig, S.reshape(NS, NS), half) if full else e

    @staticmethod
    def unpack(t): e = math.hypot(t[1], t[2]); return abs(t[0]), min(max(1 - .9 * math.tanh(e), .3), .995), .5 * math.atan2(t[2], t[1]), t[3], t[4], t[5], t[6]


def fit(a):
    """One start of the lens fit, held inside LIMITS (or with almost no lens). Returns log evidence and parameters."""
    L, d, b0, sh, K = a; no_lens = K is None; rng = np.random.default_rng(int(b0 * 1000 + sh * 77)); t0 = np.r_[b0, .1 * math.cos(sh), .1 * math.sin(sh), rng.normal(0, .02, 2), 0, 0, .5]; over = lambda v, m: max(0, v - m) ** 2; K = K or LIMITS

    def f(t):
        p = L.unpack(t); size = over(p[0], .05) if no_lens else over(K["theta_min"], p[0]) + over(p[0], K["theta_max"]); return -L.evidence(p, 10 ** t[7], d) + 1e5 * (size + over(K["q_min"], p[1]) + over(math.hypot(p[3], p[4]), K["shear_max"]) + over(math.hypot(p[5], p[6]), K["offset_max"])) + 1e3 * over(abs(t[7]), 5)
    r = minimize(f, t0, method="Nelder-Mead", options=dict(initial_simplex=np.vstack([t0, t0 + np.diag([.12, .15, .15, .05, .05, .03, .03, .6])]), maxfev=600, xatol=1e-3, fatol=.1)); return float(-r.fun), r.x.tolist()


def misplaced(img, g, turn, mirror, centre, half=62.):
    """Cut out the inner arc, fill the hole with noise, and put the arc back turned about the galaxy centre (and mirrored)."""
    if not turn and not mirror: return img
    im = img.copy(); band = (g.r > .38) & (g.r < 1.2); hole = (np.abs(g.dphi(centre)) < half) & band; sky = np.std(img[(g.r > 1.7) & (g.r < 2.1) & (np.abs(g.dphi(centre)) < 80)]); n = ni.gaussian_filter(np.random.default_rng(5).normal(size=im.shape), .7); im[hole] = (n / n.std() * sky)[hole]
    d = g.dphi(centre + turn); s = np.radians(centre + (-d if mirror else d)); v = ni.map_coordinates(img, [g.cy + g.r / PIX * np.sin(s), g.cx + g.r / PIX * np.cos(s)], order=1); put = (np.abs(d) < half) & band; im[put] = v[put]; return im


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

    def eclipse():
        """Euclid DR1 strong-lens catalogue (arXiv:2611.15883), as served by its public gallery: grades A and B only."""
        site = "https://euclid-eclipse-lenses.org"; L = http(site + "/data/index.json", 120).json(); out = near(L, "ra", "dec", "name", 15000)
        grades = {q: sum(x["grade"] == q for x in L) for q in sorted({x["grade"] for x in L})}
        if not any(math.hypot(*offset(x["ra"], x["dec"], 72.536783, -57.255528)) < 1 for x in L): raise RuntimeError("control lens J045008.828-571519.90 (named in the paper) not found")
        x = min(L, key=lambda x: sep(x["ra"], x["dec"])); s = sep(x["ra"], x["dec"]); out.update(grades=grades, match=None)
        if s < 1:
            m = http(f"{site}/files/_site/lenses/{x['id']}.json").json()["master"]
            if m["unique_identifier"] != x["name"]: raise RuntimeError("lens record does not belong to the matched entry")
            out["match"] = dict(name=x["name"], sep_arcsec=s, grade=m["grade"], score=m["score"], einstein_radius_arcsec=m["mass_einstein_radius"], einstein_radius_lo=m["mass_einstein_radius_lower_1_sigma"], einstein_radius_hi=m["mass_einstein_radius_upper_1_sigma"], model_votes=m["inspection_votes"], model_success_votes=m["success_votes"], model_failure_votes=m["failure_votes"], unsure_if_lens_votes=m["unsure_if_lens_votes"])
        return out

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
        n, E = q(search_query="all:Roman AND all:lens"); by = {t: q(search_query=t)[0] for t in ('all:"J1104+7140"', 'all:"J110406"', 'all:"J110407"')}
        return dict(roman_lens_papers=n, read=len(E), newest=[e[:3] for e in E[:3]], mention_this_object=[e[0] for e in E if re.search(r"J?11040[67]|166\.02|166\.03", e[2] + e[3])], by_name=by)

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
            if n == OWN_PAGE: continue
            for m in re.finditer(r"(16[56]\.\d{2,})\D{1,40}?(7[12]\.\d{2,})", t):
                if sep(m[1], m[2]) < 60: h.add(n)
            if re.search(r"J11040[67]|J1104\+7140", t): h.add(n)
        return dict(files=len(T.keys() - {OWN_PAGE}), within_60as_or_named=sorted(h))

    def prs():
        P = http("https://api.github.com/repos/macrogrants/skydex/pulls", params=dict(state="open", per_page=100)).json()
        if len(P) == 100: raise RuntimeError("100 or more open PRs: read more pages")
        T = {}
        for p in P:
            F = http(f"https://api.github.com/repos/macrogrants/skydex/pulls/{p['number']}/files", params=dict(per_page=100)).json(); T[f"PR {p['number']}"] = "\n".join(f.get("patch") or "" for f in F)
        return dict(open_prs=len(P), **scan_text(T))
    def desi_spectra():
        box = lambda r: f"mean_fiber_ra BETWEEN {ra - r / math.cos(math.radians(dec))} AND {ra + r / math.cos(math.radians(dec))} AND mean_fiber_dec BETWEEN {dec - r} AND {dec + r}"
        n = int(csvd(datalab(f"SELECT COUNT(*) AS n FROM desi_dr1.zpix WHERE {box(.3)}"))[0]["n"])
        if n < 50: raise RuntimeError(f"control: only {n} DESI spectra within 0.3 degrees")
        return dict(control_within_0p3deg=n, within_5as=[(x["targetid"], x["z"]) for x in csvd(datalab(f"SELECT targetid, z, mean_fiber_ra, mean_fiber_dec FROM desi_dr1.zpix WHERE {box(5 / 3600)}"))])
    jobs = {"DESI DR1 spectra": desi_spectra, "SIMBAD (CDS)": simbad("https://simbad.cds.unistra.fr/simbad/sim-tap/sync"), "SIMBAD (CfA mirror)": simbad("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"), "NED": ned, "VizieR lens catalogues": vizier,
            "lenscat": lambda: near(csvd(http("https://raw.githubusercontent.com/lenscat/lenscat/main/lenscat/data/catalog.csv").text), "RA [deg]", "DEC [deg]", "name", 30000),
            "Lines et al. 2026": lambda: near(csvd(zen(25235257, "roman_lens_candidates.csv").decode()), "ra", "dec", "name", 500), "Nagam & Kelly 2026": rivals, "DESI single-fibre lenses": fibre, "DESI pairwise lenses": pairwise,
            "Euclid DR1 ECLIPSE lenses": eclipse, "UNIONS and Euclid lenses": lambda: near(csvd(zen(20601415, ".csv").decode()), "ra", "dec", "sys_name", 1000), "arXiv": arxiv, "Skydex main": skydex, "Skydex open PRs": prs}

    def run(kv):
        try: return kv[0], dict(status="OK", **kv[1]())
        except Exception as e: return kv[0], dict(status="UNCHECKED", error=f"{type(e).__name__}: " + re.sub(r"( for url)?:? ?https?://\S+", "", str(e))[:90].split(" (read")[0])      # noqa: BLE001
    with ThreadPoolExecutor(8) as ex: out = dict(ex.map(run, jobs.items()))
    return out


def photoz(ra, dec):
    q = f"SELECT t.ra,t.dec,t.type,t.mag_r,p.z_phot_median,p.z_phot_l68,p.z_phot_u68 FROM ls_dr9.tractor AS t JOIN ls_dr9.photo_z AS p ON t.ls_id=p.ls_id WHERE t.ra BETWEEN {ra - .0009} AND {ra + .0009} AND t.dec BETWEEN {dec - .0003} AND {dec + .0003}"
    t = datalab(q)
    r = list(csv.DictReader(io.StringIO(t)))
    if len(r) != 1: raise RuntimeError(f"{len(r)} Legacy Surveys matches")
    return dict(z=float(r[0]["z_phot_median"]), lo=float(r[0]["z_phot_l68"]), hi=float(r[0]["z_phot_u68"]), r_mag=float(r[0]["mag_r"]))


# ---------------------------------------------------------------- 8. figures
def figures(im, mod, comb, g, L, best, R, J, west):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from PIL import Image
    ASSETS.mkdir(parents=True, exist_ok=True); s = slice(14, 114); e = lambda c, k: (c - k) * PIX; ext = (e(13.5, g.cx), e(113.5, g.cx), e(13.5, g.cy), e(113.5, g.cy))      # +x is east and +y is north

    def save(fig, name):
        t = io.BytesIO(); fig.savefig(t, dpi=100, format="png", facecolor=fig.get_facecolor()); plt.close(fig); q = 88
        while True:
            Image.open(t).convert("RGB").save(ASSETS / name, quality=q)
            if (ASSETS / name).stat().st_size < 150_000: break
            q -= 8

    def show(ax, x, **kw):
        h = ax.imshow(x[s, s], extent=ext, origin="lower", interpolation="nearest", **kw); ax.set_xlim(2.6, -2.6); ax.set_ylim(-2.6, 2.6); ax.set_xticks([]); ax.set_yticks([])      # x axis reversed: east is left
        a = np.array(h.get_array()); a = a if a.ndim == 2 else a.sum(2); k = np.unravel_index(np.argmax(np.where(west[s, s], np.nan_to_num(a), -9)), a.shape); left = ext[0] + (k[1] + .5) * PIX; ax.figure.canvas.draw()
        if ax.transData.transform((left, 0))[0] <= ax.transData.transform((0, 0))[0]: raise RuntimeError("the western arc is not drawn on the right-hand side")
        ax.plot([2.35, 1.35], [-2.35, -2.35], color="w", lw=3, solid_capstyle="butt"); ax.text(1.85, -2.27, '1"', color="w", ha="center", va="bottom", fontsize=13)
        for (dx, dy), t in zip(.55 * (np.linalg.inv(J) / np.linalg.norm(np.linalg.inv(J), axis=0)).T[::-1], "NE"): ax.annotate("", (-2.1 + dx, -2.35 + dy), (-2.1, -2.35), arrowprops=dict(arrowstyle="-|>", color="w", lw=1.8)); ax.text(-2.1 + dx * 1.35, -2.35 + dy * 1.35, t, color="w", ha="center", va="center", fontsize=13)
    r_, g_, b_ = im["f184"], im["f158"] * 1.1, (im["f106"] + im["f129"]) * .68; I = (r_ + g_ + b_) / 3; k = np.arcsinh(8 * I.clip(0) / 1.3) / math.asinh(64) / np.maximum(I, 1e-6); rgb = np.dstack([r_ * k, g_ * k, b_ * k]).clip(0, 1)
    fig = plt.figure(figsize=(5.4, 5.4)); ax = fig.add_axes((0, 0, 1, 1)); show(ax, rgb); save(fig, "roman_rgb.webp")
    fig, ax = plt.subplots(1, 4, figsize=(16, 4.4))
    for x, b in zip(ax, ("f106", "f129", "f158", "f184")): v = ni.gaussian_filter(im[b] - mod[b], .6); n = noise(v, g); show(x, v, cmap="gray", vmin=-3 * n, vmax=14 * n); x.set_title(f"{b.upper()}, red galaxy removed")
    fig.tight_layout(); save(fig, "both_arcs.webp")
    _, _, m, S, half = best; full = lambda v: (lambda z: (z.__setitem__(L.mask, v), z)[1])(np.full(L.mask.shape, np.nan)); n = float(np.median(L.sig)); d = comb[L.mask]; fig, ax = plt.subplots(1, 4, figsize=(16, 4.4)); [x.set_facecolor("0.25") for x in ax]
    show(ax[0], full(d), cmap="gray", vmin=-3 * n, vmax=14 * n); show(ax[1], full(m), cmap="gray", vmin=-3 * n, vmax=14 * n); show(ax[2], full((d - m) / L.sig), cmap="gray", vmin=-5, vmax=5); ax[3].imshow(S, origin="lower", extent=(-half, half, -half, half), cmap="gray", vmin=0); ax[3].invert_xaxis(); ax[3].set_xticks([]); ax[3].set_yticks([])
    for x, t in zip(ax, ("Both arcs (F129+F158+F184)", "Lens model", "Data minus model (±5 sigma)", f'Source before lensing ({2 * half:.1f}" wide, east left)')): x.set_title(t)
    fig.tight_layout(); save(fig, "lens_model.webp")
    G = R["shape"]; fig, ax = plt.subplots(1, 3, figsize=(17, 4.8)); a, r = np.array(G["outer_angle"]), np.array(G["outer_r"]); a2, r2 = np.array(G["inner_angle"]) + 180, np.array(G["inner_r"]); ax[0].plot(a, r, "o-", color="tab:blue", label="outer arc"); ax[0].plot(a2, r2, "s-", color="tab:red", label="inner arc, plotted at the opposite angle"); q = (a >= a2.min()) & (a <= a2.max()); ax[0].plot(a[q], (r[q] + np.interp(a[q], a2, r2)) / 2, "k--", label="half the sum"); ax[0].set(xlabel="Angle around the galaxy (degrees, from east through north)", ylabel="Distance from the galaxy centre (arcsec)", title="Where one arc is further out, the other is closer in", ylim=(0, 2.1)); ax[0].legend(fontsize=9, loc="upper left")
    for x, N, tt in ((ax[1], R["null_test"]["both_arcs_share_a_source"], "Lens size held between the two arcs"), (ax[2], R["null_test"]["any_realistic_size"], "Any lens size from 0.6 to 1.6 arcsec")):
        T = sorted(N["placements"], key=lambda q: q["below_real"]); real = [not q["turn_deg"] and not q["mirrored"] for q in T]; x.barh(range(len(T)), [q["below_real"] for q in T], color="0.6"); x.set_yticks(range(len(T)), ["AS OBSERVED" if z else f"turned {q['turn_deg']:+d}°" * bool(q["turn_deg"]) + ", " * bool(q["turn_deg"] and q["mirrored"]) + "mirrored" * q["mirrored"] for q, z in zip(T, real)], fontsize=9); x.invert_yaxis(); x.axvline(0, color="tab:green", lw=1.5); x.set(xlabel="How much worse than the real place (log evidence)", title=tt)
    fig.tight_layout(); save(fig, "shape_and_null.webp")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--skip-known-check", action="store_true"); A = ap.parse_args(); t0 = time.time(); R = dict(started_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())); say = lambda *a: print(f"[{time.time() - t0:5.0f}s]", *a, flush=True); out = HERE / "results.json"; old = json.loads(out.read_text()) if out.exists() else {}
    with ThreadPoolExecutor(8) as ex: ST = list(ex.map(stamp, [(b, v) for b in BANDS for v in EXPOSURES]))
    D = {b: {v: d for bb, v, d, _, _ in ST if bb == b} for b in BANDS}; sk = {b: [s for bb, _, _, s, _ in ST if bb == b] for b in BANDS}; Z = {b: stack(list(D[b].values()), sk[b]) for b in BANDS}; im = {b: Z[b][0] for b in BANDS}; I = im["f158"]; cx = cy = 64.
    for _ in range(20): w = np.where(np.hypot(XX - cx, YY - cy) < 4, I.clip(0), 0); cx, cy = float((w * XX).sum() / w.sum()), float((w * YY).sum() / w.sum())
    g = Geo(cx, cy); sky = pixel_to_sky(ST[0][4]); ra, dec = sky(cx, cy); say("stamps read:", len(ST))
    J = np.array([offset(*sky(cx + 1, cy), ra, dec), offset(*sky(cx, cy + 1), ra, dec)]).T
    if not (J[0, 0] > .054 and J[1, 1] > .054): raise RuntimeError(f"unexpected image orientation {J}")
    R.update(ra_deg=ra, dec_deg=dec, field_rotation_deg=math.degrees(math.atan2(J[1, 0], J[0, 0])))
    pool = ThreadPoolExecutor(2); early = pool.submit(photoz, ra, dec); checks = None if A.skip_known_check else pool.submit(known, ra, dec)                              # slow archives: ask while the fits run
    use = g.r < 3.2; m = galaxy((I, FWHM_PX["f158"], g, use))[0]                                                     # first pass, then mask what sticks out
    for _ in range(3): bad = ni.binary_dilation(ni.gaussian_filter(I - m, 1) > noise(I, g), iterations=2) & (g.r > .45); m = galaxy((I, FWHM_PX["f158"], g, use & ~bad))[0]
    with ProcessPoolExecutor(5) as ex: F = dict(zip(BANDS, ex.map(galaxy, [(im[b], FWHM_PX[b], g, use & ~bad) for b in BANDS])))
    mod = {b: F[b][0] for b in BANDS}; ref = FWHM_PX["f213"]; sm = {b: math.sqrt(ref ** 2 - FWHM_PX[b] ** 2) / 2.355 for b in BANDS}; res = {b: ni.gaussian_filter(im[b] - mod[b], sm[b]) for b in BANDS}; gm = {b: ni.gaussian_filter(mod[b], sm[b]) for b in BANDS}      # all bands at the F213 image width
    det = sum(res[b] / noise(res[b], g) for b in MODEL_BANDS) / math.sqrt(len(MODEL_BANDS)); outer = (XX < cx - 8) & (g.r > .7) & (g.r < 2.1) & (det > 4); inner = (XX > cx + 4) & (g.r > .4) & (g.r < 1.3) & (det > 4); lab = lambda M: (lambda l, n: l == 1 + int(np.argmax(ni.sum(M, l, range(1, n + 1)))))(*ni.label(M)); arcs = dict(outer=lab(outer), inner=lab(inner)); R["galaxy"] = dict(one_sersic(I, g, use & ~bad), total_AB={b: mag(float(mod[b].sum()) * UJY) for b in BANDS}, fit_chi2={b: F[b][1] for b in BANDS}, masked_fraction_inside_3p2as=float(bad[use].mean()))

    def err_of(b, M):
        """Error of a summed flux in uJy: the larger of sky noise plus 2% of the galaxy light, and the scatter between exposures over sqrt(N)."""
        one = np.array([float(ni.gaussian_filter(d - mod[b], sm[b])[M].sum()) * UJY for d in D[b].values()]); return max(math.hypot(block_err(res[b], g, M.sum()), .02 * float(gm[b][M].sum())) * UJY, float(one.std(ddof=1)) / math.sqrt(len(one))), one
    twin = lambda M: (ni.map_coordinates(M.astype(float), [2 * cy - YY, 2 * cx - XX], order=0) > .5) & ~arcs["outer"] & ~arcs["inner"]; R["arcs"] = {}
    for t, M in arcs.items():
        q = R["arcs"][t] = dict(pixels=int(M.sum()), mean_radius_arcsec=float(np.average(g.r[M], weights=det[M])), bands={}); tw = twin(M)
        for b in BANDS:
            v = float(res[b][M].sum()) * UJY; e, one = err_of(b, M); q["bands"][b] = dict(uJy=v, err=e, AB=mag(v), galaxy_there_uJy=float(gm[b][M].sum()) * UJY, mirror_position_uJy=float(res[b][tw].sum()) * UJY * M.sum() / tw.sum(), uJy_by_exposure=dict(zip(D[b], one.tolist())), by_exposure_sn={x: float((d - mod[b])[M].sum()) / block_err(d - mod[b], g, M.sum()) for x, d in D[b].items()}, dropped_pixels_per_exposure=[int(k[M].sum()) for k in Z[b][1]])
    R["colours"] = {}
    for a, b in (("f106", "f158"), ("f129", "f158"), ("f158", "f184"), ("f158", "f213")):
        c = {}
        for t in arcs: P, Q = (R["arcs"][t]["bands"][x] for x in (a, b)); c[t] = -2.5 * math.log10(P["uJy"] / Q["uJy"]); c[t + "_err"] = 1.086 * math.hypot(P["err"] / P["uJy"], Q["err"] / Q["uJy"]); c["galaxy_at_" + t] = -2.5 * math.log10(P["galaxy_there_uJy"] / Q["galaxy_there_uJy"])
        c["arcs_differ_sigma"] = abs(c["outer"] - c["inner"]) / math.hypot(c["outer_err"], c["inner_err"]); R["colours"][f"{a}-{b}".upper()] = c
    kn = np.hypot(g.r * np.cos(np.radians(g.ang - KNOT[0])) - KNOT[1], g.r * np.sin(np.radians(g.ang - KNOT[0]))) < .2; R["end_knot"] = dict(angle_deg=KNOT[0], distance_arcsec=KNOT[1])
    for nm, a, b in (("F158-F213", "f158", "f213"), ("F106-F158", "f106", "f158")):
        for q, M in (("knot", kn), ("rest_of_outer_arc", arcs["outer"] & ~kn)): f = [(float(res[x][M].sum()) * UJY, err_of(x, M)[0]) for x in (a, b)]; R["end_knot"][f"{nm}_{q}"] = -2.5 * math.log10(f[0][0] / f[1][0]); R["end_knot"][f"{nm}_{q}_err"] = 1.086 * math.hypot(*(e / v for v, e in f))
    say("arcs measured");     var = {b: noise(im[b] - mod[b], g) ** 2 + (.03 * mod[b].clip(0)) ** 2 for b in MODEL_BANDS}; W = sum(1 / v for v in var.values()); comb = sum((im[b] - mod[b]) / var[b] for b in MODEL_BANDS) / W; R["shape"] = shape_tests(det, comb, arcs["outer"], arcs["inner"], g); L = Lens(1 / np.sqrt(W), g, FWHM_PX["f158"]); c0 = float(np.average(R["shape"]["inner_angle"])); near_arcs, wide = [[(b, s) for b in B_ for s in (.4, 1.5, 2.6)] for B_ in ((.9, 1.02, 1.1), (.62, .75, .9, 1.02))]
    V = [(t, m) for m in (0, 1) for t in (-60, -40, -20, 0, 20, 40, 60)]; pic = {v: misplaced(comb, g, *v, c0)[L.mask] for v in V}; between = dict(LIMITS, theta_min=R["arcs"]["inner"]["mean_radius_arcsec"], theta_max=R["arcs"]["outer"]["mean_radius_arcsec"]); par = lambda p: dict(einstein_radius_arcsec=p[0], axis_ratio=p[1], angle_deg=math.degrees(p[2]) % 180, shear=math.hypot(p[3], p[4]), centre_offset_arcsec=math.hypot(p[5], p[6]))
    with ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as ex: O = list(ex.map(fit, [(L, pic[v], *s, K) for K, starts in ((between, near_arcs), (LIMITS, wide)) for v in V for s in starts] + [(L, pic[0, 0], .03, 0., None)]))
    R["null_test"] = {}
    for h, (name, K, k, at) in enumerate((("both_arcs_share_a_source", between, len(near_arcs), 0), ("any_realistic_size", LIMITS, len(wide), len(V) * len(near_arcs)))):
        N = {v: sorted(O[at + i * k:at + (i + 1) * k], key=lambda q: -q[0]) for i, v in enumerate(V)}; real = N[0, 0]; T = [dict(turn_deg=v[0], mirrored=bool(v[1]), below_real=real[0][0] - N[v][0][0], **par(L.unpack(N[v][0][1]))) for v in V]; wrong = [x for x in T if x["turn_deg"] or x["mirrored"]]; near = min(wrong, key=lambda x: x["below_real"])
        R["null_test"][name] = dict(limits=K, placements=T, wrong_places=len(wrong), as_good_or_better=sum(x["below_real"] <= 0 for x in wrong), closest=near["below_real"], closest_einstein_radius_arcsec=near["einstein_radius_arcsec"], within_30=sum(0 < x["below_real"] <= 30 for x in wrong), starts=k, real_second_and_third_start_below_best=[real[0][0] - q[0] for q in real[1:3]])
        if not h: t = real[0][1]; p = L.unpack(t); best = L.evidence(p, 10 ** t[7], pic[0, 0], True); R["lens_model"] = dict(par(p), log_evidence=real[0][0], chi2_per_pixel=best[1], starts_below_best=[real[0][0] - q[0] for q in real[1:]], no_lens_log_evidence=O[-1][0])
    say("lens model", p[0], {n: (q["closest"], q["as_good_or_better"]) for n, q in R["null_test"].items()})
    R["photo_z"] = early.result(); zl = R["photo_z"]["z"]; C = FlatLambdaCDM(H0=70, Om0=.3); ratio = lambda z: float(C.angular_diameter_distance_z1z2(zl, z) / C.angular_diameter_distance(z)); need = {str(z): 299792.458 * math.sqrt(p[0] / 206264.806 / 4 / math.pi / ratio(z)) for z in SOURCE_Z}; Mj = R["galaxy"]["total_AB"]["f158"] - 5 * math.log10(C.luminosity_distance(zl).value * 1e5) + 2.5 * math.log10(1 + zl); E = []
    for m in ML: l = math.log10(m) - .4 * (Mj - M_SUN_J_AB); v = 10 ** (ZAHID["log_sigma_b"] + (ZAHID["alpha2"] if l > ZAHID["log_Mb"] else ZAHID["alpha1"]) * (l - ZAHID["log_Mb"])); E.append(dict(mass_to_light=m, log_stellar_mass=l, sigma_kms=v, einstein_radius_arcsec={str(z): 4 * math.pi * (v / 299792.458) ** 2 * ratio(z) * 206264.806 for z in SOURCE_Z}))
    R["lens_strength"] = dict(sigma_needed_kms=need, expected=E, assumptions="round isothermal lens; H0 = 70, Om = 0.3; light within the two-component model; Zahid et al. 2016 relation, whose scatter is not included; source redshift assumed")
    figures(im, mod, comb, g, L, best, R, J, arcs["outer"]); say("figures written")
    if checks: R["known_check"] = checks.result(); say("known-object checks:", {k: v["status"] for k, v in R["known_check"].items()})
    elif "known_check" in old: R["known_check"] = old["known_check"]
    R["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()); R["run_seconds"] = round(time.time() - t0)
    rnd = lambda x: float(f"{x:.6g}") if isinstance(x, (float, np.floating)) and abs(x) < 10 else round(float(x), 7) if isinstance(x, (float, np.floating)) else {k: rnd(v) for k, v in x.items()} if isinstance(x, dict) else [rnd(v) for v in x] if isinstance(x, (list, tuple)) else x
    out.write_text(json.dumps(rnd(R), indent=1, default=float) + "\n"); say("wrote results.json")


if __name__ == "__main__":
    main()
