"""How plates.csv, neighbours.csv, bamberg.csv and seasons.csv were joined from the three analyses. Needs their intermediate files, which are not attached; kept for the record.
Usage: python build_data.py TEAM_FOLDER PARENT_ENTRY_CODE_FOLDER (writes into the current folder)"""
import sys, csv, json, pathlib, numpy as np
T, PAR = map(pathlib.Path, sys.argv[1:3]); P, T0 = 4.8437192, 2460693.94977
def hours(t): h = (t - T0) / P * 2; return (h - np.round(h)) * P / 2 * 24, np.where(np.round(h) % 2 == 0, 'main', 'second')
# DASCH's date_jd is already the heliocentric middle of the exposure. The analyses had added a light-travel time to it once more (up to 7 minutes); here the times are taken straight from DASCH.
def dasch(f):
    D = {}
    for x in csv.DictReader(json.loads((T / 'cache' / f).read_text())):
        if x['date_jd']: D.setdefault(x['series'] + str(int(x['plate_number'])), []).append(float(x['date_jd']))
    return lambda k, t: min(D[k], key=lambda j: abs(j - t))
# Harvard: a = first analysis; b, c, d = second analysis (plain; minus field stars on the same plate; ATLAS reference catalogue); e, f = blind analysis (APASS, ATLAS)
o = np.load(T / 'sceptic1/own.npz'); q = np.load(T / 'sceptic1/resid.npz'); f = np.load(T / 'pkg_work/first.npz'); b = np.load(T / 'blind1/resid.npz')
key = [f'{s}{p}' for s, p in zip(o['ser'], o['pl'])]; mad = lambda x: 1.4826 * np.median(abs(x - np.median(x)))
A = {f'{s}{p}': (r, e) for s, p, r, e in zip(f['ser'], f['pl'], f['r'], f['s'])}; B = {}
for n in ('apass', 'atlas'):
    r, s = b[f'target_{n}_r2'], b[f'target_{n}_ser']; e = np.full(len(r), mad(r))
    for u in np.unique(s):
        if (s == u).sum() >= 12: e[s == u] = np.hypot(mad(r[s == u]), .03)
    B[n] = {k.split('_')[0]: v for k, v in zip(b[f'target_{n}_key'], zip(r, e))}
DJ = dasch('lc_bd13.json'); hjd = np.array([DJ(k, t) for k, t in zip(key, o['B'])]); print('largest change of time, minutes: %.1f' % (1440 * abs(hjd - o['B']).max())); yr = 2000 + (hjd - 2451545) / 365.25; h, kind = hours(hjd); fm = lambda v: '' if v is None or not np.isfinite(v) else f'{v:.3f}'
with open('plates.csv', 'w', newline='') as g:
    w = csv.writer(g); w.writerow('hjd,year,series,plate,hours,eclipse'.split(',') + [c + x for c in 'abcdef' for x in ('', '_err')])
    for i in np.argsort(hjd):
        k = key[i]; v = [*A.get(k, (None, None))]
        for n in '123': r, s = q['r' + n][i], q['s' + n][i]; v += [r, s] if np.isfinite(r) else [None, None]
        v += [*B['apass'].get(k, (None, None)), *B['atlas'].get(k, (None, None))]
        if any(x is not None for x in v): w.writerow([f"{hjd[i]:.4f}", f"{yr[i]:.2f}", o['ser'][i], o['pl'][i], f'{h[i]:.2f}', kind[i]] + [fm(x) for x in v])
# Bamberg: star minus the brightness expected from field stars, target and neighbours, two separate reductions of the same scans
import pandas as pd
from astropy.time import Time; from astropy.coordinates import SkyCoord, EarthLocation; import astropy.units as u; from astropy.utils import iers; iers.conf.auto_download = False; iers.conf.auto_max_age = None
Z = np.load(T / 'data/bam_all.npz'); S = pd.read_csv(T / 'data/bam_stars.csv'); L = pd.read_csv(T / 'data/bam_list.csv').drop_duplicates('plate_id').set_index('plate_id')
z = np.load(T / 'pkg_work/bam_second.npz'); G0 = 3029635712602299776; rows = []; sec = {int(s): j for j, s in enumerate(z['sid'])}; zp = {int(p): i for i, p in enumerate(z['plates'])}
pl = sorted(set(map(int, Z.files)) | set(zp)); jd = L.jd_mid.reindex(pl).values; t = Time(jd, format='jd', scale='utc', location=EarthLocation.from_geodetic(20, -30)); bj = (t.tdb + t.light_travel_time(SkyCoord(116.134 * u.deg, -14.141 * u.deg), 'barycentric')).jd; hb, kb = hours(bj)
ids = [int(s) for s in S.Source]; keep = set(sec) | set(ids)
for i, p in enumerate(pl):
    F = np.nanmean(Z[str(p)], axis=0) if str(p) in Z.files else np.full(len(ids), np.nan); one = dict(zip(ids, F))
    for s in sorted(keep, key=lambda s: s != G0):
        x, y = one.get(s, np.nan), z['R'][zp[p], sec[s]] if s in sec and p in zp else np.nan
        if np.isfinite(x) or np.isfinite(y): rows.append((p, f'{bj[i]:.4f}', f'{2000 + (bj[i] - 2451545) / 365.25:.2f}', f'{hb[i]:.2f}', kb[i], s, fm(x), fm(y)))
own = pd.read_csv(T / 'data/bamberg_own.csv').set_index('plate').w                                      # eclipse shape at each plate in the first measurement (fitted clock); empty = plate not used there
with open('bamberg.csv', 'w', newline='') as g: w = csv.writer(g); w.writerow('plate,bjd_tdb,year,hours,eclipse,gaia_id,first,second,first_shape'.split(',')); w.writerows([*x, f'{own[x[0]]:.4f}' if x[0] in own.index else ''] for x in rows)
# ten neighbour stars on the Harvard plates of 1908-22, reduced as in the first analysis
c = np.load(T / 'pkg_work/comps.npz')
with open('neighbours.csv', 'w', newline='') as g:
    w = csv.writer(g); w.writerow('star,ra_deg,dec_deg,catalogue_mag,year,series,plate,hours,a,a_err'.split(','))
    for i in range(10):
        DJ = dasch(f'lc_comp{i}.json'); t = np.array([DJ(f'{a}{b}', x) for a, b, x in zip(c[f'{i}_ser'], c[f'{i}_pl'], c[f'{i}_bjd'])]); y = 2000 + (t - 2451545) / 365.25; h = hours(t)[0]; pos = c[f'{i}_pos']
        for j in np.flatnonzero((y >= 1908) & (y < 1922)): w.writerow([i + 1, f'{pos[0]:.5f}', f'{pos[1]:.5f}', f'{pos[2]:.2f}', f'{y[j]:.2f}', c[f'{i}_ser'][j], c[f'{i}_pl'][j], f'{h[j]:.2f}', f"{c[f'{i}_r'][j]:.3f}", f"{c[f'{i}_s'][j]:.3f}"])
# modern depths and the published depth curve, copied from the parent entry (A. W. Doos, CC BY 4.0)
E = list(csv.DictReader(open(PAR / 'eclipse_lifecycle.csv')))
with open('seasons.csv', 'w', newline='') as g: w = csv.writer(g); w.writerow(['source', 'year', 'depth_percent', 'error']); w.writerows((x['series'], x['epoch_yr'], x['depth_pct'], x['depth_err_pct']) for x in E if x['series'].startswith('PRO1') and float(x['epoch_yr']) < 2030 or x['series'].startswith(('ASAS', 'TESS', 'Gaia')))
