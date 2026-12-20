"""Reproduce the Gaia DR4 test of HD 70573 b (Setiawan et al. 2007): standalone, numpy only.

Inputs (same directory): transits_<rule>.csv, the binned DR4 along-scan transits of Gaia DR4 3090083696499829376.

For each background (5-, 7-, 9-parameter, ESA orthogonal polynomials, with and without the colour term) and each
binning rule, fit background + 4 Thiele-Innes constants at the published period/eccentricity/periastron, then compute
q = min over (i, Omega, omega) of the Mahalanobis distance from the fitted constants to the claimed orbit family
(a0 = a1 sin i / sin i). q is chi-square with 2 dof. Adverse cases lower K by 1 or 3 sigma, set e = 0.3, 0.4 or 0.5
(the range the finding claims) and free the phase. Each locked fit is run with two excess-noise treatments (jitter fit with the orbit, or on the background alone).
Calibration injects the claimed orbit into the real transits at isotropic orientations.

    python3 hd70573_reproduce.py            # writes results.json next to this file
"""
from __future__ import annotations

import csv
import itertools
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TAU = 2 * math.pi
YEAR = 365.25
JD_J2017_5 = 2457936.875
TA_YR, TB_YR = 1.5, 2.0                      # ESA DR4 Eq. 11.5 orthogonalisation constants
RULES = ('include_dropped_flagged', 'esa_full_span', 'esa_timecut')
ADVERSE_E = (0.3, 0.4, 0.5)          # the eccentricity range the finding claims to exclude

# Setiawan et al. (2007, ApJ 660, L145)
P_DAYS, P_ERR, E, TP_JD, OMEGA_DEG, K_MS, K_ERR = 851.8, 11.6, 0.40, 2452106.54, 269.6, 148.5, 16.5
PARALLAX_MAS = 16.9818                       # DR4 parallax, bias-corrected


def a1sini_mas(K=K_MS, P=P_DAYS, e=E, plx=PARALLAX_MAS):
    au = K * P * 86400 * math.sqrt(1 - e * e) / TAU / 1.495978707e11
    return au * plx


def load(rule):
    with open(HERE / f'transits_{rule}.csv') as fh:
        rows = list(csv.DictReader(fh))
    col = lambda k: np.array([float(r[k]) for r in rows])
    return dict(t=col('t_days'), psi=col('psi_rad'), pf=col('parallax_factor_al'), w=col('w_al_mas'),
                s=col('sigma_al_mas'), cf=col('colour_factor_al'))


def background(d, order, colour):
    sp, cp, tau = np.sin(d['psi']), np.cos(d['psi']), d['t'] / YEAR
    cols = [sp, cp, d['pf']]
    if order >= 1:
        cols += [sp * tau, cp * tau]
    if order >= 2:
        t2 = 0.5 * (tau * tau - TA_YR ** 2)
        cols += [sp * t2, cp * t2]
    if order >= 3:
        t3 = (tau * tau - TB_YR ** 2) * tau / 6
        cols += [sp * t3, cp * t3]
    if colour:
        cols.append(d['cf'])
    return np.column_stack(cols)


def kepler_xy(t, P, e, M0):
    M = TAU * t / P + M0
    Ea = M.copy()
    for _ in range(60):
        Ea = Ea - (Ea - e * np.sin(Ea) - M) / (1 - e * np.cos(Ea))
    return np.cos(Ea) - e, math.sqrt(1 - e * e) * np.sin(Ea)


def orbit_basis(d, P, e, M0):
    X, Y = kepler_xy(d['t'], P, e, M0)
    sp, cp = np.sin(d['psi']), np.cos(d['psi'])
    return np.column_stack([X * cp, X * sp, Y * cp, Y * sp])


def m0_from_tp(tp, P):
    return (TAU * (JD_J2017_5 - tp) / P) % TAU


def fit(M, y, s, jitter_from=None):
    """Maximum-likelihood jitter (on `jitter_from` if given, else on M), then weighted least squares on M.

    Fitting the jitter on the background alone, as here, lets unmodelled signal inflate the errors: the conservative
    choice for an exclusion. Returns beta, cov, jitter."""
    if jitter_from is not None:
        j = fit(jitter_from, y, s)[2]
        v = s * s + j * j
        Mw = M / np.sqrt(v)[:, None]
        beta = np.linalg.lstsq(Mw, y / np.sqrt(v), rcond=None)[0]
        return beta, np.linalg.inv(Mw.T @ Mw), j
    def solve(j2):
        v = s * s + j2
        Mw, yw = M / np.sqrt(v)[:, None], y / np.sqrt(v)
        beta = np.linalg.lstsq(Mw, yw, rcond=None)[0]
        return beta, y - M @ beta, v, Mw
    j2 = 0.0
    for _ in range(20):
        _, r, v, _ = solve(j2)
        g = lambda x: float(np.sum(r * r / (s * s + x) ** 2 - 1 / (s * s + x)))
        if g(0.0) <= 0:
            j2 = 0.0
            break
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if g(mid) > 0 else (lo, mid)
        j2 = 0.5 * (lo + hi)
    beta, r, v, Mw = solve(j2)
    return beta, np.linalg.inv(Mw.T @ Mw), math.sqrt(j2)


def thiele(a0, inc, w, O):
    return np.array([a0 * (math.cos(w) * math.cos(O) - math.sin(w) * math.sin(O) * math.cos(inc)),
                     a0 * (math.cos(w) * math.sin(O) + math.sin(w) * math.cos(O) * math.cos(inc)),
                     a0 * (-math.sin(w) * math.cos(O) - math.cos(w) * math.sin(O) * math.cos(inc)),
                     a0 * (-math.sin(w) * math.sin(O) + math.cos(w) * math.cos(O) * math.cos(inc))])


def q_to_claim(ti, cinv, a1, omega=None, n=36, return_params=False):
    """Min Mahalanobis distance to the claimed family over cos i, Omega (and omega if free). Grid + coordinate polish."""
    ws = [math.radians(omega)] if omega is not None else list(np.linspace(0, TAU, n, endpoint=False))
    best = (np.inf, None)
    for ci in np.linspace(-0.995, 0.995, 41):
        inc = math.acos(ci)
        a0 = a1 / math.sin(inc)
        for O in np.linspace(0, TAU, 2 * n, endpoint=False):   # full circle: with omega fixed, Omega + 180 deg is a different orbit
            for w in ws:
                dv = ti - thiele(a0, inc, w, O)
                q = float(dv @ cinv @ dv)
                if q < best[0]:
                    best = (q, [ci, O, w])
    x = np.array(best[1])
    step = np.array([0.05, 0.1, 0.1 if omega is None else 0.0])
    q0 = best[0]
    for _ in range(200):
        improved = False
        for k in range(3):
            if step[k] == 0:
                continue
            for sgn in (1, -1):
                y = x.copy()
                y[k] += sgn * step[k]
                y[0] = min(max(y[0], -0.999), 0.999)
                inc = math.acos(y[0])
                dv = ti - thiele(a1 / math.sin(inc), inc, y[2], y[1])
                q = float(dv @ cinv @ dv)
                if q < q0:
                    q0, x, improved = q, y, True
        if not improved:
            step /= 2
            if step.max() < 1e-4:
                break
    if return_params:
        inc = math.acos(x[0])
        return q0, dict(inc=inc, Omega=float(x[1]), omega=float(x[2]), a0=a1 / math.sin(inc))
    return q0


def sigma_from_q(q):
    """Gaussian-equivalent two-sided sigma for chi-square with 2 dof: p = exp(-q/2)."""
    p = math.exp(-q / 2)
    lo, hi = 0.0, 40.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if math.erfc(mid / math.sqrt(2)) > p else (lo, mid)
    return 0.5 * (lo + hi), p


def ti_fit(d, order, colour, P=P_DAYS, e=E, M0=None, noise='joint'):
    """noise='joint': excess-noise jitter fit by ML on background + orbit (as in the hostile review).
    noise='background': jitter fit on the background alone, so any unmodelled signal inflates the errors (stricter)."""
    M0 = m0_from_tp(TP_JD, P) if M0 is None else M0
    Mb = background(d, order, colour)
    M = np.hstack([Mb, orbit_basis(d, P, e, M0)])
    beta, cov, jit = fit(M, d['w'], d['s'], jitter_from=Mb if noise == 'background' else None)
    return beta[-4:], cov[-4:, -4:], jit


def locked(d, order, colour, a1, noise='joint'):
    ti, cov, jit = ti_fit(d, order, colour, noise=noise)
    q = q_to_claim(ti, np.linalg.inv(cov), a1, omega=OMEGA_DEG)
    a0_free = math.sqrt(0.5 * float(ti @ ti) + math.sqrt(max(0.0, 0.25 * float(ti @ ti) ** 2 - (ti[0] * ti[3] - ti[1] * ti[2]) ** 2)))
    return q, a0_free, jit


def free_phase(d, order, colour, a1, e=E, n_phase=36):
    """Phase free (M0 profiled), omega free: the minimum q over phases."""
    return min(q_to_claim(*(lambda t, c: (t, np.linalg.inv(c)))(*ti_fit(d, order, colour, e=e, M0=m)[:2]), a1, n=24)
               for m in np.linspace(0, TAU, n_phase, endpoint=False))


def calibration(d, a1, n=40, seed=1):
    rng = np.random.default_rng(seed)
    M0 = m0_from_tp(TP_JD, P_DAYS)
    B = orbit_basis(d, P_DAYS, E, M0)
    qs = []
    for _ in range(n):
        inc = math.acos(rng.uniform(-0.99, 0.99))
        O = rng.uniform(0, TAU)
        inj = dict(d, w=d['w'] + B @ thiele(a1 / math.sin(inc), inc, math.radians(OMEGA_DEG), O))
        ti, cov, _ = ti_fit(inj, 2, True)
        qs.append(q_to_claim(ti, np.linalg.inv(cov), a1, omega=OMEGA_DEG))
    return qs


def main():
    a1 = a1sini_mas()
    out = dict(source_id=3090083696499829376, a1sini_mas_predicted=round(a1, 4), locked={},
               locked_background_jitter={}, adverse={})
    for key, noise in (('locked', 'joint'), ('locked_background_jitter', 'background')):
        for rule in RULES:
            d = load(rule)
            for order in (1, 2, 3):
                for colour in (False, True):
                    q, a0, jit = locked(d, order, colour, a1, noise=noise)
                    sig, p = sigma_from_q(q)
                    out[key][f'{rule}|{2 * order + 3}p|colour={colour}'] = dict(
                        n=len(d['t']), q=round(q, 2), sigma=round(sig, 2), a0_free_mas=round(a0, 4),
                        jitter_mas=round(jit, 4))
    d = load('esa_timecut')                  # stress corners on 9p + colour, ESA time cut
    for (klabel, K), e in itertools.product((('K-1sigma', K_MS - K_ERR), ('K-3sigma', K_MS - 3 * K_ERR)), ADVERSE_E):
        label = f'{klabel},e={e}'
        a1x = a1sini_mas(K=K, e=e)
        q = free_phase(d, 3, True, a1x, e=e)
        sig, p = sigma_from_q(q)
        out['adverse'][label] = dict(a1sini_mas=round(a1x, 4), q=round(q, 2), sigma=round(sig, 2), p=float(f'{p:.2g}'))
    worst = min(out['adverse'], key=lambda k: out['adverse'][k]['sigma'])
    out['adverse_worst'] = dict(case=worst, **out['adverse'][worst])
    qs = calibration(load(RULES[0]), a1)
    out['calibration'] = dict(n=len(qs), q_median=round(float(np.median(qs)), 2), q_max=round(max(qs), 2),
                              false_exclusions_at_3sigma=int(sum(sigma_from_q(q)[0] >= 3 for q in qs)))
    sigmas = [v['sigma'] for v in out['locked'].values()]
    out['locked_sigma_range'] = [min(sigmas), max(sigmas)]
    both = [v['sigma'] for k in ('locked', 'locked_background_jitter') for v in out[k].values()]
    out['locked_sigma_range_both_noise'] = [min(both), max(both)]
    accel = [v['sigma'] for k in ('locked', 'locked_background_jitter') for n, v in out[k].items() if '|5p|' not in n]
    out['locked_sigma_min_acceleration_modelled'] = min(accel)   # 7p/9p backgrounds model ESA's detected acceleration
    (HERE / 'results.json').write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ('a1sini_mas_predicted', 'locked_sigma_range', 'locked_sigma_range_both_noise',
                                     'locked_sigma_min_acceleration_modelled', 'adverse_worst', 'calibration')}, indent=1))


if __name__ == '__main__':
    main()
