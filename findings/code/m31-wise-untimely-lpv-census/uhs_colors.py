"""UHS counterpart, predicted WISE blending and epoch-matched K for each census star.
K is single-epoch: K_mean = <W1> + (K - W1_model(t_K)), W1_model from the star's own NEOWISE+unTimely sinusoid.
Blending: neighbours within 9", K flux ratio x beam overlap exp(-r^2/4s^2). Output results/uhs_colors.csv"""
from pathlib import Path
import numpy as np, pandas as pd
B = Path(__file__).resolve().parents[1]; R = B / "results"; s = 6.1 / 2.355
D = pd.read_csv(R / "census_periods2.csv").set_index("cid"); U = pd.read_csv(B / "cache/deblend/uhs.csv", skipinitialspace=True); U = U.mask(U < -1e6)
from scipy.spatial import cKDTree
xyz = lambda a, d: np.c_[np.cos(np.radians(d)) * np.cos(np.radians(a)), np.cos(np.radians(d)) * np.sin(np.radians(a)), np.sin(np.radians(d))]
T = cKDTree(xyz(U.ra, U.dec)); out = []
for c, r in D.iterrows():
    i = np.array(T.query_ball_point(xyz(r.ra, r.dec)[0], 9 / 206265.)); 
    if len(i) == 0: out.append((c,)); continue
    g = U.iloc[i]; sep = np.hypot((g.ra - r.ra) * np.cos(np.radians(r.dec)), g.dec - r.dec) * 3600; m = g.kAperMag3.fillna(g.hAperMag3 - .15).fillna(g.jAperMag3 - .8)
    n = sep < 2
    if not n.any(): out.append((c, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan, len(g))); continue
    k = m[n].idxmin(); f = 10 ** (-.4 * (m - m[k])); o = m.index != k
    out.append((c, sep[k], g.jAperMag3[k], g.hAperMag3[k], g.kAperMag3[k], g.kAperMag3Err[k], g.epoch[k], len(g), (f * np.exp(-sep ** 2 / 4 / s ** 2))[o].sum(), n.sum(), g.pStar[k]))
E = pd.DataFrame(out, columns=["cid", "usep", "J", "H", "K", "eK", "uep", "nn9", "blendK", "n2as", "pStar"]).set_index("cid"); E = D.join(E); E["JK"] = E.J - E.K; E["KW1"] = E.K - E.w1; E["predK"] = -2.5 * np.log10(1 + E.blendK)
E.to_csv(R / "uhs_colors.csv"); F = E[(E.kind == "halo") & (E.mw_star.astype(str).str.lower() != "true") & (E.scan_r2 < .5) & (~E.yearly_alias.astype(bool))]
print("final", len(F), "UHS counterpart", F.K.notna().sum(), "J", F.J.notna().sum(), "H", F.H.notna().sum(), "JHK", F[["J", "H", "K"]].notna().all(axis=1).sum(), "median sep", round(F.usep.median(), 2)); print(F[["J", "H", "K", "JK", "KW1", "predK", "eK"]].describe().round(2).to_string())
print(np.histogram(F.JK.dropna(), np.arange(0, 6, .4))); print(F.uep.describe())
