"""Recover the two transit signals of EPIC 212660162 (5.026 and 22.979 days) from public K2 light curves.

Downloads the EVEREST v2 and K2SFF light curves of Campaigns 6 and 17 from MAST, averages the two reductions,
removes slow trends, and runs a Box Least Squares search on both campaigns together, before and after removing
the first signal. Then measures every transit. Needs numpy and astropy. Run: python check_signal.py
Writes folded_light_curves.csv and transit_depths.csv next to this script.
"""
import urllib.request
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares

EPIC, CAMPAIGNS = "212660162", ("06", "17")
SIGNALS = {"01": (22.97933, 2925.2969, 5.6 / 24), "02": (5.025848, 2880.5753, 3.9 / 24)}   # period, mid-transit (BJD_TDB - 2454833), duration; days
BASE = "https://archive.stsci.edu/hlsps"
HERE = Path(__file__).resolve().parent


def load(url, columns, extension):
    path = HERE / url.rsplit("/", 1)[1]
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(url, timeout=120).read())
    with fits.open(path) as h:
        return [np.array(h[extension].data[c], dtype=float) for c in columns]


def from_transit(t, name):
    p, t0, _ = SIGNALS[name]
    return (t - t0 + p / 2) % p - p / 2


def inside(t, name, margin=0.02):
    return np.abs(from_transit(t, name)) < SIGNALS[name][2] / 2 + margin


def flatten(t, f):
    """Divide by a 1.5-day running median that ignores both signals, then drop outliers."""
    good = np.isfinite(t) & np.isfinite(f)
    t, f = t[good], f[good] / np.nanmedian(f[good])
    out = ~(inside(t, "01") | inside(t, "02"))
    median = np.array([np.median(f[out][np.abs(t[out] - x) < 0.75]) for x in t[out]])
    y = f / np.interp(t, t[out], median) - 1
    keep = np.abs(y) < 4 * 1.4826 * np.median(np.abs(y - np.median(y)))
    return t[keep], y[keep]


def search(t, y, e, label):
    periods = np.exp(np.arange(np.log(3), np.log(35), 0.25 * (4 / 24) / np.ptp(t)))
    r = BoxLeastSquares(t, y, e).power(periods, [3.5 / 24, 5.5 / 24], objective="snr")
    i = int(np.argmax(r.power))
    print(f"{label}: strongest period {r.period[i]:.4f} d, S/N {r.depth_snr[i]:.1f}, depth {1e6 * r.depth[i]:.0f} ppm ({len(periods)} periods tried)")


curves = []
for c in CAMPAIGNS:
    d = f"c{c}/{EPIC[:4]}00000/{EPIC[4:]}"
    te, fe, q = load(f"{BASE}/everest/v2/{d}/hlsp_everest_k2_llc_{EPIC}-c{c}_kepler_v2.0_lc.fits", ("TIME", "FLUX", "QUALITY"), 1)
    ts, fs = load(f"{BASE}/k2sff/{d}/hlsp_k2sff_k2_lightcurve_{EPIC}-c{c}_kepler_v1_llc.fits", ("T", "FCOR"), "BESTAPER")
    te, fe = flatten(np.where(q == 0, te, np.nan), fe)
    ts, fs = flatten(ts, fs)
    j = np.clip(np.searchsorted(te, ts), 1, len(te) - 1)
    j -= np.abs(te[j - 1] - ts) < np.abs(te[j] - ts)
    same = np.abs(te[j] - ts) < 0.005
    y = 0.5 * (fs[same] + fe[j[same]])
    curves.append((ts[same], y, np.full(same.sum(), 1.4826 * np.median(np.abs(y - np.median(y))))))
t, y, e = (np.concatenate(x) for x in zip(*curves))
search(t, y, e, "Both campaigns")
for a, b in (("01", "02"), ("02", "01")):
    g = ~inside(t, a)
    search(t[g], y[g], e[g], f"Signal {a} removed")
g = ~(inside(t, "01") | inside(t, "02"))
search(t[g], y[g], e[g], "Both removed")

folded, depths = [], []
for name, other in (("01", "02"), ("02", "01")):
    p, t0, dur = SIGNALS[name]
    step = 1.0 if name == "01" else 0.5
    clean = ~inside(t, other)
    hours = from_transit(t, name) * 24
    for a in np.arange(-12, 12, step):
        g = clean & (hours >= a) & (hours < a + step)
        folded.append((int(name), a + step / 2, 1e6 * y[g].mean(), 1e6 * y[g].std(ddof=1) / np.sqrt(g.sum()), g.sum()))
    rows = []
    for c, (tc, yc, ec) in zip(CAMPAIGNS, curves):
        n = np.round((tc - t0) / p)
        near, ok = np.abs(from_transit(tc, name)), ~inside(tc, other)
        for k in np.unique(n):
            a, b = yc[ok & (n == k) & (near < 0.42 * dur)], yc[ok & (n == k) & (near > 0.6 * dur) & (near < 2 * dur)]
            if len(a) >= 3 and len(b) >= 4:
                rows.append((int(name), int(c), k, t0 + k * p + 2454833, 1e6 * (b.mean() - a.mean()), 1e6 * ec[0] * np.sqrt(1 / len(a) + 1 / len(b))))
    depths += rows
    r = np.array(rows)
    for label, g in (("all", r[:, 1] > 0), ("Campaign 6", r[:, 1] == 6), ("Campaign 17", r[:, 1] == 17), ("odd", r[:, 2] % 2 == 1), ("even", r[:, 2] % 2 == 0)):
        w = 1 / r[g, 5] ** 2
        print(f"Signal {name}, {label} transits: {np.sum(w * r[g, 4]) / w.sum():.0f} +- {w.sum() ** -0.5:.0f} ppm ({g.sum()})")
np.savetxt(HERE / "folded_light_curves.csv", folded, delimiter=",", fmt=["%02d", "%.2f", "%.1f", "%.1f", "%d"], comments="",
           header="signal,hours_from_mid_transit,flux_change_ppm,error_ppm,exposures")
np.savetxt(HERE / "transit_depths.csv", depths, delimiter=",", fmt=["%02d", "%d", "%d", "%.4f", "%.0f", "%.0f"], comments="",
           header="signal,campaign,transit_number,mid_transit_bjd_tdb,depth_ppm,error_ppm")