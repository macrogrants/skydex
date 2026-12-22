#!/usr/bin/env python3
"""TIC 209451163: test two predicted dips that fall in TESS data the pipeline flags for scattered light.
Uses raw (SAP) flux with flags ignored, and measures the same thing on nearby stars on the same detector,
because scattered light affects them all. Needs numpy + astropy, network access, and analyze.py beside it."""
import io, json
import numpy as np
from astropy.io import fits
import analyze as A

CASES = [
    ("63.955 d", 106, 4235.299, [65416379, 65484557, 88365493, 88379350, 88405751, 88417691, 88507995, 88523276, 88524675, 88524791, 91592589, 91592810, 122541607, 122557591, 122559155, 122612091, 122613547, 122614695, 122618114, 122670753, 122671212, 122686279, 142850916, 176778611, 176780832, 176833524, 178155665, 178171265, 209406257, 209407002, 209408331, 209431155, 209450205, 209450490, 209452435, 209452923, 209457450, 209463461, 407585696]),
    ("59.829 d", 105, 4218.794, [49596029, 91594650, 91642210, 147455458, 159895674, 159898381, 159937888, 159949986, 159988107, 160004227, 165160580, 165193011, 175492746, 209431155, 209457811, 209460324, 215335145, 215335253, 215476835, 308242559, 308243264, 308267223, 321087975])]

def binned(tic, sector, c):
    p = f"{tic:016d}"; d = f"tess/public/tid/s{sector:04d}/{p[:4]}/{p[4:8]}/{p[8:12]}/{p[12:]}/"
    x = A.get(A.S3 + "?list-type=2&prefix=" + d).decode()
    k = [i.split("</Key>")[0] for i in x.split("<Key>")[1:] if i.split("</Key>")[0].endswith("s_lc.fits")][0]
    e = fits.open(io.BytesIO(A.get(A.S3 + k)))[1].data
    m = np.isfinite(e["TIME"]) & np.isfinite(e["SAP_FLUX"]) & (abs(e["TIME"] - c) < .75)
    h, f = (e["TIME"][m] - c) * 24, e["SAP_FLUX"][m] / np.median(e["SAP_FLUX"][m]); b = np.floor(h * 2) / 2
    return np.array([[u + .25, 1e6 * (np.median(f[b == u]) - 1)] for u in np.arange(-8, 8, .5) if (b == u).sum() > 5]).T

def depth(x, y):
    """5.1 h trapezoid on a quadratic baseline, within 8 h of the predicted mid-time"""
    M = np.stack([np.ones_like(x), x / 8, (x / 8) ** 2, -np.clip((2.55 - abs(x)) / 1.2, 0, 1)], 1)
    return np.linalg.lstsq(M, y, rcond=None)[0][-1]

if __name__ == "__main__":
    out = []
    for name, s, c, comp in CASES:
        d = depth(*binned(A.TIC, s, c)); n = np.array([depth(*binned(t, s, c)) for t in comp])
        med, sd = np.median(n), 1.4826 * np.median(abs(n - np.median(n))); sig = (1690 - (d - med)) / np.hypot(sd, 120)
        print(f"{name}, sector {s}: target {d:.0f} ppm; {len(n)} comparison stars {med:.0f} +/- {sd:.0f} ppm; {sig:.1f} sigma below a 1690 ppm dip")
        out.append(dict(period=name, sector=s, target_ppm=round(float(d)), comparison_median_ppm=round(float(med)), comparison_scatter_ppm=round(float(sd)), sigma_below_dip=round(float(sig), 1)))
    json.dump(out, open("flagged_results.json", "w"), indent=1)
