"""Recover two further transit signals of EPIC 211506851 (3.388 and 6.859 days) from public K2 Campaign 18 light curves.

Downloads the EVEREST v2 and K2SFF light curves from MAST, removes slow trends, cuts out the transits of the known
candidate EPIC 211506851.01 (10.544 days), and runs a Box Least Squares search on the average of both reductions
and on each of them. Needs numpy and astropy. Run: python check_signal.py
Writes folded_light_curves.csv and transit_depths.csv next to this script.
"""
import urllib.request
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares

EPIC, C = "211506851", "18"
# period, mid-transit (BJD_TDB - 2454833), duration; days
SIGNALS = {"01": (10.5445, 3437.918, 2.6 / 24), "02": (3.3876, 3443.581, 2.6 / 24), "03": (6.8587, 3442.346, 3.2 / 24)}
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
    """Divide by a 1.2-day running median that ignores all three signals, then drop outliers."""
    good = np.isfinite(t) & np.isfinite(f)
    t, f = t[good], f[good] / np.nanmedian(f[good])
    out = ~(inside(t, "01") | inside(t, "02") | inside(t, "03"))
    median = np.array([np.median(f[out][np.abs(t[out] - x) < 0.6]) for x in t[out]])
    y = f / np.interp(t, t[out], median) - 1
    keep = (np.abs(y) < 4 * 1.4826 * np.median(np.abs(y - np.median(y)))) | (inside(t, "01") & (y < 0))
    return t[keep], y[keep]


def noise(y):
    return 1.4826 * np.median(np.abs(y - np.median(y)))


def search(t, y, label):
    periods = np.exp(np.arange(np.log(1), np.log(12), 0.25 * (2.5 / 24) / np.ptp(t)))
    r = BoxLeastSquares(t, y, np.full(len(t), noise(y))).power(periods, [1.5 / 24, 2.5 / 24, 3.5 / 24], objective="snr")
    i = int(np.argmax(r.power))
    print(f"{label}: strongest period {r.period[i]:.3f} d, S/N {r.depth_snr[i]:.1f}, depth {1e6 * r.depth[i]:.0f} ppm ({len(periods)} periods tried)")


d = f"c{C}/{EPIC[:4]}00000/{EPIC[4:]}"
te, fe, q = load(f"{BASE}/everest/v2/{d}/hlsp_everest_k2_llc_{EPIC}-c{C}_kepler_v2.0_lc.fits", ("TIME", "FLUX", "QUALITY"), 1)
ts, fs = load(f"{BASE}/k2sff/{d}/hlsp_k2sff_k2_lightcurve_{EPIC}-c{C}_kepler_v1_llc.fits", ("T", "FCOR"), "BESTAPER")
te, fe = flatten(np.where((q.astype(int) & ~(1 << 24)) == 0, te, np.nan), fe)          # bit 25: EVEREST's own outlier flag, also set in deep transits
ts, fs = flatten(ts, fs)
j = np.clip(np.searchsorted(te, ts), 1, len(te) - 1)
j -= np.abs(te[j - 1] - ts) < np.abs(te[j] - ts)
same = np.abs(te[j] - ts) < 0.005
curves = {"Average": (ts[same], 0.5 * (fs[same] + fe[j[same]])), "EVEREST": (te, fe), "K2SFF": (ts, fs)}
for label, (t, y) in curves.items():
    left = ~inside(t, "01") & (t < 3468.4)          # the last day of the campaign has a pointing drift in K2SFF
    search(t[left], y[left], f"{label}, 10.54 d removed")
    for a in ("02", "03"):
        g = left & ~inside(t, a)
        search(t[g], y[g], f"{label}, {SIGNALS[a][0]:.2f} d also removed")
    g = left & ~inside(t, "02") & ~inside(t, "03")
    search(t[g], y[g], f"{label}, all three removed")

t, y = curves["Average"]
folded, depths = [], []
for name in SIGNALS:
    p, t0, dur = SIGNALS[name]
    clean = ~np.any([inside(t, o) for o in SIGNALS if o != name], axis=0)
    hours = from_transit(t, name) * 24
    for a in np.arange(-10, 10, 0.5):
        g = clean & (hours >= a) & (hours < a + 0.5)
        if g.sum() > 2:
            folded.append((int(name), a + 0.25, 1e6 * y[g].mean(), 1e6 * noise(y) / np.sqrt(g.sum()), g.sum()))
    n, near, rows = np.round((t - t0) / p), np.abs(from_transit(t, name)), []
    for k in np.unique(n):
        a, b = y[clean & (n == k) & (near < 0.4 * dur)], y[clean & (n == k) & (near > 0.6 * dur) & (near < 2.5 * dur)]
        if len(a) >= 2 and len(b) >= 4:
            rows.append((int(name), k, t0 + k * p + 2454833, 1e6 * (b.mean() - a.mean()), 1e6 * noise(y) * np.sqrt(1 / len(a) + 1 / len(b))))
    depths += rows
    r = np.array(rows)
    for label, g in (("all", r[:, 0] > 0), ("first half", r[:, 2] < 2458277), ("second half", r[:, 2] >= 2458277), ("odd", r[:, 1] % 2 == 1), ("even", r[:, 1] % 2 == 0)):
        w = 1 / r[g, 4] ** 2
        print(f"Signal {name}, {label} transits: {np.sum(w * r[g, 3]) / w.sum():.0f} +- {w.sum() ** -0.5:.0f} ppm ({g.sum()})")
np.savetxt(HERE / "folded_light_curves.csv", folded, delimiter=",", fmt=["%02d", "%.2f", "%.1f", "%.1f", "%d"], comments="",
           header="signal,hours_from_mid_transit,flux_change_ppm,error_ppm,exposures")
np.savetxt(HERE / "transit_depths.csv", depths, delimiter=",", fmt=["%02d", "%d", "%.4f", "%.0f", "%.0f"], comments="",
           header="signal,transit_number,mid_transit_bjd_tdb,depth_ppm,error_ppm")