"""Rules that turn the two Gaia DR4 tables of queries.adql into the 655 pairs (before red dwarf partners are taken out).
usage: python select_pairs.py STARS NEIGHBOURS   (the two query results, CSV or Parquet)
Needs numpy and pandas (and pyarrow for Parquet)."""
import sys
import numpy as np
import pandas as pd

read = lambda f: pd.read_parquet(f) if f.endswith('.parquet') else pd.read_csv(f)
stars = read(sys.argv[1]).drop_duplicates('source_id').set_index('source_id')
n = read(sys.argv[2]).drop_duplicates(['sid', 'source_id']).reset_index(drop=True)
a = stars.reindex(n.sid).reset_index(drop=True)          # star 1; n is star 2

dx = (n.ra - a.ra) * 3600 * np.cos(np.radians(n.dec))
dy = (n.dec - a.dec) * 3600
sep = np.hypot(dx, dy)
w1, w2 = a.parallax_error**-2., n.parallax_error**-2.
plx = (a.parallax * w1 + n.parallax * w2) / (w1 + w2)    # joint parallax, mas
eplx = (w1 + w2)**-.5
au = 1000 * sep / plx
pm = np.hypot(a.pmra, a.pmdec)
dpm = np.hypot(n.pmra - a.pmra, n.pmdec - a.pmdec)
edpm = np.sqrt(n.pmra_error**2 + n.pmdec_error**2 + a.pmra_error**2 + a.pmdec_error**2)
speed, espeed = 4.74 * dpm / plx, 4.74 * edpm / plx      # km/s
escape = np.sqrt(2) * 29.78 * np.sqrt(1.3 / au.clip(lower=1))   # total mass 1.3 solar masses
dg = n.phot_g_mean_mag - a.phot_g_mean_mag
L = 5 * np.log10(plx.clip(lower=1e-3)) - 10
m1, m2 = a.phot_g_mean_mag + L, n.phot_g_mean_mag + L

together = (sep.between(.15, .65) & dg.between(-3, 3) & (pm > 8) & (dpm < .5 * pm) & (speed - 2 * espeed < escape)
            & (abs(n.parallax - a.parallax) < 4 * np.hypot(n.parallax_error, a.parallax_error))
            & (plx / eplx > 5) & (n.parallax_error < 2))

# colour track of single white dwarfs: median BP-G and G-RP in steps of 0.25 mag in absolute G
g = stars.assign(MG=stars.phot_g_mean_mag + 5 * np.log10(stars.parallax) - 10)
g = g[(g.parallax / g.parallax_error > 20) & (g.ruwe < 1.05) & (g.ipd_gof_harmonic_amplitude < .12) & (g.MG > 9.5 + 3.25 * g.bp_rp.clip(lower=0))]
T = []
for lo in np.arange(9, 16.6, .25):
    q = g[g.MG.between(lo, lo + .25)]
    if len(q) > 15:
        T.append((lo + .125, (q.phot_bp_mean_mag - q.phot_g_mean_mag).median(), (q.phot_g_mean_mag - q.phot_rp_mean_mag).median()))
T = np.array(T)
blue = sum(10**(-.4 * (m + np.interp(m, T[:, 0], T[:, 1]))) for m in (m1, m2))
red = sum(10**(-.4 * (m - np.interp(m, T[:, 0], T[:, 2]))) for m in (m1, m2))
excess = a.bp_rp + 2.5 * np.log10(blue / red)            # joint colour minus that of two white dwarfs

out = pd.DataFrame(dict(id_1=n.sid, id_2=n.source_id, sep=sep, plx=plx, au=au, m1=m1, m2=m2, excess=excess))[together].copy()
out['key'] = [tuple(sorted(t)) for t in zip(out.id_1, out.id_2)]
out['e'] = a.parallax_error[together]
out = out.sort_values('e').drop_duplicates('key')
wd = out[out.excess.between(-.35, .20) & (out[['m1', 'm2']].min(axis=1) > 10.6)]
print(len(stars), 'stars;', len(out), 'pairs with shared parallax and motion;', len(wd), 'white dwarf pairs by colour and brightness')
wd.drop(columns=['key', 'e']).to_csv('selected.csv', index=False)
