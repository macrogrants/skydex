"""Roman WFI18 catalogue positions minus Gaia DR3 (proper motion applied to 2026.82).
Usage: python3 gaia_check.py DIR, where DIR holds the program 1020 L4 files
r010200[34]003*_wfi18_*_cat.parquet from stpubdata.s3.amazonaws.com/roman/public/1020/L4/."""
import glob, os, sys
import numpy as np, pandas as pd
g = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gaia_stars.csv"))
cd, dt = np.cos(np.radians(26.52)), 2026.82 - 2016
R = (g.ra_deg_2016 + g.pmra_masyr*dt/3.6e6/cd).values; D = (g.dec_deg_2016 + g.pmdec_masyr*dt/3.6e6).values
rows = []
for fn in sorted(glob.glob(os.path.join(sys.argv[1], "*_wfi18_*_cat.parquet"))):
    stem = os.path.basename(fn)[:-len("_cat.parquet")]
    c = pd.read_parquet(fn, columns=["ra_centroid_win", "dec_centroid_win"]).values
    for i in range(len(g)):
        x, y = (c[:, 0] - R[i])*cd*3600, (c[:, 1] - D[i])*3600
        r = np.hypot(x, y); j = np.nanargmin(r)
        if r[j] < .3: rows.append((stem, stem[-4:].upper(), i, x[j], y[j]))
o = pd.DataFrame(rows, columns=["exposure", "filter", "star", "east_as", "north_as"])
print(f"{o.exposure.nunique()} exposures, {o.star.nunique()} stars, {len(o)} matches; median offsets in arcsec")
print(o.groupby("filter").agg(exposures=("exposure", "nunique"), stars=("star", "nunique"), east=("east_as", "median"), north=("north_as", "median")).round(4).to_string())
