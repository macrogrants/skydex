"""Every number a write-up about the three fading hot white dwarfs may quote. Reads only the CSV files in this folder.

Usage:  uv run --with numpy --with pandas python quoted_numbers.py        (no network; prints numbers.json and writes it)
Dependencies: numpy, pandas. Sign convention everywhere: offset in magnitudes, POSITIVE = FAINTER.
Each quantity is {"value", "err", "def"}; "err" is a 1-sigma uncertainty (null where none applies, "range" where a min-max is given).
Offsets of different instruments are each relative to that instrument's OWN pre-fade or out-of-fade level.
"""
import json
import math
import os
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from visit_metrics import BASELINE, BASELINE_MCT_FADE2, visits_full, offsets, metrics

os.chdir(os.path.dirname(os.path.abspath(__file__)))
MCT, PG, J13 = 'MCT 0413-4029', 'PG 1526+014', 'WD J0013-7518'
SID = {4841120770494891520: MCT, 4417843183603168640: PG, 4685207753933299968: J13}
FAINT = 0.03        # a Gaia visit is "faint" if its offset is at least this (mag)
RECOVERED = 0.02    # "recovered": this and every later visit (until the next fade) lies within this of the baseline (mag)
# Fade search ranges (decimal year). The Gaia fade window is DEFINED BY A RULE, not by hand: it starts at the onset visit (the first of at
# least 2 consecutive visits with offset >= FAINT after search_from) and runs through the last visit of the unbroken run of visits with
# offset >= FAINT that follows. The median depth depends on this rule; the largest visit and every visit of the window are also reported.
FADES = {
    MCT: [dict(name='fade_1_2016_17', search_from=2016.0, search_to=2018.0, base=BASELINE),
          dict(name='fade_2_2018_on', search_from=2018.85, search_to=2021.0, base=BASELINE_MCT_FADE2)],
    PG: [dict(name='fade_2016_19', search_from=2016.0, search_to=2021.0, base=BASELINE)],
    J13: [dict(name='fade_2016', search_from=2016.0, search_to=2021.0, base=BASELINE)],
}


def q(value, definition, err=None, **extra):
    d = {'value': None if value is None or (isinstance(value, float) and not np.isfinite(value)) else value, 'err': err, 'def': definition}
    d.update(extra)
    return d


def r(x, n=4):
    return None if x is None or not np.isfinite(x) else round(float(x), n)


def jd_date(jd):
    return (datetime(2000, 1, 1, 12) + timedelta(days=float(jd) - 2451545.0)).strftime('%Y-%m-%d')


def tcb_date(t):
    """UTC calendar date of a time given in days since 2010-01-01 TCB (the TCB-UTC difference of about a minute is ignored)."""
    return jd_date(2455197.5 + t)


def robust_sd(x):
    x = np.asarray(x, float)
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def clopper_upper(k, n, cl=0.95):
    """One-sided Clopper-Pearson upper limit on a binomial fraction (k successes of n), by bisection."""
    if k >= n:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(80):
        p = 0.5 * (lo + hi)
        cdf = sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
        if cdf > 1 - cl:
            lo = p
        else:
            hi = p
    return 0.5 * (lo + hi)


# ===================================================================================================== Gaia DR4
def gaia_section():
    d = pd.read_csv('gaia_dr4_epoch.csv')
    out = {'_baseline_windows': {
        'default': q(list(BASELINE), 'Pre-fade baseline of every star: median of the visit magnitudes with decimal year in [2014.5, 2015.95); the earliest fade begins at 2016.0'),
        'MCT_fade_2': q(list(BASELINE_MCT_FADE2), 'Baseline used for the second MCT 0413 fade only: the quiet level just before it, decimal year [2017.5, 2018.85)'),
        'visit': q(None, 'Transits (g_flux > 0, error < 5 percent) within 1 day of each other form one visit; visit flux = mean flux, time = mean time. Offsets are visit magnitudes minus the baseline median.'),
        'faint': q(FAINT, 'A visit is faint if its offset is at least this (mag); onset = first of at least 2 consecutive faint visits after search_from'),
        'recovered': q(RECOVERED, 'Recovery = first visit from which all later visits (up to the next fade) are within this (mag) of baseline'),
    }}
    for sid, name in SID.items():
        g = d[d.source_id == sid]
        o = {'n_transits': int(len(g)), 'first_transit': tcb_date(g.time_tcb_d.min()), 'last_transit': tcb_date(g.time_tcb_d.max()),
             'fades': {}}
        v0 = visits_full(g)
        for fd in FADES[name]:
            v, base = offsets(v0, fd['base'])
            s = v[(v.yr >= fd['search_from']) & (v.yr < fd['search_to'])].reset_index(drop=True)
            fa = (s.off >= FAINT).values
            k = next((i for i in range(len(s) - 1) if fa[i] and fa[i + 1]), None)
            if k is None:
                continue
            j = k
            while j + 1 < len(s) and fa[j + 1]:
                j += 1
            w = s.iloc[k:j + 1]
            sd_w = max(robust_sd(w.off), float(w.em.median()))
            err = float(np.hypot(1.2533 * sd_w / np.sqrt(len(w)), 1.2533 * base['robust_sd'] / np.sqrt(base['n'])))
            e = {'baseline_window': list(fd['base']), 'baseline_n_visits': base['n'], 'baseline_visit_scatter_mag': r(base['robust_sd']),
                 'window_first_visit': tcb_date(w.t_first.iloc[0]), 'window_last_visit': tcb_date(w.t_last.iloc[-1]), 'window_n_visits': int(len(w)),
                 'window_visit_offsets': [[tcb_date(x.t), r(x.off, 3)] for x in w.itertuples()],
                 'window_n_visits_at_least_0_10': int((w.off >= 0.10).sum())}
            e['depth_median'] = q(r(w.off.median()), 'Median of the visit offsets inside the rule-defined window (see FADES), against the baseline; quote it together with the largest visit', err=r(err),
                                  range=[r(w.off.min()), r(w.off.max())])
            e['depth_max_visit'] = q(r(w.off.max()), 'Largest single visit offset inside the window', err=r(float(w.em[w.off.idxmax()])),
                                     visit_date=tcb_date(w.t[w.off.idxmax()]))
            on, ln = s.iloc[k], (s.iloc[k - 1] if k > 0 else v[v.yr < fd['search_from']].iloc[-1])
            e['last_normal_transit'] = q(tcb_date(ln.t_last), 'UTC date of the last transit of the last visit before the onset (visit offset in value_off)',
                                         err=None, value_off=r(ln.off), value_off_err=r(ln.em))
            e['first_faint_transit'] = q(tcb_date(on.t_first), 'UTC date of the first transit of the first faint visit (the onset lies between the two dates)',
                                         err=None, value_off=r(on.off), value_off_err=r(on.em))
            nxt = [x for x in FADES[name] if x['search_from'] > fd['search_from']]
            after = s.iloc[k:]
            if nxt:                                   # a following fade ends the search for this one's recovery
                after = after[after.yr < nxt[0]['search_from']]
            bad = after[after.off > RECOVERED]
            if len(bad) == 0:
                rec = after.iloc[0]
            elif bad.index[-1] == after.index[-1]:
                rec = None
            else:
                rec = after.loc[bad.index[-1] + 1]
            if rec is not None:
                e['recovery_visit'] = q(tcb_date(rec.t_first), 'UTC date of the first transit of the recovery visit (all later visits, up to the next fade, are within '
                                        'the recovered limit of the baseline)', value_off=r(rec.off), years_since_first_faint=r(rec.yr - on.yr, 2))
            else:
                e['recovery_visit'] = q(None, 'No recovery inside Gaia DR4 (the last visit is still faint; DR4 ends 2020.0)',
                                        last_visit_date=tcb_date(after.iloc[-1].t_last), last_visit_off=r(after.iloc[-1].off),
                                        last_visit_off_err=r(after.iloc[-1].em))
            if name == MCT and fd['name'] == 'fade_2_2018_on':
                v1, b1 = offsets(v0, BASELINE)
                w1 = v1[(v1.yr >= w.yr.min() - 1e-9) & (v1.yr <= w.yr.max() + 1e-9)]
                e['depth_median_vs_early_baseline'] = q(r(w1.off.median()), 'Same visits, against the early baseline 2014.5-2015.95 instead',
                                                        range=[r(w1.off.min()), r(w1.off.max())])
            o['fades'][fd['name']] = e
        # BP/RP are the same instrument and not independent evidence; only the G light curve is used.
        out[name] = o
    return out


# ===================================================================================================== DECam
def decam_section():
    d = pd.read_csv('decam_phot.csv')
    cols = [c for c in d.columns if c.startswith('off_')]
    d['night'] = d.exposure.str.split('_').str[1]
    out = {'_definition': q(None, 'Offset of the target from its own out-of-fade level in the same band: the median of the nightly means of the out-of-fade '
                                  'nights (the mean if fewer than 3 nights); aperture photometry against comparison stars of the same exposures; six '
                                  'configurations: 1.2/1.6/2.2 arcsec aperture, grey or colour term (configurations without a solution are skipped). '
                                  'value = median over the configurations and exposures of the night, range = their min and max. '
                                  'sigma = quadrature sum of 0.01 mag (assumed floor), the scatter between baseline nights (median over configurations; '
                                  'left out where there is a single baseline night and it cannot be measured) and the largest scatter of comparison '
                                  'stars treated as targets. significance = value / sigma. Where baseline_nights_in_band is 1 the sigma rests on the '
                                  'assumed floor and the comparison scatter alone (single_baseline_night = true). Rows with reliable = false (MCT 0413 '
                                  'i and z: blended with the M dwarf 2.7 arcsec away, so the result depends on seeing) carry no significance and are not claims. '
                                  'comp_colour_extrap_range = lowest and highest, over the six configurations, of the comparison-star offsets of that night '
                                  'regressed on Gaia BP-RP and extrapolated to the target colour: the offset a colour-dependent zero-point change would predict.')}
    rows = []
    for (star, band), g in d.groupby(['star', 'band']):
        base = g[~g.excluded_from_baseline]
        sds = []
        for c in cols:
            nm = base.groupby('night')[c].mean()
            if len(nm) >= 2:
                sds.append(float(np.std(nm.values, ddof=1)))
        bsd = float(np.median(sds)) if sds else np.nan
        nbase = int(base.night.nunique())
        for night, h in g[g.excluded_from_baseline].groupby('night'):
            vals = h[cols].values.ravel()
            sigma = float(np.sqrt(0.01 ** 2 + (0.0 if np.isnan(bsd) else bsd) ** 2 + (0.0 if np.isnan(h.comp_sd.max()) else h.comp_sd.max()) ** 2))
            ce = h[['comp_colour_extrap_min', 'comp_colour_extrap_max']]
            val = float(np.median(vals))
            rows.append(dict(star=star, band=band, utc_date=h.utc_date.iloc[0], n_exposures=int(len(h)), value=val, lo=float(vals.min()),
                             hi=float(vals.max()), sigma=sigma, sig=val / sigma, base_nights=nbase, base_sd=bsd,
                             comp_sd_max=float(h.comp_sd.max()), n_comp=int(h.n_comp.min()), n_comp_ge=int(h.comp_n_ge_target.max()),
                             gaia=bool(h.after_last_normal_gaia_visit.iloc[0]), ztf=bool(h.in_ztf_fade_window.iloc[0]),
                             cx=[float(ce.comp_colour_extrap_min.min()), float(ce.comp_colour_extrap_max.max())],
                             n_cfg=int(h.n_configs_used.min()),
                             exposures=list(h.exposure)))
    for star in (MCT, PG, J13):
        lst = []
        for x in sorted([x for x in rows if x['star'] == star], key=lambda x: (x['utc_date'], x['band'])):
            unreliable = x['star'] == MCT and x['band'] in ('i', 'z')
            lst.append(dict(night=x['utc_date'], band=x['band'], n_exposures=x['n_exposures'], exposures=x['exposures'],
                            after_last_normal_gaia_visit=x['gaia'], in_ztf_fade_window=x['ztf'],
                            reliable=not unreliable,
                            single_baseline_night=x['base_nights'] == 1,
                            offset=q(r(x['value']), 'Median offset of the night (positive = fainter) in this band', err=r(x['sigma']),
                                     range=[r(x['lo']), r(x['hi'])]),
                            significance=q(None if unreliable else r(x['sig'], 1), 'offset / sigma (sigma as defined at the top of this section); null for unreliable rows'),
                            comp_colour_extrap_range=[r(x['cx'][0]), r(x['cx'][1])],
                            configurations_used_min=x['n_cfg'],
                            baseline_nights_in_band=x['base_nights'], baseline_night_scatter=r(x['base_sd']),
                            comparison_scatter_largest=r(x['comp_sd_max']), comparison_stars=x['n_comp'],
                            comparison_stars_as_deep_as_target=x['n_comp_ge']))
        out[star] = lst
    # Baseline repeatability of the principal bands (g for J0013 and MCT 0413, r for PG 1526)
    base_info = {}
    for star, band in ((J13, 'g'), (MCT, 'g'), (PG, 'r')):
        x = [y for y in rows if y['star'] == star and y['band'] == band][0]
        base_info[f'{star} {band}'] = dict(baseline_nights=x['base_nights'], night_to_night_scatter=r(x['base_sd']))
    out['_baseline_repeatability'] = q(sum(v['baseline_nights'] for v in base_info.values()),
                                       'Number of out-of-fade nights in the principal bands (g: J0013, MCT 0413; r: PG 1526), with their night-to-night scatter (mag)',
                                       per_star_band=base_info)
    allfade = [x for x in rows if x['gaia']]
    out['_all_after_last_normal_gaia_visit_faint'] = q(bool(all(x['value'] > 0.05 for x in allfade)),
                                                'Every flagged night (after_last_normal_gaia_visit: after the last normal Gaia visit and, for the 2016 fades, before recovery; '
                                                'for MCT 0413 the nights 2018-11-18 and 2018-11-27 precede the first faint Gaia visit of 2018-11-30) has median offset above 0.05 mag, '
                                                'in every band measured, including the unreliable MCT 0413 i and z rows',
                                                n_nights_bands=len(allfade), smallest_offset=r(min(x['value'] for x in allfade)))
    return out


# ===================================================================================================== ASAS-SN
def off_window(n, ref, win, nmin=5):
    """Offset (mag) of the median nightly flux in `win` against that in `ref`, with its error; None if too few nights."""
    a = n[(n.decimal_year >= ref[0]) & (n.decimal_year < ref[1])].rel_flux
    b = n[(n.decimal_year >= win[0]) & (n.decimal_year < win[1])].rel_flux
    if len(a) < nmin or len(b) < nmin:
        return None
    fr, fs = float(np.median(a)), float(np.median(b))
    efr = 1.2533 * 1.4826 * np.median(np.abs(a - fr)) / np.sqrt(len(a))
    efs = 1.2533 * 1.4826 * np.median(np.abs(b - fs)) / np.sqrt(len(b))
    return -2.5 * np.log10(fs / fr), 1.0857 * float(np.hypot(efs / fs, efr / fr)), int(len(b)), int(len(a))


def combine(parts):
    """Inverse-variance mean of [(off, err, n, nref, camera)]."""
    parts = [p for p in parts if p is not None and p[1] > 0]
    if not parts:
        return None
    w = np.array([1 / p[1] ** 2 for p in parts])
    return float(np.sum(w * np.array([p[0] for p in parts])) / w.sum()), float(1 / np.sqrt(w.sum())), sum(p[2] for p in parts)


def asassn_window(a, star, field, band, ref, win):
    parts = []
    for cam, n in a[(a.star == star) & (a.field == field) & (a.band == band)].groupby('camera'):
        o = off_window(n, ref, win)
        if o is not None:
            parts.append(o + (cam,))
    c = combine(parts)
    if c is None:
        return None
    return dict(value=r(c[0]), err=r(c[1]), nights=c[2], per_camera={p[4]: [r(p[0]), r(p[1]), p[2]] for p in parts})


def asassn_section():
    a = pd.read_csv('asassn_nightly.csv')
    st = pd.read_csv('asassn_mct0413_comparison_steps.csv')
    out = {'_definition': q(None, 'ASAS-SN Sky Patrol V3 nightly means of target flux divided by the median of its comparison stars, per camera; '
                                  'offset = -2.5 log10(median nightly flux in the window / median in the reference window), per camera against its own '
                                  'reference, then inverse-variance mean over cameras. Error = 1.2533 x 1.4826 MAD / sqrt(nights) of both windows. At least 5 nights each.')}
    # ---- MCT 0413 step (g, camera bl), same camera and same season
    n = a[(a.star == MCT) & (a.band == 'g') & (a.camera == 'bl')]
    t = off_window(n, (2018.50, 2018.86), (2018.91, 2019.30), nmin=8)
    cv, ce = st.step_mag.values, st.step_err.values
    bright = st.asassn_mag.values < 16.6
    col = st.gaia_bp_rp.values
    ok = np.isfinite(col)
    A = np.vstack([np.ones(ok.sum()), col[ok] - (-0.50)]).T
    sol, *_ = np.linalg.lstsq(A, cv[ok], rcond=None)
    rr = cv[ok] - A @ sol
    cov = np.linalg.inv(A.T @ A) * np.sum(rr ** 2) / (ok.sum() - 2)
    step = dict(
        how_to_quote='Quote the step as +0.097 with the comparison-star spread, not as a +-0.015 significance: none of the 34 comparison stars measured the same way reaches it '
                     '(the 17 bright ones scatter by sd 0.025). The error on target_step is the target\'s own scatter between nights; a colour-dependent zero-point change '
                     'cannot be excluded at about half the step (colour_trend_at_target_colour; comparison colours span BP-RP 0.52-1.61, the target is at -0.50).',
        target_step=q(r(t[0]), 'MCT 0413 g, camera bl only: median nightly flux 2018.91-2019.30 against 2018.50-2018.86 (the onset falls between)',
                      err=r(t[1]), nights_before=t[3], nights_after=t[2]),
        comparison_stars_n=q(int(len(cv)), 'Comparison stars measured the same way, each against its own leave-one-out ensemble (at least 8 nights each side)'),
        comparison_stars_reaching_target=q(int(np.sum(cv >= t[0])), 'Comparison stars whose step is at least the target step'),
        comparison_scatter_sd=q(r(cv.std(ddof=1)), 'Standard deviation of the comparison steps (mag)', mean=r(cv.mean()), min=r(cv.min()), max=r(cv.max()),
                                robust_sd=r(robust_sd(cv)), median_formal_err=r(np.median(ce))),
        target_vs_comparison_z=q(r((t[0] - cv.mean()) / cv.std(ddof=1), 2), 'Target step minus comparison mean, over comparison sd'),
        bright_comparison_stars=q(int(bright.sum()), 'Comparison stars with ASAS-SN catalogue mag < 16.6', sd=r(cv[bright].std(ddof=1)), max=r(cv[bright].max())),
        colour_trend_at_target_colour=q(r(sol[0]), 'Comparison steps regressed on Gaia BP-RP, evaluated at the target colour (-0.50): the step a colour-dependent '
                                                   'zero-point change would predict for the target', err=r(np.sqrt(cov[0, 0])), slope_per_mag=r(sol[1]),
                                        bp_rp_range=[r(col[ok].min(), 2), r(col[ok].max(), 2)]))
    # onset bracket: best two-level (median) split of the nightly g offsets of camera bl, 2018.5-2019.0 (L1 cost)
    y = n[(n.decimal_year >= 2018.5) & (n.decimal_year < 2019.0)].sort_values('night_jd')
    m = -2.5 * np.log10(y.rel_flux.values)
    nj = y.night_jd.values
    cost = []
    for k in range(5, len(m) - 5):
        cost.append((float(np.sum(np.abs(m[:k] - np.median(m[:k]))) + np.sum(np.abs(m[k:] - np.median(m[k:])))), int(nj[k - 1]), int(nj[k])))
    cost.sort()
    c0 = cost[0]
    step['onset_bracket'] = q([jd_date(c0[1] + 0.66), jd_date(c0[2] + 0.66)],
                              'Last night before and first night after the best two-level split of the camera-bl nightly g series 2018.5-2019.0 '
                              '(minimum summed absolute deviation); the date is the UTC date of the night (nights are floor(bjd - 0.3))',
                              err='+-2 days (nightly scatter about 0.04 mag; the next-best splits are adjacent nights)',
                              cost_best=r(c0[0], 3), cost_next_best=r(cost[1][0], 3))
    out['MCT 0413-4029 step'] = step
    # ---- MCT 0413 other windows
    f = 'F0418-42_2302'
    out['MCT 0413-4029 windows'] = {
        'g_2018.91_2020.0_vs_2017.5_2018.8': asassn_window(a, MCT, f, 'g', (2017.5, 2018.8), (2018.91, 2020.0)),
        'g_2018.91_2019.30_vs_2017.5_2018.8': asassn_window(a, MCT, f, 'g', (2017.5, 2018.8), (2018.91, 2019.30)),
        'V_fade1_2016.40_2017.25_vs_2014.5_2016.25': asassn_window(a, MCT, f, 'V', (2014.5, 2016.25), (2016.40, 2017.25)),
        'V_quiet_2017.5_2018.8_vs_2014.5_2016.25': asassn_window(a, MCT, f, 'V', (2014.5, 2016.25), (2017.5, 2018.8)),
        '_note': 'V band: the star is as faint in 2017.5-2018.8 (+0.055) as in the 2016-17 window (+0.057), so V gives NO evidence for fade 1 and must not be cited as support; the g step (fade 2) is the only ASAS-SN evidence for this star.'}
    # ---- J0013 in V 2016.3-2016.8, two cameras (one per ASAS-SN field)
    parts, per = [], {}
    for field in ('F0027-74_2726', 'F2359-74_2783'):
        for cam, nn in a[(a.star == J13) & (a.field == field) & (a.band == 'V')].groupby('camera'):
            o = off_window(nn, (2014.5, 2016.20), (2016.30, 2016.80))
            if o is not None:
                parts.append(o + (cam,))
                per[f'{field} camera {cam}'] = q(r(o[0]), 'V offset 2016.30-2016.80 against 2014.5-2016.20, this camera', err=r(o[1]), nights=o[2], nights_reference=o[3])
    c = combine(parts)
    out['WD J0013-7518 V 2016.3-2016.8'] = dict(
        per_camera=per, combined=q(r(c[0]), 'Inverse-variance mean of the cameras that have at least 5 nights in both windows', err=r(c[1]), cameras=len(parts)),
        note='WEAK, do not quote the combined value or a significance as support: one camera (bg) gives about +0.08 but its reference window holds only about '
             '22 nights, all from late 2015 (the camera starts at 2015.69), and it stays about +0.09 in 2016.8-2017.3 when Gaia has already recovered to +0.02 to +0.05; '
             'camera bh gives about +0.04. Treat as at most weak, camera-dependent hints.')
    yrs = {}
    for field in ('F0027-74_2726', 'F2359-74_2783'):
        for y0 in (2018, 2020, 2022, 2024, 2026):
            yrs[f'{field} {y0}'] = asassn_window(a, J13, field, 'g', (2017.5, 2026.9), (y0, y0 + 1))
    out['WD J0013-7518 g later years'] = dict(values=yrs, note='Offset of each calendar year against the whole 2017.5-2026.9 g level of the same camera; no repeat of the 2016 fade is seen.')
    return out


# ===================================================================================================== ZTF
SEG = [(2018.0, 2018.75), (2019.5, 2022.2), (2022.3, 2022.75), (2022.75, 2023.25), (2023.25, 2023.75), (2024.0, 2025.0), (2025.0, 2025.8)]


def ztf_section():
    z = pd.read_csv('ztf_pg1526.csv')
    out = {'_definition': q(None, 'Per ZTF image, the target magnitude minus its own median, minus the median of the other comparison stars on the same image '
                                  '(no colour term; r is the clean band). Level = median of the images in the season minus the median of 2019.5-2022.2, '
                                  'error = 1.2533 x 1.4826 MAD / sqrt(images). comparison_sd = standard deviation of the same level for the comparison stars '
                                  'treated as targets.')}
    for f, nm in (('zr', 'r'), ('zg', 'g')):
        zf = z[z['filter'] == f]
        lv = {}
        for s, x in zf.groupby('star'):
            ref = x[(x.decimal_year >= 2019.5) & (x.decimal_year < 2022.2)].rel_mag
            row = []
            for lo, hi in SEG:
                y = x[(x.decimal_year >= lo) & (x.decimal_year < hi)].rel_mag
                if len(y) >= 5:
                    row.append((float(np.median(y) - np.median(ref)), float(1.2533 * 1.4826 * np.median(np.abs(y - y.median())) / np.sqrt(len(y))), int(len(y))))
                else:
                    row.append((np.nan, np.nan, int(len(y))))
            lv[s] = row
        ncomp = len([s for s in lv if s != 'target'])
        segs = []
        for k, (lo, hi) in enumerate(SEG):
            cvv = np.array([lv[s][k][0] for s in lv if s != 'target'])
            cvv = cvv[np.isfinite(cvv)]
            tv = lv['target'][k]
            segs.append(dict(season=f'{lo}-{hi}', is_reference=(lo == 2019.5),
                             level=q(r(tv[0]), f'ZTF {nm} median level of the target in this season against 2019.5-2022.2 (positive = fainter)', err=r(tv[1]),
                                     images=tv[2]),
                             comparison_stars=int(len(cvv)),
                             comparison_sd=r(cvv.std(ddof=1)) if len(cvv) > 1 and lo != 2019.5 else None,
                             comparison_max_abs=r(np.max(np.abs(cvv))) if len(cvv) and lo != 2019.5 else None))
        out[f'PG 1526+014 ZTF {nm}'] = dict(comparison_stars=ncomp, seasons=segs)
    return out


# ===================================================================================================== controls
def controls_section():
    c = pd.read_csv('controls.csv')
    d = pd.read_csv('gaia_dr4_epoch.csv')
    tg = {}
    for sid, name in SID.items():
        m = metrics(d[d.source_id == sid])
        tg[name] = m
    out = {'_definition': q(None, 'Control stars: Gaia DR4 transits reduced with the same visit code as the targets (visit_metrics.py). A = level change 2016.0-2017.0 '
                                  'against 2014.6-2015.9; S = step across the Gaia refocus of 3 December 2018 (2018.95-2020.1 against 2017.5-2018.85); '
                                  'D100 = deepest coherent fade lasting 100-250 days (5 sigma). Fractions are the number of controls whose value is at least '
                                  "the target's, with the 95 percent Clopper-Pearson upper limit on the fraction."),
           'targets': {k: {m: r(v[m]) for m in ('A', 'S', 'D100', 'D100_from', 'D100_to')} for k, v in tg.items()}}
    rename = {'A': 'A_2016_level_change', 'S': 'S_dec2018_step', 'D100': 'D100_deepest_fade'}
    samples = {}
    for s, x in c.groupby('sample', sort=False):
        e = {'n_stars': int(len(x)), 'bp_rp_range': [r(x.bp_rp.min(), 2), r(x.bp_rp.max(), 2)],
             'G_range': [r(x.G_dr4.min(), 2), r(x.G_dr4.max(), 2)]}
        for key, col in rename.items():
            v = x[col].dropna()
            row = dict(n=int(len(v)), median=r(v.median()), max=r(v.max()),
                       star_with_max=int(x.loc[v.idxmax(), 'source_id']),
                       n_at_least_0_05=int((v >= 0.05).sum()), n_at_least_0_03=int((v >= 0.03).sum()))
            for name, m in tg.items():
                val = m[key]
                if val > 0 and not (key == 'S' and name != MCT) and not (key == 'S' and val <= 0):
                    k = int((v >= val).sum())
                    row[f'at_least_{name}'] = q(k, f'Controls with {key} at least the {name} value {r(val)} (of {len(v)}); 95 percent upper limit on the fraction in ul95',
                                                err=None, target_value=r(val), fraction=r(k / len(v), 5), ul95=r(clopper_upper(k, len(v)), 5))
            if key == 'D100':
                top = x.sort_values(col, ascending=False).head(5)
                row['top5'] = [dict(source_id=int(t.source_id), D100=r(t.D100_deepest_fade), from_yr=r(t.D100_from, 2), to_yr=r(t.D100_to, 2),
                                    bp_rp=r(t.bp_rp, 2), visit_scatter=r(t.visit_scatter)) for t in top.itertuples()]
            e[key] = row
        samples[s] = e
    sg = c[(c['sample'] == 'singles') & (c.bp_rp < -0.4) & (c.G_dr4 > 15.6) & (c.G_dr4 < 17.3)]
    samples['singles']['matched_subset_bp_rp_lt_-0.4_G_15.6_17.3'] = dict(n=int(len(sg)), A_median=r(sg.A_2016_level_change.median()),
                                                                          A_max=r(sg.A_2016_level_change.max()), D100_max=r(sg.D100_deepest_fade.max()))
    out['samples'] = samples
    ex = c[(c.A_2016_level_change >= 0.05) | (c.S_dec2018_step >= 0.05) | (c.D100_deepest_fade >= 0.05)]
    out['controls_at_least_0_05'] = dict(
        note='Controls with A, S or D100 of at least 0.05 mag, by sample. All are noisy (visit scatter 0.025-0.20 mag). Say "none of the 651 hot single '
             'controls"; the other samples are not clean of such stars.',
        stars=[dict(source_id=int(t.source_id), sample=t.sample, bp_rp=t.bp_rp, A=r(t.A_2016_level_change), S=r(t.S_dec2018_step), D100=r(t.D100_deepest_fade),
                    D100_from=r(t.D100_from, 2), D100_to=r(t.D100_to, 2), visit_scatter=r(t.visit_scatter)) for t in ex.itertuples()],
        n_per_sample={s_: int((ex['sample'] == s_).sum()) for s_ in c['sample'].unique()})
    out['all_controls'] = dict(n=int(len(c)), n_with_A_S_or_D100_at_least_0_05=int(((c.A_2016_level_change >= 0.05) | (c.S_dec2018_step >= 0.05) |
                                                                                   (c.D100_deepest_fade >= 0.05)).sum()),
                               n_hot_single_with_any_at_least_0_05=int(((c['sample'] == 'singles') & ((c.A_2016_level_change >= 0.05) | (c.S_dec2018_step >= 0.05) |
                                                                                                      (c.D100_deepest_fade >= 0.05))).sum()))
    n_found, n_searched = 3, 1865   # discovery counts from the survey: INPUTS typed in here, not recomputed from the CSVs
    rate = n_found / n_searched
    out['expected_in_controls_if_same_rate'] = q(r(651 * rate, 2), 'Expected number of fades like the three targets among the 651 hot single controls if controls were '
                                                 'as likely as the survey sample (about 1; inputs typed into this script, not computed from the CSVs: 3 found among about 1,865 hot white-dwarf-like stars. A smaller '
                                                 'expected number quoted elsewhere refers to a 238-star white-dwarf-like subset that this script does not produce.)',
                                                 err=None, rate=r(rate, 5), upper_limit_on_fraction_if_none_found=r(clopper_upper(0, 651), 5))
    return out


def main():
    res = {'_readme': 'Sign: offset in mag, positive = fainter. Each instrument is relative to its own pre-fade/out-of-fade level. Epoch = decimal year.',
           'gaia_dr4': gaia_section(), 'decam': decam_section(), 'asassn': asassn_section(), 'ztf': ztf_section()}
    res['controls'] = controls_section()
    res['_left_out'] = [
        'ASAS-SN camera bH of MCT 0413 (489 nights, no data in the 2017.5-2018.8 reference window); excluded from the figure',
        'DECam Y band (blended and unreliable; never used); DECam i and z of MCT 0413 are listed but flagged reliable = false (blend with the M dwarf 2.7 arcsec away)',
        'PG 1526+014 DECam g: 3 of 16 exposures have no solution in any configuration and the 2.2 arcsec solutions are NaN, so 4 of 6 configurations are used for the rest (n_configs_used); g is not quoted for PG 1526',
        'ASAS-SN MCT 0413 g levels after 2020 are not shown or quoted: the comparison stars drift by 0.014-0.035 mag per year, so the level is not established',
                        'DECam image cutouts (FITS, about 800 MB) and the aperture flux tables: decam_photometry.py rebuilds them from the NOIRLab archive',
                        'ASAS-SN raw light curves (86 MB) and ASAS-SN of PG 1526+014 (not re-fetched; weak)',
                        'ASAS-SN MCT 0413 yearly levels 2020-2026 against bright comparison stars (1-3 sigma per year, not established)',
                        'TESS, SkyMapper, VISTA Ks, Gaia BP/RP (BP/RP and the two fields of view are the same instrument as G), ATLAS (needs a login)',
                        'Search-trials and onset-coincidence estimates; the ZTF g band beyond the table (colour-term dependent; quote r)']
    txt = json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    open('numbers.json', 'w').write(txt + '\n')
    print(txt)


if __name__ == '__main__':
    main()
