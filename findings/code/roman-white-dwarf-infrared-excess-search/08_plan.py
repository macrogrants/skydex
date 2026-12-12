"""Which white dwarfs fall on which detector of which exposure (rule S1, geometric prediction; verified later against the catalogues).
-> work/wd/sample_parent.csv (catalogue rows with Pwd >= 0.5 predicted on >= 1 detector), work/wd/plan.parquet (one row per white dwarf x
exposure x detector, with the position at the exposure date), work/wd/plan_summary.txt"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd
from astropy.time import Time
g = pd.read_csv(W + "/gf21_raw.csv", low_memory=False)
num = ["RA_ICRS", "DE_ICRS", "Plx", "e_Plx", "Pwd", "density", "pmRA", "pmDE", "e_pmRA", "e_pmDE", "Gmag", "BPmag", "RPmag", "e_Gmag", "e_BPmag", "e_RPmag", "RUWE", "meanAV", "TeffH", "e_TeffH", "loggH", "e_loggH", "chisqH",
       "TeffHe", "e_TeffHe", "loggHe", "chisqHe", "rgeo", "brNflag", "E(BP/RP)Corr", "GmagCorr", "GMAG", "MassH"]
for c in num: g[c] = pd.to_numeric(g[c], errors="coerce")
print("catalogue rows around the pointings:", len(g), " Pwd>=0.75:", (g.Pwd >= 0.75).sum(), " 0.5<=Pwd<0.75:", ((g.Pwd >= 0.5) & (g.Pwd < 0.75)).sum())
g = g[g.Pwd >= 0.5].reset_index(drop=True); g["pmRA"] = g.pmRA.fillna(0); g["pmDE"] = g.pmDE.fillna(0)
p = pd.read_csv(W + "/pointings_cen.csv"); p["jyear"] = Time(list(p.start.values), format="isot", scale="utc").jyear
e = pd.read_parquet(W + "/exposures.parquet"); have = {k: set(v) for k, v in e.groupby("exp").det}
geom = geometry(); ra = g.RA_ICRS.values; dec = g.DE_ICRS.values; cd = np.cos(np.radians(dec)); rows = []
xyz = np.c_[cd * np.cos(np.radians(ra)), cd * np.sin(np.radians(ra)), np.sin(np.radians(dec))]
from scipy.spatial import cKDTree
tree = cKDTree(xyz); R = 2 * np.sin(np.radians(0.62) / 2)
for r in p.itertuples():
    c = np.radians([r.ra_cen, r.dec_cen]); idx = tree.query_ball_point([np.cos(c[1]) * np.cos(c[0]), np.cos(c[1]) * np.sin(c[0]), np.sin(c[1])], R)
    if not idx: continue
    idx = np.array(idx); dt = r.jyear - 2016.0
    de = dec[idx] + g.pmDE.values[idx] * dt / 3.6e6; al = ra[idx] + g.pmRA.values[idx] * dt / 3.6e6 / cd[idx]
    u, v = to_uv(al, de, r.ra_ref, r.dec_ref, r.roll_ref)
    for d, poly in geom.items():
        if d not in have.get(r.exp, ()): continue
        m = inside_poly(u, v, poly, -3.0)
        if m.any():
            mi = inside_poly(u[m], v[m], poly, 5.0)
            for k, a, b, ins in zip(idx[m], al[m], de[m], mi): rows.append((r.prog, r.visit, r.exp, r.filt, d, int(k), a, b, bool(ins), r.jyear, r.exptime))
pl = pd.DataFrame(rows, columns=["prog", "visit", "exp", "filt", "det", "iwd", "ra_ep", "dec_ep", "inside5", "jyear", "exptime"])
pl["wd"] = g.WDJname.values[pl.iwd.values]; pl["gaia"] = g.GaiaEDR3.values[pl.iwd.values]; pl.to_parquet(W + "/plan.parquet")
s = g.iloc[np.unique(pl.iwd.values)].copy(); s.insert(0, "iwd", s.index); s["sample"] = np.where(s.Pwd >= 0.75, "primary", "secondary"); s.to_csv(W + "/sample_parent.csv", index=False)
out = ["white dwarfs with Pwd>=0.5 predicted on a detector: %d (primary %d, secondary %d); rows (wd x exposure x detector): %d; distinct detector-exposure catalogues: %d" % (
    len(s), (s["sample"] == "primary").sum(), (s["sample"] != "primary").sum(), len(pl), len(pl.drop_duplicates(["exp", "det"])))]
pl["pri"] = (g.Pwd.values[pl.iwd.values] >= 0.75)
t = pl.groupby(["prog", "filt"]).agg(n_wd=("iwd", "nunique"), n_primary=("pri", lambda x: pl.loc[x.index[x.values], "iwd"].nunique()), n_detexp=("exp", lambda x: len(set(zip(x, pl.loc[x.index, "det"])))), med_exp_per_wd=("iwd", lambda x: x.value_counts().median())).reset_index()
out.append(t.to_string()); t2 = pl.groupby("prog").agg(n_wd=("iwd", "nunique"), n_primary=("pri", lambda x: pl.loc[x.index[x.values], "iwd"].nunique())).reset_index(); out.append(t2.to_string())
open(W + "/plan_summary.txt", "w").write("\n".join(out)); print("\n".join(out))
