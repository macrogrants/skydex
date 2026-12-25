"""Measures every dip of Marion-4 b and c (EPIC 211904757) in three versions of the K2 light.

light_curve.csv: time (BJD, TDB), K2 campaign, and the brightness of the star divided by its slow changes,
from our own photometry of the raw pixels, from EVEREST and from K2SFF. Needs numpy and pandas."""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PLANETS = {"c": (75.665788, 2458134.9644, 3.54), "b": (26.671380, 2458101.6792, 1.49)}  # year (days), one mid-transit (BJD), length (hours)
COSMIC_RAY = 2458134.94942  # exposure in the second dip of c in which a cosmic ray hit one pixel of the star


def dip(t, y, sigma, tc, hours):
    """depth of one dip in ppm against a straight line through the light on both sides"""
    x = (t - tc) * 24
    inside = np.abs(x) < 0.4 * hours
    beside = (np.abs(x) > 0.65 * hours + 0.25) & (np.abs(x) < 0.65 * hours + 8)
    if inside.sum() < max(2, 0.5 * 0.8 * hours / 0.4904) or (beside & (x < 0)).sum() < 5 or (beside & (x > 0)).sum() < 5:
        return None
    line = np.polyval(np.polyfit(x[beside], y[beside], 1), x[inside])
    return 1e6 * np.mean(line - y[inside]), 1e6 * sigma * np.sqrt(1 / inside.sum() + 1 / beside.sum())


def main():
    d = pd.read_csv(os.path.join(HERE, "light_curve.csv"))
    for name, (year, t0, hours) in PLANETS.items():
        print(f"Marion-4 {name}: year {year} days")
        for column in ("flux", "flux_everest", "flux_k2sff"):
            rows = []
            for campaign, g in d.groupby("campaign"):
                g = g[g[column].notna()]
                if column != "flux_k2sff":
                    g = g[np.abs(g.time_bjd - COSMIC_RAY) > 0.001]
                t, y = g.time_bjd.values, g[column].values
                away = np.ones(len(t), bool)
                for p, z, h in PLANETS.values():
                    away &= np.abs((t - z + p / 2) % p - p / 2) * 24 > h
                sigma = 1.4826 * np.median(np.abs(y[away] - np.median(y[away])))
                for n in range(int(np.ceil((t[0] - t0) / year)), int(np.floor((t[-1] - t0) / year)) + 1):
                    r = dip(t, y, sigma, t0 + n * year, hours)
                    if r:
                        rows.append((campaign, t0 + n * year) + r)
            w = np.array([1 / r[3] ** 2 for r in rows])
            depth = np.array([r[2] for r in rows])
            mean = (w * depth).sum() / w.sum()
            print(f"  {column:13s}", "; ".join(f"C{c} {tc:.2f}: {a:.0f} +- {e:.0f}" for c, tc, a, e in rows))
            print(f"  {'':13s} all dips together: {mean:.0f} +- {w.sum() ** -0.5:.0f} ppm, {mean * w.sum() ** 0.5:.1f} sigma")


if __name__ == "__main__":
    main()
