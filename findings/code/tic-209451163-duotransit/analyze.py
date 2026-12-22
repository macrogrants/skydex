#!/usr/bin/env python3
"""TIC 209451163: measure the two TESS dips and list the orbital periods the data still allow.
Uses unflagged data only: flagged.py then rules out 63.955 d, which this script still lists.
Needs numpy + astropy and network access to the public MAST bucket and TESScut. No arguments."""
import io, json, urllib.request, zipfile
import numpy as np
from astropy.io import fits

TIC, RA, DEC = 209451163, 45.690007, -34.506678
T1, T2, DUR = 2124.784, 3979.479, 5.1 / 24          # BTJD mid-times, days
RS, MS, TEFF = 0.564, 0.557, 3827.0                 # TIC v8.2
S3 = "https://stpubdata.s3.amazonaws.com/"
get = lambda u: urllib.request.urlopen(u, timeout=120).read()

def lc_keys():
    p, out = f"{TIC:016d}", []
    for s in range(1, 110):
        d = f"tess/public/tid/s{s:04d}/{p[:4]}/{p[4:8]}/{p[8:12]}/{p[12:]}/"
        x = get(S3 + "?list-type=2&prefix=" + d).decode()
        out += [k.split("</Key>")[0] for k in x.split("<Key>")[1:] if k.split("</Key>")[0].endswith("s_lc.fits")]
    return out

def two_min(key, col):
    d = fits.open(io.BytesIO(get(S3 + key)))[1].data
    ok = (d["QUALITY"] & 0b1010101010111111 == 0) & np.isfinite(d["TIME"]) & np.isfinite(d[col])
    return d["TIME"][ok], d[col][ok] / np.median(d[col][ok])

def ffi(sector):
    z = zipfile.ZipFile(io.BytesIO(get(f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={RA}&dec={DEC}&y=13&x=13&sector={sector}")))
    d = fits.open(io.BytesIO(z.read(z.namelist()[0])))[1].data
    t, F = d["TIME"], d["FLUX"].astype(float)
    ok = np.isfinite(t) & (d["QUALITY"] == 0) & (np.nansum(F, (1, 2)) > 0); t, F = t[ok], F[ok]
    yy, xx = np.mgrid[:13, :13]; M = np.median(F, 0); r = np.hypot(xx - 6, yy - 6)
    j = np.unravel_index(np.argmax(np.where(r < 2.5, M, 0)), M.shape); r = np.hypot(xx - j[1], yy - j[0])
    sky = (r > 4.5) & (M < np.percentile(M[r > 4.5], 40)); ap = r < 2.4
    f = F[:, ap].sum(1) - np.median(F[:, sky], 1) * ap.sum()
    return t, f / np.median(f)

def fit(t, f, c, dur=DUR, half=0.6, order=3, ing=1.2 / 24):
    """trapezoid depth on a polynomial baseline; error uses 1-h binned residual scatter (red noise)"""
    m = abs(t - c) < half; x, y = t[m] - c, f[m]
    if len(x) < 20: return None
    cad = np.median(np.diff(x)); prof = np.clip((dur / 2 - abs(x)) / ing, 0, 1)
    if (abs(x) < dur / 2).sum() * cad < .5 * dur or ((x < -dur / 2)).sum() * cad < .08 or ((x > dur / 2)).sum() * cad < .08: return None
    A = np.stack([(x / half) ** k for k in range(order + 1)] + [-prof], 1); ok = np.ones(len(x), bool)
    for _ in range(4):
        p = np.linalg.lstsq(A[ok], y[ok], rcond=None)[0]; r = y - A @ p; s = 1.4826 * np.median(abs(r[ok])); ok = abs(r) < 4 * s
    C = np.linalg.inv(A[ok].T @ A[ok]); b = np.floor(x[ok] * 24).astype(int); u, i, n = np.unique(b, return_inverse=True, return_counts=True)
    n1 = max(1, 1 / 24 / cad); rb = np.std((np.bincount(i, r[ok]) / n)[n > .5 * n1]); red = max(1, rb / (s / np.sqrt(n1)))
    sn = 1.4826 * np.median(abs(np.diff(y))) / 2 ** .5; return p[-1] * 1e6, s * C[-1, -1] ** .5 * red * 1e6, float((np.clip(r / sn, -4, 4) ** 2).sum())

def main():
    LC = {}; keys = lc_keys()
    for k in keys: LC[int(k.split("-")[1][1:])] = {c: two_min(k, c) for c in ("PDCSAP_FLUX", "SAP_FLUX")}
    print("2-minute sectors:", sorted(LC)); out = {"events": [], "periods": []}
    for T, s in ((T1, 30), (T2, 97)):
        for c in ("PDCSAP_FLUX", "SAP_FLUX"):
            t, f = LC[s][c]; best = min(((fit(t, f, T + a, d / 24) or (0, 1, 9e9)) + (T + a, d) for a in np.arange(-.08, .081, .01) for d in np.arange(3, 8.1, .25)), key=lambda v: v[2])
            fx = fit(t, f, T); print(f"S{s} {c}: depth {fx[0]:.0f} +/- {fx[1]:.0f} ppm at fixed 5.1 h; free fit: mid {best[3]:.3f}, {best[4]:.2f} h, {best[0]:.0f} ppm")
            out["events"].append([s, c, round(fx[0]), round(fx[1]), round(best[3], 3), float(best[4])])
    flat = {s: v["PDCSAP_FLUX"] for s, v in LC.items()}
    for s in (3, 4): flat[s] = ffi(s)
    ref = np.mean([e[2] for e in out["events"] if e[1] == "PDCSAP_FLUX"]); L = RS ** 2 * (TEFF / 5772) ** 4
    lo, hi = min(v[0][0] for v in flat.values()), max(v[0][-1] for v in flat.values())
    print("n  period(d)  insolation  max duration(h, b=0)  extra covered transits: depth(ppm), sigma below expectation")
    for n in range(1, 80):
        P = (T2 - T1) / n; R = []
        for k in range(int(np.ceil((lo - T1) / P)), int((hi - T1) / P) + 1):
            if k in (0, n): continue
            tc = T1 + k * P
            for s, (t, f) in flat.items():
                if t[0] < tc < t[-1] and abs(t - tc).min() < .3:
                    q = [fit(t, f, tc + a, ing=1.2 / 24, order=2) for a in (-.02, 0, .02)]; q = [v for v in q if v]
                    if q: R.append(max(q)[:2])
        if R:
            R = np.array(R); w = R[:, 1] ** -2.; D, e = (R[:, 0] * w).sum() / w.sum(), w.sum() ** -.5; sig = (ref - D) / np.hypot(e, 150)
            if sig > 3: continue
            note = f"{len(R)}: {D:.0f}+/-{e:.0f}, {sig:.1f}"
        else: note = "none"
        a = MS ** (1 / 3) * (P / 365.25) ** (2 / 3); aR = a * 215.03 / RS; dm = P / np.pi * np.arcsin(1.04 / aR) * 24
        print(f"{n:3d} {P:9.3f}  {L / a ** 2:5.2f}  {dm:5.1f}  {note}"); out["periods"].append([n, round(P, 3), round(L / a ** 2, 3), round(dm, 1), note])
    t = {}
    for T, s in ((T1, 30), (T2, 97)):
        x, f = LC[s]["PDCSAP_FLUX"]; m = abs(x - T) < .62; x, f = (x[m] - T) * 24, f[m]; o = (abs(x) > 2.8)
        p = np.polyfit(x[o], f[o], 2); f = f / np.polyval(p, x); g = abs(f - 1) < .008; b = np.floor(x[g] / (1 / 3.)).astype(int); u, i, n = np.unique(b, return_inverse=True, return_counts=True)
        y = np.bincount(i, f[g]) / n; e = np.sqrt(np.maximum(np.bincount(i, (f[g] - y[i]) ** 2) / np.maximum(n - 1, 1), 1e-9) / n)
        t[f"sector {s}"] = [[round((k + .5) / 3, 3), round(float(v), 5), round(float(q), 5)] for k, v, q, c in zip(u, y, e, n) if c >= 5]
    out["plot"] = t; json.dump(out, open("results.json", "w"), indent=1)

if __name__ == "__main__": main()
