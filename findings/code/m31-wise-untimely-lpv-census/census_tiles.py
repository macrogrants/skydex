"""Tile list for the full WISE-only LPV census around M31, plus control tiles.

Halo: unWISE tiles whose centre lies 1.5-8.0 deg from M31 (20-110 kpc), found by sampling a 0.6 deg
grid in the tangent plane and taking the tile that holds each grid point's nearest AllWISE source.
Controls: tiles at the same |b| with l mirrored (b > 0, l 112-130) and in the south far from M31/M33.
Output: results/census_fields.csv (field = tile name; same columns as pilot_fields.csv)
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tile_pilot import tile_for, M31

ROOT = Path(__file__).resolve().parents[1]

def centre(t):  # unWISE tile name: RRRR[p|m]DDD -> RA/10, Dec/10
    return int(t[:4]) / 10, (1 if t[4] == "p" else -1) * int(t[5:8]) / 10

pts = []
for x in np.arange(-8.4, 8.41, 0.6):
    for y in np.arange(-8.4, 8.41, 0.6):
        if 1.2 < np.hypot(x, y) < 8.3:
            c = M31.spherical_offsets_by(x * u.deg, y * u.deg); pts.append((c.ra.deg, c.dec.deg, "halo"))
for l in np.arange(112, 131, 1.2):
    for b in np.arange(18, 28, 1.2):
        c = SkyCoord(l=l * u.deg, b=b * u.deg, frame="galactic").icrs; pts.append((c.ra.deg, c.dec.deg, "control_mirror"))
for l in np.arange(86, 97, 1.2):
    for b in np.arange(-28, -18, 1.2):
        c = SkyCoord(l=l * u.deg, b=b * u.deg, frame="galactic").icrs; pts.append((c.ra.deg, c.dec.deg, "control_south"))
from concurrent.futures import ThreadPoolExecutor
def look(p):
    for _ in range(3):
        try: return tile_for(p[0], p[1])
        except Exception: pass
    return None
with ThreadPoolExecutor(8) as ex:
    tiles = list(ex.map(look, pts))
print(f"{len(pts)} grid points -> {len(set(tiles))} tiles ({tiles.count(None)} lookups failed)", flush=True)
rows, seen = [], set()
for (ra, dec, kind), t in zip(pts, tiles):
    if t is None or t in seen: continue
    seen.add(t)
    tra, tdec = centre(t); c = SkyCoord(tra * u.deg, tdec * u.deg)
    sep = c.separation(M31).deg
    k = kind if kind != "halo" else ("halo" if 1.5 <= sep <= 8.0 else None)
    if k is None: continue
    rows.append(dict(field=t, ra=tra, dec=tdec, kind=k, l=c.galactic.l.deg, b=c.galactic.b.deg,
                     sep_M31_deg=sep, proj_kpc=783 * np.radians(sep), tile=t))
T = pd.DataFrame(rows).sort_values(["kind", "sep_M31_deg"])
T.to_csv(ROOT / "results" / "census_fields.csv", index=False)
print(T.kind.value_counts())
