"""Drift of an asteroid across the scan (mas/s) from positions in gaiadr4.sso_observation alone, no orbit needed.
Works where Gaia saw the same asteroid again within 0.02 to 0.3 days. usage: python drift.py sample.csv   (compares with the drift from the orbit)"""
import sys
import numpy as np, pandas as pd

d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else 'sample.csv').sort_values(['number', 'epoch']).reset_index(drop=True)
MAS_S = 3.6e6 / 86400                                                  # degrees per day to mas/s


def speed(a, b):
    """mean speed on the sky from a to b, east and north"""
    dt = (b.epoch - a.epoch).where((a.number == b.number) & (b.epoch - a.epoch).between(.02, .3))
    return ((b.ra - a.ra + 540) % 360 - 180) * np.cos(np.radians(a.dec)) / dt * MAS_S, (b.dec - a.dec) / dt * MAS_S


e1, n1 = speed(d, d.shift(-1)); e0, n0 = speed(d.shift(1), d)
east, north = pd.concat([e1, e0], axis=1).mean(axis=1), pd.concat([n1, n0], axis=1).mean(axis=1)
psi = np.radians(d.position_angle_scan)
d['drift_from_positions'] = -np.cos(psi) * east + np.sin(psi) * north
x = (d.drift_from_positions - d.drift).dropna()
print(f'{len(x)} of {len(d)} transits have a neighbour; difference from the orbit drift: median {x.median():.3f}, 98% within {x.abs().quantile(.98):.2f} mas/s')
