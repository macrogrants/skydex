"""Recover the transit signal of EPIC 212677128 (1.049 days) from public K2 Campaign 06 light curves.

Downloads the EVEREST v2 and K2SFF light curves from MAST, removes slow trends, and runs a Box Least Squares search on
the average of both reductions and on each of them. Needs numpy and astropy. Run: python check_signal.py
Writes folded_light_curve.csv and transit_depths.csv next to this script.
"""
import urllib.request
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares

EPIC, C = "212677128", "06"
P, T0, DUR = 1.04887, 2385.6306, 1.5 / 24   # period, mid-transit (BJD_TDB - 2454833), duration; days
BASE = "https://archive.stsci.edu/hlsps"
HERE = Path(__file__).resolve().parent


def load(url, columns, extension):
    path = HERE / url.rsplit("/", 1)[1]
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(url, timeout=120).read())
    with fits.open(path) as h:
        return [np.array(h[extension].data[c], dtype=float) for c in columns]


def from_transit(t):
    return (t - T0 + P / 2) % P - P / 2


def inside(t, margin=0.02):
    return np.abs(from_transit(t)) < DUR / 2 + margin


def noise(y):
    return 1.4826 * np.median(np.abs(y - np.median(y)))


def flatten(t, f):
    """Divide by a 1.2-day running median that ignores the signal, then drop outliers."""
    good = np.isfinite(t) & np.isfinite(f)
    t, f = t[good], f[good] / np.nanmedian(f[good])
    out = ~inside(t)
    median = np.array([np.median(f[out][np.abs(t[out] - x) < 0.6]) for x in t[out]])
    y = f / np.interp(t, t[out], median) - 1
    keep = np.abs(y) < 4 * noise(y)
    return t[keep], y[keep]


def search(t, y, label):
    periods = np.exp(np.arange(np.log(0.6), np.log(20), 0.25 * DUR / np.ptp(t)))
    r = BoxLeastSquares(t, y, np.full(len(t), noise(y))).power(periods, [1.5 / 24, 2.5 / 24, 3.5 / 24], objective="snr")
    i = int(np.argmax(r.power))
    print(f"{label}: strongest period {r.period[i]:.4f} d, S/N {r.depth_snr[i]:.1f}, depth {1e6 * r.depth[i]:.0f} ppm ({len(periods)} periods tried)")


d = f"c{C}/{EPIC[:4]}00000/{EPIC[4:]}"
te, fe, q = load(f"{BASE}/everest/v2/{d}/hlsp_everest_k2_llc_{EPIC}-c{C}_kepler_v2.0_lc.fits", ("TIME", "FLUX", "QUALITY"), 1)
ts, fs = load(f"{BASE}/k2sff/{d}/hlsp_k2sff_k2_lightcurve_{EPIC}-c{C}_kepler_v1_llc.fits", ("T", "FCOR"), "BESTAPER")
te, fe = flatten(np.where((q.astype(int) & ~(1 << 24)) == 0, te, np.nan), fe)          # bit 25: EVEREST's own outlier flag
ts, fs = flatten(ts, fs)
j = np.clip(np.searchsorted(te, ts), 1, len(te) - 1)
j -= np.abs(te[j - 1] - ts) < np.abs(te[j] - ts)
same = np.abs(te[j] - ts) < 0.005
curves = {"Average": (ts[same], 0.5 * (fs[same] + fe[j[same]])), "EVEREST": (te, fe), "K2SFF": (ts, fs)}
for label, (t, y) in curves.items():
    search(t, y, label)
    left = ~inside(t)
    search(t[left], y[left], f"{label}, signal removed")

t, y = curves["Average"]
hours, folded = from_transit(t) * 24, []
for a in np.arange(-10, 10, 0.5):
    g = (hours >= a) & (hours < a + 0.5)
    folded.append((a + 0.25, 1e6 * y[g].mean(), 1e6 * noise(y) / np.sqrt(g.sum()), g.sum()))
n, near, rows = np.round((t - T0) / P), np.abs(from_transit(t)), []
for k in np.unique(n):
    a, b = y[(n == k) & (near < 0.4 * DUR)], y[(n == k) & (near > 0.6 * DUR) & (near < 2.5 * DUR)]
    if len(a) >= 2 and len(b) >= 4:
        rows.append((k, T0 + k * P + 2454833, 1e6 * (b.mean() - a.mean()), 1e6 * noise(y) * np.sqrt(1 / len(a) + 1 / len(b))))
r = np.array(rows)
middle = r[:, 1].min() + np.ptp(r[:, 1]) / 2
for label, g in (("all", r[:, 0] > -1e9), ("first half", r[:, 1] <= middle), ("second half", r[:, 1] > middle), ("odd", r[:, 0] % 2 == 1), ("even", r[:, 0] % 2 == 0)):
    w = 1 / r[g, 3] ** 2
    print(f"{label} transits: {np.sum(w * r[g, 2]) / w.sum():.0f} +- {w.sum() ** -0.5:.0f} ppm ({g.sum()})")
np.savetxt(HERE / "folded_light_curve.csv", folded, delimiter=",", fmt=["%.2f", "%.1f", "%.1f", "%d"], comments="",
           header="hours_from_mid_transit,flux_change_ppm,error_ppm,exposures")
np.savetxt(HERE / "transit_depths.csv", rows, delimiter=",", fmt=["%d", "%.4f", "%.0f", "%.0f"], comments="",
           header="transit_number,mid_transit_bjd_tdb,depth_ppm,error_ppm")
