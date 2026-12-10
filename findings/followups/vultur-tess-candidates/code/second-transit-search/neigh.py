#!/usr/bin/env python
"""neigh.py results.csv : per target, median difference-image sky position and TIC neighbours within 30 arcsec of it."""
import sys, csv, numpy as np, collections, warnings
warnings.filterwarnings("ignore")
from astroquery.mast import Catalogs
from astropy.coordinates import SkyCoord
import astropy.units as u
R = collections.defaultdict(list)
for r in csv.reader(open(sys.argv[1])): R[r[0]].append((float(r[12]), float(r[13]), r[1], float(r[10])))
for tic, v in R.items():
    ra = np.median([x[0] for x in v]); dec = np.median([x[1] for x in v]); c = SkyCoord(ra, dec, unit="deg")
    sc = [SkyCoord(x[0], x[1], unit="deg").separation(c).arcsec for x in v]
    print(f"== TIC {tic}: {len(v)} events; median diff position {ra:.5f} {dec:.5f}; per-sector scatter about median {np.round(sc,1)} arcsec; offsets from target {[x[3] for x in v]}")
    try:
        t = Catalogs.query_region(c, radius=35 * u.arcsec, catalog="TIC")
        t = t[np.array([str(x) != "--" and float(x) < 15.5 for x in t["Tmag"]])]
        t.sort("dstArcSec")
        for row in t[:10]: print(f"    TIC {row['ID']}  Tmag {float(row['Tmag']):.2f}  sep from diff position {float(row['dstArcSec']):.1f} arcsec  ra {float(row['ra']):.5f} dec {float(row['dec']):.5f} gaia {row['GAIA']}")
    except Exception as e: print("    TIC query FAILED:", e)
