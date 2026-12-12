"""Channel A step 1c: sky area of the CLEAN imaging footprint (grid count) and the list of query cells (2 deg RA x 1 deg Dec,
on a fixed grid) that touch it. Also area per region label."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import *
P = pd.read_csv(OUT + "/pointings.csv"); rows = []; cells = set()
for reg, g in P.groupby("region"):
    F = Footprint(g); area = 0.0; step = 0.01
    # grid over bounding boxes of 1.2 deg around each pointing, de-duplicated on a global lattice
    pts = set()
    for r in g.itertuples():
        cd = max(np.cos(np.radians(r.dec1)), 0.1)
        for dd in np.arange(np.floor((r.dec1 - 0.75) / step), np.ceil((r.dec1 + 0.75) / step)):
            dec = dd * step
            if abs(dec) > 89.9: continue
            sa = step / max(np.cos(np.radians(dec)), 0.01); sa = 360.0 / max(1, round(360.0 / sa))   # per-declination RA step, integer number per circle
            for aa in np.arange(np.floor((r.ra1 - 0.75 / cd) / sa), np.ceil((r.ra1 + 0.75 / cd) / sa)): pts.add((int(dd), int(aa) % int(round(360 / sa)), sa))
    pts = np.array(list(pts)); dec = pts[:, 0] * step; ra = pts[:, 1] * pts[:, 2]; n, ip, idet = F.cover(ra, dec); cov = n > 0
    area = (step * pts[cov, 2] * np.cos(np.radians(dec[cov]))).sum()
    rows.append(dict(region=reg, n_pointings=len(g), area_deg2=round(area, 2), area_2plus_deg2=round((step * pts[n > 1, 2] * np.cos(np.radians(dec[n > 1]))).sum(), 2)))
    if reg in ("CLEAN", "ORION", "SMC"):
        for a, d in zip(ra[cov], dec[cov]): cells.add((reg, int(np.floor(a / 2)) * 2, int(np.floor(d))))
print(pd.DataFrame(rows).to_string(index=False)); pd.DataFrame(rows).to_csv(OUT + "/area_by_region.csv", index=False)
c = pd.DataFrame(sorted(cells), columns=["region", "ra0", "dec0"]); c.to_csv(OUT + "/query_cells.csv", index=False); print(len(c), "query cells"); print(c.groupby("region").size())
