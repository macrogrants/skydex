"""Precise positions: the UHS counterpart chosen by uhs_colors.py (brightest K within 2" of the WISE position)."""
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
xyz = lambda a, d: np.c_[np.cos(np.radians(d)) * np.cos(np.radians(a)), np.cos(np.radians(d)) * np.sin(np.radians(a)), np.sin(np.radians(d))]
D = pd.read_csv("results/census_periods3.csv"); U = pd.read_csv("cache/deblend/uhs.csv", skipinitialspace=True); U = U.mask(U < -1e6); T = cKDTree(xyz(U.ra, U.dec)); o = []
for c, r, d in zip(D.cid, D.ra, D.dec):
    i = T.query_ball_point(xyz(r, d)[0], 2 / 206265.)
    if not i: continue
    g = U.iloc[i]; m = g.kAperMag3.fillna(g.hAperMag3 - .15).fillna(g.jAperMag3 - .8)
    if m.notna().any(): k = m.idxmin(); o.append((c, g.ra[k], g.dec[k]))
o = pd.DataFrame(o, columns=["cid", "ra", "dec"]); o.to_csv("samenight/targets.csv", index=False); print(len(o), "of", len(D))
