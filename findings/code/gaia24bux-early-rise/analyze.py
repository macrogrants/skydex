"""Rebuild every number quoted for Gaia24bux from the CSVs in this folder.

Standard library only. Writes results.json next to this file.
Year convention: year = 2018 + (MJD - 58119) / 365.25.
"Clean" ZTF point: catflags == 0, chi < 2 and |sharp| < 0.3 (star-like PSF fit).
"""
import csv, json, math, os, statistics as st
from collections import defaultdict

here = os.path.dirname(os.path.abspath(__file__))
rd = lambda name: list(csv.DictReader(open(os.path.join(here, name))))
year = lambda mjd: 2018 + (float(mjd) - 58119) / 365.25
med = lambda v: round(st.median(v), 2) if v else None
R = {}

# ---------------- ZTF target ----------------
ztf = rd('ztf_dr24_lightcurve.csv')
clean = [r for r in ztf if r['catflags'] == '0' and float(r['chi']) < 2 and abs(float(r['sharp'])) < 0.3]
R['ztf_epochs_total'] = len(ztf)
R['ztf_epochs_clean'] = len(clean)
R['ztf_objects'] = sorted({r['oid'] for r in ztf})
R['ztf_fields'] = sorted({r['field'] for r in ztf})


def band(b, rows=clean):
    return [(year(r['mjd']), float(r['mag']), r['oid']) for r in rows if r['filtercode'] == b]


r_pts, g_pts = band('zr'), band('zg')


def window(pts, a, b):
    return [m for t, m, _ in pts if a <= t < b]


def nightly(pts):
    by = defaultdict(list)
    for t, m, _ in pts:
        by[round(t * 365.25)].append((t, m))
    return sorted((round(st.median(x[0] for x in v), 4), round(st.median(x[1] for x in v), 3)) for v in by.values())


R['r_yearly_median'] = {y: med(window(r_pts, y, y + 1)) for y in range(2018, 2026)}
R['g_yearly_median'] = {y: med(window(g_pts, y, y + 1)) for y in range(2018, 2026)}
R['r_baseline_2018_to_2022.6'] = med(window(r_pts, 2018, 2022.6))
R['r_first_step_2022.85_to_2023.2'] = med(window(r_pts, 2022.85, 2023.2))
R['r_mid2023_2023.4_to_2023.8'] = med(window(r_pts, 2023.4, 2023.8))
R['r_late2023_2023.8_to_2024.1'] = med(window(r_pts, 2023.8, 2024.1))
R['r_peak_2024.75_to_2025.1'] = med(window(r_pts, 2024.75, 2025.1))
R['r_2025.4_to_2025.65'] = med(window(r_pts, 2025.4, 2025.65))
R['r_dip_2025.7_to_2025.8'] = med(window(r_pts, 2025.7, 2025.8))
R['r_last_epoch_year'] = round(max(t for t, _, _ in r_pts), 3)
nr = nightly(r_pts)
R['r_brightest_nightly'] = min(nr, key=lambda x: x[1])
R['r_rise_peak_minus_baseline'] = round(R['r_baseline_2018_to_2022.6'] - R['r_peak_2024.75_to_2025.1'], 2)
R['g_baseline_2018_to_2022.6'] = med(window(g_pts, 2018, 2022.6))
R['g_n_baseline'] = len(window(g_pts, 2018, 2022.6))
R['g_peak_2024.75_to_2025.1'] = med(window(g_pts, 2024.75, 2025.1))
R['r_dip_depth_below_peak'] = round(R['r_dip_2025.7_to_2025.8'] - R['r_peak_2024.75_to_2025.1'], 2)

# onset: first 30-day bin whose clean r median is >= 0.5 mag brighter than baseline,
# with every later bin (that has >= 3 points) also >= 0.5 mag brighter
bins = defaultdict(list)
for t, m, _ in r_pts:
    bins[math.floor(t * 12)].append(m)
seq = sorted((k / 12, st.median(v)) for k, v in bins.items() if len(v) >= 3)
base = R['r_baseline_2018_to_2022.6']
onset = None
for i, (t, m) in enumerate(seq):
    if all(base - mm >= 0.5 for _, mm in seq[i:]):
        onset = round(t, 3); break
R['onset_first_month_sustained_0.5mag'] = onset
R['monthly_r'] = [(round(t, 3), round(m, 2)) for t, m in seq if t >= 2022.3]

# per-object check of the first step
per = {}
for oid in R['ztf_objects']:
    pts = [p for p in r_pts if p[2] == oid]
    per[oid] = {'mid2022_2022.3_to_2022.75': med(window(pts, 2022.3, 2022.75)),
                'early2023_2022.9_to_2023.2': med(window(pts, 2022.9, 2023.2)),
                'late2024_2024.75_to_2025.1': med(window(pts, 2024.75, 2025.1))}
R['r_per_object'] = per

# Gaia alert Gaia24bux / AT 2024prp: discovery 2024-07-13 04:35 UT = MJD 60504.19, G = 16.89
alert = year(60504.19)
R['gaia_alert_year'] = round(alert, 3)
R['lead_time_months_onset_to_alert'] = round((alert - onset) * 12, 1) if onset else None
R['r_within_10d_of_alert'] = med([m for t, m, _ in r_pts if abs(t - alert) < 10 / 365.25])

# g - r on nights with both bands
gn = dict((round(t * 365.25), m) for t, m in nightly(g_pts) for t in [t])
gr = defaultdict(list)
for t, m in nightly(r_pts):
    k = round(t * 365.25)
    if k in gn:
        gr[int(t)].append(gn[k] - m)
R['g_minus_r_by_year_same_night'] = {y: (med(v), len(v)) for y, v in sorted(gr.items())}

# ---------------- ZTF control ----------------
nb = rd('ztf_neighbours_yearly.csv')
ny = defaultdict(dict)
for r in nb:
    ny[r['oid']][int(r['year'])] = float(r['median_r'])
ch = [abs(v[2025] - v[2022]) for v in ny.values() if 2022 in v and 2025 in v]
R['ztf_control_n'] = len(ch)
R['ztf_control_median_abs_change_2022_to_2025'] = round(st.median(ch), 3)
R['ztf_control_max_abs_change_2022_to_2025'] = round(max(ch), 3)
R['target_change_2022_to_2025'] = round(R['r_yearly_median'][2022] - R['r_yearly_median'][2025], 2)

# ---------------- NEOWISE ----------------
nw = rd('neowise_single_exposure.csv')
vis = defaultdict(list)
for r in nw:
    vis[round(year(r['mjd']) * 2) / 2].append(r)
tv = {}
for k, rs in sorted(vis.items()):
    w1 = [float(r['w1mpro']) for r in rs if r['w1mpro']]
    w2 = [float(r['w2mpro']) for r in rs if r['w2mpro']]
    tv[k] = {'mean_year': round(st.mean(year(r['mjd']) for r in rs), 3), 'n': len(rs), 'W1': med(w1), 'W2': med(w2),
             'W1_minus_W2': round(med(w1) - med(w2), 2) if w1 and w2 else None}
R['neowise_target_visits'] = tv
ref1 = st.median(v['W1'] for k, v in tv.items() if 2019 <= k <= 2022.5)
ref2 = st.median(v['W2'] for k, v in tv.items() if 2019 <= k <= 2022.5)
R['neowise_ref_2019_to_2022.5'] = {'W1': round(ref1, 2), 'W2': round(ref2, 2)}
R['neowise_target_offset'] = {k: {'dW1': round(v['W1'] - ref1, 2), 'dW2': round(v['W2'] - ref2, 2)} for k, v in tv.items() if k >= 2019}
fc = rd('neowise_field_visits.csv')
src = defaultdict(dict)
for r in fc:
    src[r['source']][float(r['visit_year'])] = (float(r['w1_median']), float(r['w2_median']))
off = defaultdict(lambda: ([], []))
for s, v in src.items():
    ref = [x for k, x in v.items() if 2019 <= k <= 2022.5]
    if len(ref) < 4:
        continue
    r1 = st.median(x[0] for x in ref); r2 = st.median(x[1] for x in ref)
    for k, (a, b) in v.items():
        off[k][0].append(a - r1); off[k][1].append(b - r2)
R['neowise_control_n_sources'] = len(src)
R['neowise_control_median_offset'] = {k: {'dW1': round(st.median(a), 3), 'dW2': round(st.median(b), 3), 'n': len(a)} for k, (a, b) in sorted(off.items()) if k >= 2019}

# ---------------- Pan-STARRS1 ----------------
ps = rd('ps1_detections.csv')
names = {'1': 'g', '2': 'r', '3': 'i', '4': 'z', '5': 'y'}
psb = defaultdict(list)
for r in ps:
    f = float(r['psfFlux_jy'])
    if f > 0:
        psb[names[r['filterID']]].append((round(2010 + (float(r['obsTime_mjd']) - 55197) / 365.25, 3), round(-2.5 * math.log10(f / 3631), 2)))
R['ps1_range'] = {b: (min(m for _, m in v), max(m for _, m in v), len(v)) for b, v in sorted(psb.items())}
R['peak_r_minus_brightest_ps1_r'] = round(R['ps1_range']['r'][0] - R['r_peak_2024.75_to_2025.1'], 2)

# fast dips on the 2025 plateau (DR24 clean nightly medians)
def faintest(pts, a, b):
    n = [x for x in nightly(pts) if a <= x[0] < b]
    return max(n, key=lambda x: x[1]) if n else None
R['dip1_r_faintest_2025.65_to_2025.77'] = faintest(r_pts, 2025.65, 2025.77)
R['dip2_r_faintest_2025.775_to_2025.81'] = faintest(r_pts, 2025.775, 2025.81)
R['r_2025.62_to_2025.655'] = med(window(r_pts, 2025.62, 2025.655))
R['r_2025.76_to_2025.775'] = med(window(r_pts, 2025.76, 2025.775))
f1 = defaultdict(list); f2 = defaultdict(list)
for t, m, oid in r_pts:
    if 2025.6 <= t < 2025.85:
        {'831209400008135': f1, '832212400018673': f2}.get(oid, {}).setdefault(round(t * 365.25), []).append(m)
dfs = sorted(abs(st.median(f1[k]) - st.median(f2[k])) for k in f1 if k in f2)
R['two_field_same_night_abs_diff_2025.6_to_2025.85'] = {'n_nights': len(dfs), 'median': round(st.median(dfs), 3), 'max': round(max(dfs), 3)}
gn2 = dict((round(t * 365.25), m) for t, m in nightly(g_pts))
lo, hi = [], []
for t, m in nightly(r_pts):
    k = round(t * 365.25)
    if 2025.6 <= t < 2025.85 and k in gn2:
        (lo if m > 17.8 else hi if m < 17.0 else []).append(gn2[k] - m)
R['g_minus_r_2025_dip_nights_r_fainter_17.8'] = (med(lo), len(lo))
R['g_minus_r_2025_plateau_nights_r_brighter_17.0'] = (med(hi), len(hi))

# ---------------- ZTF public alerts (ALeRCE) after the end of DR24 ----------------
al = rd('alerce_ztf_alerts.csv')
R['alerce_n_detections'] = len(al)
R['alerce_first_alert_year'] = round(year(min(float(r['mjd']) for r in al)), 3)
R['alerce_last_alert_year'] = round(year(max(float(r['mjd']) for r in al)), 3)
ar = [(year(r['mjd']), float(r['magpsf_corr'])) for r in al if r['fid'] == '2' and r['magpsf_corr'] not in ('', 'None')]
mon = defaultdict(list)
for t, m in ar:
    if t >= 2025.5:
        mon[math.floor(t * 12)].append(m)
R['alerce_r_monthly_from_2025.5'] = [(round(k / 12, 3), med(v), len(v)) for k, v in sorted(mon.items())]
last = [m for t, m in ar if t >= 2026.0]
R['alerce_r_2026'] = med(last)
R['alerce_n_r_2026'] = len(last)
R['fade_from_peak_to_2026'] = round(R['alerce_r_2026'] - R['r_peak_2024.75_to_2025.1'], 2)
an_all, zn_all = defaultdict(list), defaultdict(list)
for t, m in ar:
    an_all[round(t * 365.25)].append(m)
for t, m, _ in r_pts:
    zn_all[round(t * 365.25)].append(m)
dd = sorted(st.median(an_all[k]) - st.median(zn_all[k]) for k in an_all if k in zn_all)
R['alerce_minus_dr24_same_night'] = {'n_nights': len(dd), 'median': round(st.median(dd), 3), 'p16': round(dd[int(0.16 * len(dd))], 3), 'p84': round(dd[int(0.84 * len(dd))], 3)}
after = [(t, m) for t, m in ar if t > R['r_last_epoch_year']]
an = defaultdict(list)
for t, m in after:
    an[round(t * 365.25)].append((t, m))
alerce_nightly = sorted((round(st.median(x[0] for x in v), 4), round(st.median(x[1] for x in v), 3)) for v in an.values())

# ---------------- plot series ----------------
R['plot'] = {'ztf_r_nightly': nightly(r_pts), 'ztf_g_nightly': nightly(g_pts), 'ps1_r': sorted(psb['r']), 'alerce_r_after_dr24': alerce_nightly}

json.dump(R, open(os.path.join(here, 'results.json'), 'w'), indent=1, default=str)
for k, v in R.items():
    if k not in ('plot', 'monthly_r'):
        print(k, '=', v)
