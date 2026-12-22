"""Every refit and clock correction quoted in the entry. Needs numpy only (astropy optional, for the clock-correction sizes).
Inputs next to this file: tess_sector_times.csv, adams2024_table5_rows.csv, kutluay2026_fig7_wasp121_digitised.csv, kutluay2026_tres1_times.csv, kutluay2026_wasp121_tess_times.csv"""
import csv, json, os
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)) + '/'
DAY = 86400.0
rd = lambda f: list(csv.DictReader(open(D + f)))
OUT = {}

def tdb_minus_utc(jd):
    s = 0
    for start, leap in [(2451179.5, 32), (2453736.5, 33), (2454832.5, 34), (2456109.5, 35), (2457204.5, 36), (2457754.5, 37)]:
        if jd >= start: s = leap
    return s + 32.184

def fit(E, y, s, P, label, extra=None):
    """Weighted linear and quadratic fits. y, s in days. Returns dP/dt in ms/yr; dBIC > 0 favours a changing period."""
    x = np.asarray(E, float) / 1000; y = np.asarray(y); w = 1 / np.asarray(s) ** 2; r = {}
    for d in (1, 2):
        A = np.vander(x, d + 1, increasing=True)
        if extra is not None: A = np.column_stack([A, extra])
        C = np.linalg.inv((A * w[:, None]).T @ A); p = C @ ((A * w[:, None]).T @ y)
        r[d] = (p, C, float((((y - A @ p) ** 2) * w).sum()))
    n = len(x); k = 2 / 1e6 / P * 365.25 * DAY * 1e3; p, C, q = r[2]; npar = 3 + (extra is not None)
    scale = max(1.0, (q / (n - npar)) ** 0.5)
    o = dict(n=n, chi2_linear=round(r[1][2], 1), chi2_quadratic=round(q, 1), dPdt=round(p[2] * k, 1), err=round(C[2, 2] ** .5 * k, 1),
             err_scaled=round(C[2, 2] ** .5 * k * scale, 1), dBIC=round(r[1][2] - q - np.log(n), 1),
             dBIC_free_error_scale=round(-(n * np.log(q / r[1][2]) + np.log(n)), 1))
    if extra is not None: o['offset_s'] = round(p[3] * DAY); o['offset_err_scaled_s'] = round(C[3, 3] ** .5 * DAY * scale)
    OUT[label] = o; print('%-58s %s' % (label, o)); return r

# 1. WASP-121 b, TESS alone
t = rd('tess_sector_times.csv'); P1 = 1.274924762; T1 = 2458661.563783
E = np.array([int(r['epoch']) for r in t]); y = np.array([float(r['bjd_tdb']) for r in t]) - T1 - P1 * E; s = np.array([float(r['err_d']) for r in t])
tess = fit(E, y, s, P1, 'WASP-121 TESS sectors 7-109')
t2 = np.array([float(r['bjd_tdb_second_code']) for r in t]); s2 = np.array([float(r['err_d_second_code']) for r in t])
fit(E, t2 - T1 - P1 * E, s2, P1, 'WASP-121 TESS sectors 7-109, second code')
OUT['TESS second code minus first (s)'] = [round(float(q), 1) for q in (t2 - T1 - P1 * E - y) * DAY]; print(OUT['TESS second code minus first (s)'])
e13 = round((2456635.70832 - T1) / P1); v = np.array([1, e13 / 1000]); pred = T1 + P1 * e13 + v @ tess[1][0]; ep = (v @ tess[1][1] @ v) ** .5
OUT['Dec 2013 prediction if the period is constant'] = dict(bjd_tdb=round(pred, 5), err_s=round(ep * DAY, 1), printed_minus_pred_s=round((2456635.70832 - pred) * DAY, 1), database_minus_pred_s=round((2456635.70909 - pred) * DAY, 1))
print(OUT['Dec 2013 prediction if the period is constant'])

# 2. WASP-121 b, Adams et al. 2024 Table 5
a = [r for r in rd('adams2024_table5_rows.csv') if r['planet'] == 'WASP-121b']; P = 1.27492474; T0 = 2459223.80556
E = np.array([int(r['epoch']) for r in a]); T = np.array([float(r['t_mid']) for r in a]); s = np.array([float(r['err_d']) for r in a]); y = T - T0 - P * E
fit(E, y, s, P, 'WASP-121 Adams+2024 table as published')
i = np.argmin(E); assert abs(T[i] - 2456635.70909) < 1e-6
y2 = y.copy(); y2[i] += 2456635.70832 - T[i]; fit(E, y2, s, P, 'WASP-121 Adams+2024 table, first time as printed in 2016')
# Four HST times (Evans et al. 2018, column "MJD") sit in the same table with no light-travel or TDB correction.
# Seconds to add if they are geocentric JD_UTC; section 5 recomputes them with astropy.
HST = {-1411: 296.5, -1206: 80.3, -1196: 133.2, -1191: 158.6}
hst = np.array(['2018AJ....156..283E' in r['source'] for r in a]); assert hst.sum() == 4
y4 = y2.copy(); y4[hst] += np.array([HST[int(e)] for e in E[hst]]) / DAY; fit(E, y4, s, P, 'WASP-121 Adams+2024 table, first time as printed, HST times converted')
y5 = y.copy(); y5[hst] += np.array([HST[int(e)] for e in E[hst]]) / DAY; fit(E, y5, s, P, 'WASP-121 Adams+2024 table, HST times converted, first time as published')
T_hst = {int(e): t for e, t in zip(E[hst], T[hst])}

# 3. WASP-121 b, Kutluay et al. 2026 Fig. 7 (points read from the vector figure; O-C against the ephemeris below)
k = rd('kutluay2026_fig7_wasp121_digitised.csv'); P = 1.27492504; Tref = 2458119.72074
E = np.array([int(r['epoch']) for r in k]); y = np.array([float(r['o_minus_c_s']) for r in k]) / DAY; s = np.array([float(r['err_s']) for r in k]) / DAY; lit = np.array([r['kind'] == 'literature' for r in k])
nir = lit & (E == 1667); jw = lit & (E > 1300)
fit(E, y, s, P, 'WASP-121 Kutluay+2026 points as plotted')
y3 = y.copy(); y3[nir] -= 89.6 / DAY; fit(E, y3, s, P, 'WASP-121 Kutluay+2026, two NIRISS times as printed in 2025')
fit(E[~jw], y[~jw], s[~jw], P, 'WASP-121 Kutluay+2026, no JWST')

# 4. TrES-1 b, Adams et al. 2024 Table 5 and Kutluay et al. 2026 machine-readable times
P = 3.03006986; T0 = 2457868.26528
def tres(rows, name):
    E = np.array([int(r['epoch']) for r in rows]); T = np.array([float(r['t_mid']) for r in rows]); s = np.array([float(r['err_d']) for r in rows]); y = T - T0 - P * E
    old = np.array([any(q in r['source'] for q in ('2004ApJ', '2005ApJ', '2007ApJ...657', '2007PASJ', '2007AJ')) for r in rows]); print(name, 'rows from 2004-2007 papers:', old.sum())
    fit(E, y, s, P, 'TrES-1 %s as published' % name)
    z = y.copy(); z[old] += np.array([tdb_minus_utc(q) for q in T[old]]) / DAY
    fit(E, z, s, P, 'TrES-1 %s, old times moved from UTC to TDB' % name); fit(E[~old], y[~old], s[~old], P, 'TrES-1 %s, old times dropped' % name)
    fit(E, y, s, P, 'TrES-1 %s, free offset for old times' % name, extra=old * 1.0)
    pairs = []
    for i in np.where(old)[0]:
        for j in np.where(~old & (E == E[i]))[0]:
            if '2009A' in rows[j]['source']: pairs.append((int(E[i]), round((T[j] - T[i]) * DAY, 1), rows[i]['source'][-19:]))
    OUT['TrES-1 %s same transit listed twice: difference (s)' % name] = pairs; print(pairs)
tres([r for r in rd('adams2024_table5_rows.csv') if r['planet'] == 'TrES-1b'], 'Adams+2024')
tres(rd('kutluay2026_tres1_times.csv'), 'Kutluay+2026')

# 5. size of the clock corrections
try:
    import warnings; warnings.filterwarnings('ignore')
    from astropy.utils import iers; iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'ignore'
    from astropy.time import Time; from astropy.coordinates import SkyCoord, EarthLocation; import astropy.units as u
    c = SkyCoord('07h10m24.06s -39d05m50.6s'); g = EarthLocation.from_geocentric(0, 0, 0, unit=u.m)
    def corr(jd, helio):
        q = Time(jd, format='jd', scale='utc', location=g); b = q.light_travel_time(c, 'barycentric').to_value(u.s) - (q.light_travel_time(c, 'heliocentric').to_value(u.s) if helio else 0)
        return b + tdb_minus_utc(jd)
    a1 = corr(2456635.70832, True); a2 = corr(2460245.020345, False)
    OUT['clock corrections'] = {'2016 epoch if read as HJD_UTC': [round(a1, 1), round(2456635.70832 + a1 / DAY, 5)], '2025 NIRISS time if read as JD_UTC': round(a2, 1),
                                'HST times if read as JD_UTC': {e: round(corr(q, False), 1) for e, q in T_hst.items()}}
    assert all(abs(corr(q, False) - HST[e]) < 0.1 for e, q in T_hst.items())
    print(OUT['clock corrections'])
except ImportError: print('astropy missing: clock corrections skipped')
# absolute time of the two plotted NIRISS points: tie the figure's zero line to that paper's own table of TESS times
tt = rd('kutluay2026_wasp121_tess_times.csv'); Pk, Tk = 1.274924994, 2458119.720610
tab = {int(r['epoch']): (float(r['t_mid']) - Tk - Pk * int(r['epoch'])) * DAY for r in tt}
kE = np.array([int(r['epoch']) for r in k]); kO = np.array([float(r['o_minus_c_s']) for r in k]); kk = np.array([r['kind'] for r in k])
d = [kO[i] - tab[kE[i]] for i in np.where(kk == 'TESS')[0] if kE[i] in tab]
nn = sorted(kO[(kk == 'literature') & (kE == 1667)]); pr = (2460245.020345, 2460245.020412)
OUT['NIRISS plotted minus printed (s)'] = [round(float((Tk + Pk * 1667 - q) * DAY + o_ - np.median(d)), 1) for o_, q in zip(nn, pr)]
OUT['NIRISS printed minus constant period from TESS (s)'] = [round(float((q - T1 - P1 * e_ - np.array([1, e_ / 1000]) @ tess[1][0]) * DAY), 1) for q in pr for e_ in [round((q - T1) / P1)]]
OUT['figure reading check on TESS points (s)'] = dict(n=len(d), median=round(float(np.median(d)), 2), sd=round(float(np.std(d)), 2))
print(OUT['NIRISS plotted minus printed (s)'], OUT['NIRISS printed minus constant period from TESS (s)'], OUT['figure reading check on TESS points (s)'])
json.dump(OUT, open(D + 'results.json', 'w'), indent=1, default=float)
