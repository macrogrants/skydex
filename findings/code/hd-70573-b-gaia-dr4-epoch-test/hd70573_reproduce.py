"""Reproduce the Gaia DR4 test of HD 70573 b (Setiawan et al. 2007): standalone, standard library only.

Inputs (same directory): transits_<rule>.csv, the binned DR4 along-scan transits of Gaia DR4 3090083696499829376.

For each background (5-, 7-, 9-parameter, ESA orthogonal polynomials, with and without the colour term) and each
binning rule, fit background + 4 Thiele-Innes constants at the published period/eccentricity/periastron, then compute
q = min over (i, Omega, omega) of the Mahalanobis distance from the fitted constants to the claimed orbit family
(a0 = a1 sin i / sin i). q is chi-square with 2 dof. Adverse cases lower K by 1 or 3 sigma, set e = 0.3, 0.4 or 0.5
(the range the finding claims) and free the phase. Each locked fit is run with two excess-noise treatments (jitter fit with the orbit, or on the background alone).
Calibration injects the claimed orbit into the real transits at isotropic orientations.

    python3 hd70573_reproduce.py            # writes results.json next to this file

Runs on Python 3.9 or later with no third-party packages. The linear algebra (Householder least squares, small
matrix inverse) and the injection random stream (PCG64, the generator behind numpy.random.default_rng) are written
out below so that results.json is reproduced byte for byte.
"""
from __future__ import annotations

import csv
import itertools
import json
import math
import statistics
from pathlib import Path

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


def linspace(start, stop, num, endpoint=True):
    """numpy.linspace, value for value."""
    step = (stop - start) / (num - 1 if endpoint else num)
    out = [i * step + start for i in range(num)]
    if endpoint and num > 1:
        out[-1] = stop
    return out


class Pcg64:
    """The uniform stream of numpy.random.default_rng(seed): SeedSequence seeding, then PCG64 (XSL-RR 128/64)."""
    MULT = 0x2360ED051FC65DA44385DF649FCCF645
    M32, M64, M128 = (1 << 32) - 1, (1 << 64) - 1, (1 << 128) - 1

    def __init__(self, seed):
        if not 0 <= seed <= self.M32:
            raise ValueError('seed must fit in 32 bits')
        M32 = self.M32
        const = [0x43B0D7E5]

        def hashmix(value):
            value ^= const[0]
            const[0] = const[0] * 0x931E8875 & M32
            value = value * const[0] & M32
            return value ^ value >> 16

        def mix(x, y):
            value = (0xCA01F9DD * x - 0x4973F715 * y) & M32
            return value ^ value >> 16

        pool = [hashmix(seed if i == 0 else 0) for i in range(4)]
        for src in range(4):
            for dst in range(4):
                if src != dst:
                    pool[dst] = mix(pool[dst], hashmix(pool[src]))
        out_const, words = 0x8B51F9DD, []
        for i in range(8):
            value = pool[i % 4] ^ out_const
            out_const = out_const * 0x58F38DED & M32
            value = value * out_const & M32
            words.append(value ^ value >> 16)
        s = [words[2 * i] | words[2 * i + 1] << 32 for i in range(4)]
        self.inc = ((s[2] << 64 | s[3]) << 1 | 1) & self.M128
        self.state = 0
        self._step()
        self.state = (self.state + (s[0] << 64 | s[1])) & self.M128
        self._step()

    def _step(self):
        self.state = (self.state * self.MULT + self.inc) & self.M128

    def random(self):
        """Next double in [0, 1): bit for bit the value numpy's Generator.random() returns."""
        self._step()
        x, rot = (self.state >> 64) ^ (self.state & self.M64), self.state >> 122
        x = (x >> rot | x << (64 - rot)) & self.M64
        return (x >> 11) / 9007199254740992.0

    def uniform(self, low, high):
        # numpy may fuse this multiply-add, which can move the last bits; results.json is rounded far above that
        return low + (high - low) * self.random()


def weighted_lstsq(M, y, v):
    """Least squares of y on the rows of M with variances v, by Householder QR.

    Returns beta and the parameter covariance inv(Mw^T Mw), where Mw = M / sqrt(v)."""
    n, p = len(M), len(M[0])
    sd = [math.sqrt(x) for x in v]
    cols = [[M[i][j] / sd[i] for i in range(n)] for j in range(p)] + [[y[i] / sd[i] for i in range(n)]]
    R = [[0.0] * p for _ in range(p)]
    for k in range(p):
        h = cols[k][k:]
        norm = math.sqrt(math.fsum(a * a for a in h))
        if norm == 0.0:
            raise ValueError('design matrix is rank deficient')
        R[k][k] = -norm if h[0] > 0 else norm
        h[0] -= R[k][k]
        hh = math.fsum(a * a for a in h)
        for j in range(k + 1, p + 1):
            tail = cols[j][k:]
            f = 2.0 * math.fsum(a * b for a, b in zip(h, tail)) / hh
            cols[j][k:] = [b - f * a for a, b in zip(h, tail)]
            if j < p:
                R[k][j] = cols[j][k]
    beta = [0.0] * p
    for k in reversed(range(p)):
        beta[k] = (cols[p][k] - math.fsum(R[k][j] * beta[j] for j in range(k + 1, p))) / R[k][k]
    Rinv = [[0.0] * p for _ in range(p)]
    for c in range(p):
        Rinv[c][c] = 1.0 / R[c][c]
        for k in reversed(range(c)):
            Rinv[k][c] = -math.fsum(R[k][j] * Rinv[j][c] for j in range(k + 1, c + 1)) / R[k][k]
    cov = [[math.fsum(Rinv[a][j] * Rinv[b][j] for j in range(max(a, b), p)) for b in range(p)] for a in range(p)]
    return beta, cov


def inverse(A):
    """Inverse of a small square matrix by Gauss-Jordan elimination with partial pivoting."""
    n = len(A)
    W = [list(map(float, A[i])) + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for k in range(n):
        piv = max(range(k, n), key=lambda i: abs(W[i][k]))
        if W[piv][k] == 0.0:
            raise ValueError('matrix is singular')
        W[k], W[piv] = W[piv], W[k]
        W[k] = [x / W[k][k] for x in W[k]]
        for i in range(n):
            if i != k and W[i][k] != 0.0:
                f = W[i][k]
                W[i] = [x - f * z for x, z in zip(W[i], W[k])]
    return [row[n:] for row in W]


def load(rule):
    with open(HERE / f'transits_{rule}.csv') as fh:
        rows = list(csv.DictReader(fh))
    col = lambda k: [float(r[k]) for r in rows]
    return dict(t=col('t_days'), psi=col('psi_rad'), pf=col('parallax_factor_al'), w=col('w_al_mas'),
                s=col('sigma_al_mas'), cf=col('colour_factor_al'))


def background(d, order, colour):
    """Background design matrix, one row per transit."""
    rows = []
    for psi, t, pf, cf in zip(d['psi'], d['t'], d['pf'], d['cf']):
        sp, cp, tau = math.sin(psi), math.cos(psi), t / YEAR
        row = [sp, cp, pf]
        if order >= 1:
            row += [sp * tau, cp * tau]
        if order >= 2:
            t2 = 0.5 * (tau * tau - TA_YR ** 2)
            row += [sp * t2, cp * t2]
        if order >= 3:
            t3 = (tau * tau - TB_YR ** 2) * tau / 6
            row += [sp * t3, cp * t3]
        if colour:
            row.append(cf)
        rows.append(row)
    return rows


def kepler_xy(t, P, e, M0):
    X, Y = [], []
    for ti in t:
        M = TAU * ti / P + M0
        Ea = M
        for _ in range(60):
            Ea = Ea - (Ea - e * math.sin(Ea) - M) / (1 - e * math.cos(Ea))
        X.append(math.cos(Ea) - e)
        Y.append(math.sqrt(1 - e * e) * math.sin(Ea))
    return X, Y


def orbit_basis(d, P, e, M0):
    """Thiele-Innes design matrix, one row per transit."""
    X, Y = kepler_xy(d['t'], P, e, M0)
    return [[x * math.cos(psi), x * math.sin(psi), y * math.cos(psi), y * math.sin(psi)]
            for x, y, psi in zip(X, Y, d['psi'])]


def m0_from_tp(tp, P):
    return (TAU * (JD_J2017_5 - tp) / P) % TAU


def fit(M, y, s, jitter_from=None):
    """Maximum-likelihood jitter (on `jitter_from` if given, else on M), then weighted least squares on M.

    Fitting the jitter on the background alone, as here, lets unmodelled signal inflate the errors: the conservative
    choice for an exclusion. Returns beta, cov, jitter."""
    if jitter_from is not None:
        j = fit(jitter_from, y, s)[2]
        beta, cov = weighted_lstsq(M, y, [si * si + j * j for si in s])
        return beta, cov, j
    def solve(j2):
        beta, cov = weighted_lstsq(M, y, [si * si + j2 for si in s])
        return beta, [yi - math.fsum(m * b for m, b in zip(row, beta)) for yi, row in zip(y, M)], cov
    j2 = 0.0
    for _ in range(20):
        _, r, _ = solve(j2)
        g = lambda x: math.fsum(ri * ri / (si * si + x) ** 2 - 1 / (si * si + x) for ri, si in zip(r, s))
        if g(0.0) <= 0:
            j2 = 0.0
            break
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if g(mid) > 0 else (lo, mid)
        j2 = 0.5 * (lo + hi)
    beta, r, cov = solve(j2)
    return beta, cov, math.sqrt(j2)


def thiele(a0, inc, w, O):
    return [a0 * (math.cos(w) * math.cos(O) - math.sin(w) * math.sin(O) * math.cos(inc)),
            a0 * (math.cos(w) * math.sin(O) + math.sin(w) * math.cos(O) * math.cos(inc)),
            a0 * (-math.sin(w) * math.cos(O) - math.cos(w) * math.sin(O) * math.cos(inc)),
            a0 * (-math.sin(w) * math.sin(O) + math.cos(w) * math.cos(O) * math.cos(inc))]


def mahalanobis2(dv, cinv):
    return math.fsum(a * c * b for a, row in zip(dv, cinv) for c, b in zip(row, dv))


def q_to_claim(ti, cinv, a1, omega=None, n=36, return_params=False):
    """Min Mahalanobis distance to the claimed family over cos i, Omega (and omega if free). Grid + coordinate polish."""
    ws = [math.radians(omega)] if omega is not None else linspace(0, TAU, n, endpoint=False)
    # The grid is thiele() written out, with the trigonometry of each (Omega, omega) pair computed once.
    pairs = []
    for O in linspace(0, TAU, 2 * n, endpoint=False):   # full circle: with omega fixed, Omega + 180 deg is a different orbit
        for w in ws:
            cw, sw, cO, sO = math.cos(w), math.sin(w), math.cos(O), math.sin(O)
            pairs.append((cw * cO, sw * sO, cw * sO, sw * cO, O, w))
    t0, t1, t2, t3 = ti
    (c00, c01, c02, c03), (c10, c11, c12, c13), (c20, c21, c22, c23), (c30, c31, c32, c33) = cinv
    best = (math.inf, None)
    for ci in linspace(-0.995, 0.995, 41):
        inc = math.acos(ci)
        a0, cinc = a1 / math.sin(inc), math.cos(inc)
        for p1, p2, p3, p4, O, w in pairs:
            d0 = t0 - a0 * (p1 - p2 * cinc)
            d1 = t1 - a0 * (p3 + p4 * cinc)
            d2 = t2 - a0 * (-p4 - p3 * cinc)
            d3 = t3 - a0 * (-p2 + p1 * cinc)
            q = ((d0 * c00 + d1 * c10 + d2 * c20 + d3 * c30) * d0 + (d0 * c01 + d1 * c11 + d2 * c21 + d3 * c31) * d1
                 + (d0 * c02 + d1 * c12 + d2 * c22 + d3 * c32) * d2 + (d0 * c03 + d1 * c13 + d2 * c23 + d3 * c33) * d3)
            if q < best[0]:
                best = (q, [ci, O, w])
    x = list(best[1])
    step = [0.05, 0.1, 0.1 if omega is None else 0.0]
    q0 = best[0]
    for _ in range(200):
        improved = False
        for k in range(3):
            if step[k] == 0:
                continue
            for sgn in (1, -1):
                y = list(x)
                y[k] += sgn * step[k]
                y[0] = min(max(y[0], -0.999), 0.999)
                inc = math.acos(y[0])
                q = mahalanobis2([a - b for a, b in zip(ti, thiele(a1 / math.sin(inc), inc, y[2], y[1]))], cinv)
                if q < q0:
                    q0, x, improved = q, y, True
        if not improved:
            step = [v / 2 for v in step]
            if max(step) < 1e-4:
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
    """noise='joint': excess-noise jitter fit by ML on background + orbit.
    noise='background': jitter fit on the background alone, so any unmodelled signal inflates the errors (stricter)."""
    M0 = m0_from_tp(TP_JD, P) if M0 is None else M0
    Mb = background(d, order, colour)
    M = [rb + ro for rb, ro in zip(Mb, orbit_basis(d, P, e, M0))]
    beta, cov, jit = fit(M, d['w'], d['s'], jitter_from=Mb if noise == 'background' else None)
    return beta[-4:], [row[-4:] for row in cov[-4:]], jit


def locked(d, order, colour, a1, noise='joint'):
    ti, cov, jit = ti_fit(d, order, colour, noise=noise)
    q = q_to_claim(ti, inverse(cov), a1, omega=OMEGA_DEG)
    tt = math.fsum(v * v for v in ti)
    a0_free = math.sqrt(0.5 * tt + math.sqrt(max(0.0, 0.25 * tt ** 2 - (ti[0] * ti[3] - ti[1] * ti[2]) ** 2)))
    return q, a0_free, jit


def free_phase(d, order, colour, a1, e=E, n_phase=36):
    """Phase free (M0 profiled), omega free: the minimum q over phases."""
    return min(q_to_claim(*(lambda t, c: (t, inverse(c)))(*ti_fit(d, order, colour, e=e, M0=m)[:2]), a1, n=24)
               for m in linspace(0, TAU, n_phase, endpoint=False))


def calibration(d, a1, n=40, seed=1):
    rng = Pcg64(seed)
    M0 = m0_from_tp(TP_JD, P_DAYS)
    B = orbit_basis(d, P_DAYS, E, M0)
    qs = []
    for _ in range(n):
        inc = math.acos(rng.uniform(-0.99, 0.99))
        O = rng.uniform(0, TAU)
        signal = thiele(a1 / math.sin(inc), inc, math.radians(OMEGA_DEG), O)
        inj = dict(d, w=[w + math.fsum(b * c for b, c in zip(row, signal)) for w, row in zip(d['w'], B)])
        ti, cov, _ = ti_fit(inj, 2, True)
        qs.append(q_to_claim(ti, inverse(cov), a1, omega=OMEGA_DEG))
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
    out['calibration'] = dict(n=len(qs), q_median=round(statistics.median(qs), 2), q_max=round(max(qs), 2),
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
