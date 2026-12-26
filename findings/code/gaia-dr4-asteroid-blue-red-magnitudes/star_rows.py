"""Row test on ordinary stars with the colours of asteroids (BP-RP 0.8 to 1.1): do BP-G and RP-G of one star depend on the CCD row, as they do for asteroids?
usage: python star_rows.py EpochPhotometry_*.parquet      (duckdb, numpy, pandas, pyarrow)
We used six files of https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/data/ (whole patches of sky, chosen because they are small, 193 MB together):
region=611/sector_001/EpochPhotometry_611_001_017.parquet     region=231/sector_001/EpochPhotometry_231_001_024.parquet     region=2222/sector_001/EpochPhotometry_2222_001_004.parquet
region=2131/sector_001/EpochPhotometry_2131_001_008.parquet   region=000/sector_001/EpochPhotometry_000_001_013.parquet     region=2133/sector_001/EpochPhotometry_2133_001_007.parquet"""
import sys
import duckdb, numpy as np, pandas as pd

PICK = """with a as (select source_id, transit_id, g_mag, 1000*(bp_mag-g_mag) bp, 1000*(rp_mag-g_mag) rp from '{}' where g_mag between 12 and 18 and isfinite(bp_mag) and isfinite(rp_mag)),
z as (select source_id from a group by 1 having count(*) >= 15 and median(g_mag) between 13 and 17 and median(bp-rp) between 800 and 1100) select a.* from a join z using (source_id)"""
d = pd.concat([duckdb.sql(PICK.format(f)).df() for f in sys.argv[1:]], ignore_index=True).drop_duplicates(['source_id', 'transit_id'])
tid = d.transit_id.values.astype('int64'); row, tel = ((tid >> 12) & 7).astype(int) - 1, (tid >> 15) & 3
ASTEROIDS = {'bp': [-45.7, -38.8, -14.3, 1.4, 11.2, 33.6, 52.5], 'rp': [-51.3, -30.4, -12.8, 4.3, 19.1, 28.8, 42.3]}       # row_offsets.csv


def rows(z, star, r):
    """seven row numbers (0.001 mag, mean zero), one free level per star, values over 150 from the star's median left out"""
    i = np.unique(star, return_inverse=True)[1]
    ok = np.abs(z - pd.Series(z).groupby(i).transform('median').values) < 150
    i, r, z, p = i[ok], r[ok], z[ok], np.zeros(7); n = np.maximum(np.bincount(i), 1)
    for _ in range(60):
        lev = np.bincount(i, z - p[r], minlength=len(n)) / n
        p = np.bincount(r, z - lev[i], minlength=7) / np.bincount(r, minlength=7); p -= p.mean()
    return p.round(1)


print(d.source_id.nunique(), 'stars,', len(d), 'transits, median G', round(d.g_mag.median(), 2), ', median BP-RP', round((d.bp - d.rp).median() / 1000, 2))
for k in ('bp', 'rp'):
    for t, name in ((0, 'preceding'), (1, 'following')):
        q = tel == t; print(k.upper() + '-G', name, *rows(d[k].values[q].astype(float), d.source_id.values[q], row[q]))
    print('   test: with the row numbers of the asteroids added,', *rows(d[k].values + np.array(ASTEROIDS[k])[row], d.source_id.values, row))
