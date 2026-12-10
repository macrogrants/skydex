"""Summarise the RV test of Gaia-BDASOI-00278 (HD 31560) and Gaia-BDASOI-00101 (HIP 108930).

Reads the RV tables and the rvtest7.py outputs in this folder and writes summary.json:
binned RVs (offset removed) for the plot, RV rms, and the companion mass limits implied by
the largest K + 3 sigma allowed at the Gaia period.

Run from this folder:  python3 analyze.py   (needs numpy)
"""
import json, math, os
import numpy as np
import rvtest7

HERE = os.path.dirname(os.path.abspath(__file__))
G, MSUN, MJUP, DAY = 6.674e-11, 1.989e30, 1.898e27, 86400.0

# Gaia DR4 values (nss_two_body_orbit, nss_orbital_alternative_validation_criteria_k1_a0, nss_masses)
GAIA = {
    'HD31560': dict(cand='Gaia-BDASOI-00278', source_id=4879850208590379904, P=1.5771152824688834,
                    sigP=0.00012580365, e=0.2313582, inc_deg=96.9, m2_dark_mjup=46.82817, m1_msun=0.75807476,
                    K_dark=9661.6, K_lo2p5=5504.2, K_hi97p5=51313.4, K_lo0p15=2378.6),
    'HIP108930': dict(cand='Gaia-BDASOI-00101', source_id=6395797879656439936, P=1.5827036748625574,
                      sigP=0.00012286901, e=0.2736430, inc_deg=133.5, m2_dark_mjup=37.762913, m1_msun=0.5631955,
                      K_dark=6992.2, K_lo2p5=6015.2, K_hi97p5=45443.3, K_lo0p15=3059.6),
}
SERIES = [  # (star, file, rv column, offset split BJD, fit result)
    ('HD31560', 'rv_HD31560_harps.csv', 'DRVmlcnzp', 2457174.5, 'results_HD31560_harps.json'),
    ('HD31560', 'rv_HD31560_hires.csv', 'RVcor', 2453237.5, 'results_HD31560_hires_posthoc.json'),
    ('HIP108930', 'rv_HIP108930_harps.csv', 'DRVmlcnzp', 2457174.5, 'results_HIP108930_harps.json'),
]


def m2_limit(K, P_d, e, m1_msun, sin_i):
    """Companion mass (MJup) giving primary semi-amplitude K (m/s) at period P_d and eccentricity e."""
    f = P_d * DAY * K ** 3 * (1 - e ** 2) ** 1.5 / (2 * math.pi * G)  # mass function, kg
    m1, m2 = m1_msun * MSUN, 0.0
    for _ in range(200):
        m2 = (f * (m1 + m2) ** 2) ** (1 / 3) / sin_i
    return m2 / MJUP


def year(bjd):
    return 2000.0 + (bjd - 2451544.5) / 365.25


out = {'gaia': GAIA, 'series': []}
for star, fn, col, split, res in SERIES:
    rvtest7.RVCOL, rvtest7.UPGRADE = col, split
    T, V, S, nraw = rvtest7.load(os.path.join(HERE, fn))
    resid = V.copy()
    for m in ((T < split), (T >= split)):
        if m.any():
            w = 1 / S[m] ** 2
            resid[m] = V[m] - np.sum(V[m] * w) / w.sum()
    item = dict(star=star, file=fn, n_raw=int(nraw), n_nights=int(len(T)), span_yr=round((T.max() - T.min()) / 365.25, 2),
                rms_m_s=round(float(np.sqrt(np.mean(resid ** 2))), 2),
                points=[[round(year(t), 4), round(float(r), 2), round(float(s), 2)] for t, r, s in zip(T, resid, S)])
    path = os.path.join(HERE, res)
    if os.path.exists(path):
        fit = json.load(open(path))
        g, rs = GAIA[star], fit['refute_scan']
        item['fit'] = dict(verdict=fit['verdict'], K_at_gaia=fit['fit_at_gaia']['K'], sigK_at_gaia=fit['fit_at_gaia']['sigK'],
                           max_K_plus_3sig=rs['max_K_plus_3sig'], bound=g['K_lo0p15'],
                           ratio_bound_over_max=round(g['K_lo0p15'] / rs['max_K_plus_3sig'], 1))
        item['m2_sin_i_max_mjup'] = round(m2_limit(rs['max_K_plus_3sig'], rs['at_P'], rs['at_e'], g['m1_msun'], 1.0), 3)
        item['m2_max_mjup_at_gaia_inc'] = round(m2_limit(rs['max_K_plus_3sig'], rs['at_P'], rs['at_e'], g['m1_msun'],
                                                         abs(math.sin(math.radians(g['inc_deg'])))), 3)
    out['series'].append(item)

json.dump(out, open(os.path.join(HERE, 'summary.json'), 'w'), indent=1)
for s in out['series']:
    print(s['star'], s['file'], 'nights', s['n_nights'], 'span', s['span_yr'], 'yr, rms', s['rms_m_s'], 'm/s',
          s.get('fit'), 'm2 sin i <', s.get('m2_sin_i_max_mjup'), 'MJup; m2 <', s.get('m2_max_mjup_at_gaia_inc'), 'MJup')
