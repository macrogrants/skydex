"""Channel A step 1d: sky area of the CLEAN footprint split by Galactic latitude zone (amendment A9):
MAIN |b| >= 11 deg, LOWLAT 5 <= |b| < 11, and |b| < 5. Same grid as a03 (0.01 deg). The 0.15 deg M13 core circle is
removed. Output: area_by_zone.csv"""
import sys, numpy as np, pandas as pd
from astropy.coordinates import SkyCoord; import astropy.units as u
sys.path.insert(0, "code/dyson"); from a_lib import *
P = pd.read_csv(OUT + "/pointings.csv"); g = P[P.region == "CLEAN"]; F = Footprint(g); step = 0.01; pts = set()
for r in g.itertuples():
    cd = max(np.cos(np.radians(r.dec1)), 0.1)
    for dd in np.arange(np.floor((r.dec1 - 0.75) / step), np.ceil((r.dec1 + 0.75) / step)):
        dec = dd * step
        if abs(dec) > 89.9: continue
        sa = step / max(np.cos(np.radians(dec)), 0.01); sa = 360.0 / max(1, round(360.0 / sa))
        for aa in np.arange(np.floor((r.ra1 - 0.75 / cd) / sa), np.ceil((r.ra1 + 0.75 / cd) / sa)): pts.add((int(dd), int(aa) % int(round(360 / sa)), sa))
pts = np.array(list(pts)); dec = pts[:, 0] * step; ra = pts[:, 1] * pts[:, 2]; n, ip, idet = F.cover(ra, dec); w = step * pts[:, 2] * np.cos(np.radians(dec))
b = np.abs(SkyCoord(ra * u.deg, dec * u.deg).galactic.b.deg); m13 = sep_arcsec(ra, dec, 250.4235, 36.4613) < 0.15 * 3600; rows = []
for nm, k in (("MAIN |b|>=11", b >= 11), ("LOWLAT 5<=|b|<11", (b >= 5) & (b < 11)), ("|b|<5", b < 5), ("ALL CLEAN", b >= 0)):
    k = k & ~m13; rows.append(dict(zone=nm, area_deg2=round(w[k & (n > 0)].sum(), 2), area_2plus_deg2=round(w[k & (n > 1)].sum(), 2), n_pointings_touching=int(len(np.unique(ip[k & (n > 0)])))))
R = pd.DataFrame(rows); R.to_csv(OUT + "/area_by_zone.csv", index=False); print(R.to_string(index=False)); print("M13 circle removed: %.3f deg2" % w[m13 & (n > 0)].sum())
