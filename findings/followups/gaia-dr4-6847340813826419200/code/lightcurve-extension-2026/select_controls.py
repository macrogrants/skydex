"""Pick isolated, non-variable Gaia DR3 comparison stars near the target for the ASAS-SN control test.
Rules fixed before any control light curve was looked at:
  bright set: 16.0 < G < 16.7 (near the target's pre-event G = 16.32)
  faint set : 17.6 < G < 18.3 (near the target's present g-band flux level)
  0.9 < BP-RP < 1.6; 1.5' < sep < 12'; not Gaia-flagged VARIABLE; RUWE < 1.4
  isolation: summed flux of all other Gaia stars within 30" < 10% of the star's own flux (G band)
  take the 6 nearest to the target in each set.
Added after the first fetch (before any control light curve was inspected): the faint stars are not in the
Sky Patrol V3 catalogue (HTTP 404), so a 'mid' set 17.0 < G < 17.6 was added with the same rules.
Usage: python select_controls.py dl/gaia_dr3_field_12arcmin.csv controls.csv"""
import sys, numpy as np, pandas as pd
g = pd.read_csv(sys.argv[1]); RA0, DE0 = 304.728528, -26.146431
cd = np.cos(np.radians(DE0))
g['sep'] = 3600*np.hypot((g.ra-RA0)*cd, g.dec-DE0)
f = 10**(-0.4*g.phot_g_mean_mag.values)
x = (g.ra.values-RA0)*cd*3600; y = (g.dec.values-DE0)*3600
contam = np.array([(f[(np.hypot(x-x[i], y-y[i]) < 30) & (np.arange(len(g)) != i)].sum())/f[i] for i in range(len(g))])
g['contam30'] = contam
t = g[g.sep < 1].iloc[0]; print('target row: G=%.3f BP-RP=%.3f contam30=%.3f var=%s' % (t.phot_g_mean_mag, t.bp_rp, t.contam30, t.phot_variable_flag))
ok = (g.bp_rp.between(0.9, 1.6)) & (g.sep.between(90, 720)) & (g.phot_variable_flag != 'VARIABLE') & (g.ruwe < 1.4) & (g.contam30 < 0.10)
out = []
for name, lo, hi in (('bright', 16.0, 16.7), ('mid', 17.0, 17.6), ('faint', 17.6, 18.3)):
    s = g[ok & g.phot_g_mean_mag.between(lo, hi)].sort_values('sep').head(6).copy(); s['set'] = name; out.append(s)
    print(name, 'candidates passing:', int((ok & g.phot_g_mean_mag.between(lo, hi)).sum()))
o = pd.concat(out); o.to_csv(sys.argv[2], index=False)
print(o[['set', 'source_id', 'ra', 'dec', 'phot_g_mean_mag', 'bp_rp', 'sep', 'contam30']].to_string(index=False))
