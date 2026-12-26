"""Recover the 1.653-day transit signal of EPIC 212560750 from public K2 light curves.

Downloads the EVEREST v2 and K2SFF light curves of Campaigns 6 and 17 from MAST, averages the two reductions,
removes slow trends, and runs a Box Least Squares search on each campaign alone and on both together.
Needs numpy and astropy. Run: python check_signal.py
Writes folded_light_curve.csv and transit_depths.csv next to this script.
"""
import urllib.request
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares

EPIC, CAMPAIGNS = "212560750", ("06", "17")
P0, T0, DUR = 1.6530589, 2386.5148, 2.3 / 24          # days; T0 is BJD_TDB - 2454833
BASE = "https://archive.stsci.edu/hlsps"
HERE = Path(__file__).resolve().parent


def load(url, columns, extension):
    path = HERE / url.rsplit("/", 1)[1]
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(url, timeout=120).read())
    with fits.open(path) as h:
        return [np.array(h[extension].data[c], dtype=float) for c in columns]


def running_median(t, f, width):
    return np.array([np.median(f[np.abs(t - x) < width / 2]) for x in t])


def flatten(t, f):
    """Divide by a running median that ignores the transits (window 1 day), then drop outliers."""
    good = np.isfinite(t) & np.isfinite(f)
    t, f = t[good], f[good] / np.nanmedian(f[good])
    out = np.abs((t - T0 + P0 / 2) % P0 - P0 / 2) > DUR / 2 + 0.02
    trend = np.interp(t, t[out], running_median(t[out], f[out], 1.0))
    y = f / trend - 1
    s = 1.4826 * np.median(np.abs(y - np.median(y)))
    keep = np.abs(y) < 4 * s
    return t[keep], y[keep]


def search(t, y, label):
    periods = np.exp(np.arange(np.log(1.2), np.log(5.0), 0.25 * DUR / np.ptp(t)))
    r = BoxLeastSquares(t, y, np.full(len(t), np.std(y))).power(periods, [1.5 / 24, 2.3 / 24, 3 / 24], objective="snr")
    i = int(np.argmax(r.power))
    print(f"{label}: strongest period {r.period[i]:.5f} d, S/N {r.depth_snr[i]:.1f}, depth {1e6 * r.depth[i]:.0f} ppm ({len(periods)} periods tried)")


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
    curves.append((ts[same], 0.5 * (fs[same] + fe[j[same]])))
    search(*curves[-1], f"Campaign {int(c)}")
t, y = (np.concatenate(x) for x in zip(*curves))
search(t, y, "Both campaigns")

phase = ((t - T0 + P0 / 2) % P0 - P0 / 2) * 24
rows = []
for a in np.arange(-7.5, 7.5, 0.5):
    v = y[(phase >= a) & (phase < a + 0.5)]
    rows.append((a + 0.25, 1e6 * v.mean(), 1e6 * v.std(ddof=1) / np.sqrt(len(v)), len(v)))
np.savetxt(HERE / "folded_light_curve.csv", rows, delimiter=",", fmt=["%.2f", "%.1f", "%.1f", "%d"], comments="",
           header="hours_from_mid_transit,flux_change_ppm,error_ppm,exposures")

rows = []
for c, (tc, yc) in zip(CAMPAIGNS, curves):
    n = np.round((tc - T0) / P0)
    dt = np.abs(tc - T0 - n * P0)
    for k in np.unique(n):
        a, b = yc[(n == k) & (dt < DUR / 2)], yc[(n == k) & (dt > DUR / 2 + 0.02) & (dt < DUR * 2)]
        if len(a) >= 3 and len(b) >= 4:
            s = 1.4826 * np.median(np.abs(yc - np.median(yc)))
            rows.append((int(c), k, T0 + k * P0 + 2454833, 1e6 * (b.mean() - a.mean()), 1e6 * s * np.sqrt(1 / len(a) + 1 / len(b))))
np.savetxt(HERE / "transit_depths.csv", rows, delimiter=",", fmt=["%d", "%d", "%.4f", "%.0f", "%.0f"], comments="",
           header="campaign,transit_number,mid_transit_bjd_tdb,depth_ppm,error_ppm")
r = np.array(rows)
for name, g in (("odd", r[:, 1] % 2 == 1), ("even", r[:, 1] % 2 == 0)):
    w = 1 / r[g, 4] ** 2
    print(f"{name} transits: {np.sum(w * r[g, 3]) / w.sum():.0f} +- {w.sum() ** -0.5:.0f} ppm ({g.sum()})")