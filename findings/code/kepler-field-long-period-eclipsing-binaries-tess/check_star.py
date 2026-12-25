#!/usr/bin/env python3
"""Stacked TESS eclipse test for one star of catalog.csv, from public data.

Downloads 9x9 TESScut cutouts, averages every predicted eclipse, and compares that average with the same
average at all other orbital phases. Needs numpy, pandas and astropy.
Usage: python3 check_star.py [source_id] [--period-of other_source_id]
--period-of folds the star on another star's orbit, as a false-alarm control.
"""
import io, json, sys, time, zipfile, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from astropy.io import fits

args = [a for a in sys.argv[1:] if not a.startswith("--")]
cat = pd.read_csv(Path(__file__).with_name("catalog.csv")).set_index("source_id")
star = int(args[0]) if args else 2126613100540607360
orbit = int(args[1]) if "--period-of" in sys.argv else star
r, o = cat.loc[star], cat.loc[orbit]
API = "https://mast.stsci.edu/tesscut/api/v0.1/"
sectors = [int(x["sector"]) for x in json.load(urllib.request.urlopen(f"{API}sector?ra={r.ra_deg}&dec={r.dec_deg}", timeout=120))["results"]]


def cutouts(sector):
    q = urllib.parse.urlencode(dict(ra=r.ra_deg, dec=r.dec_deg, y=9, x=9, units="px", sector=sector))
    for wait in (5, 20, 0):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(API + "astrocut?" + q, timeout=300).read()))
            return [z.read(n) for n in z.namelist()]
        except Exception as err:
            last = err
            time.sleep(wait)
    print(f"sector {sector} not downloaded: {last}")
    return []


with ThreadPoolExecutor(4) as pool:
    files = [f for group in pool.map(cutouts, sectors) for f in group]

c = r.bp_rp  # expected flux from the star's own TESS magnitude (Gaia colour relation), 80% inside 3x3 pixels
tmag = r.G_mag - 0.00522555 * c**3 + 0.0891337 * c**2 - 0.633923 * c + 0.0324473
expect = 0.8 * 10 ** (0.4 * (20.44 - tmag))
S = []
for raw in files:
    with fits.open(io.BytesIO(raw)) as h:
        d = h[1].data
        t, F = d["TIME"] + 56999.5, d["FLUX"]
        k = np.isfinite(t) & (d["QUALITY"] == 0) & np.isfinite(F[:, 4, 4])
        t, F = t[k], F[k]
    if len(t) < 300:
        continue
    y = F[:, 3:6, 3:6].sum((1, 2)) - 9 * np.nanpercentile(F.reshape(len(F), -1), 20, axis=1)
    s = pd.Series(y).groupby(np.round(t * 48).astype(int)).median()
    e = (s - s.rolling(97, center=True, min_periods=20).median()).values
    sc = 1.4826 * np.nanmedian(abs(e - np.nanmedian(e)))
    g = np.isfinite(e)
    if np.isfinite(sc) and sc > 0 and g.sum() > 100:
        S.append((s.index.values[g] / 48.0, e[g], sc))
med = np.median([s[2] for s in S])
S = [s for s in S if 0.33 * med < s[2] < 3 * med]
X = np.concatenate([s[0] for s in S])
E = np.concatenate([np.clip(s[1], -25 * s[2], 6 * s[2]) for s in S])
V = np.concatenate([np.full(len(s[0]), s[2] ** -2.0) for s in S])
P, w = o.period_d, o.window_h / 48.0
ph = (X - o.epoch_mjd + P / 2) % P - P / 2


def depth(at):
    k = abs((ph - at + P / 2) % P - P / 2) < w
    if k.sum() < 6:
        return np.nan, np.nan
    return -(E[k] * V[k]).sum() / V[k].sum(), V[k].sum() ** -0.5


d0, e0 = depth(0.0)
sep = o.secondary_phase * P if np.isfinite(o.secondary_phase) else 0.0
ref = []
for a in np.arange(-P / 2, P / 2, 0.03):
    if min(abs(a), abs((a - sep + P / 2) % P - P / 2), abs((a + sep + P / 2) % P - P / 2)) > 0.6:
        d, e = depth(a)
        ref.append(d / e)
ref = np.array(ref)[np.isfinite(ref)]
m = np.median(ref)
rs = 1.4826 * np.median(abs(ref - m))
n = len(set(np.round((X[abs(ph) < w] - o.epoch_mjd) / P)))
print(f"Gaia DR4 {star}: {len(S)} sectors, {n} predicted eclipses observed, P = {P} d" + ("" if orbit == star else f" (control orbit of {orbit})"))
print(f"depth {d0 / expect:.3f}, {(d0 / e0 - m) / rs:.1f} sigma, {100 * np.mean(ref >= d0 / e0):.2f}% of other phases as deep")
print(f"catalogue: depth {r.tess_depth}, {r.tess_sigma} sigma")
