"""Independent single-star + single-Keplerian fitter for Gaia DR4 epoch astrometry.

Data: Gaia DR4 EPOCH_ASTROMETRY, DATAMODEL_GAIA structure (CSV inside the zip that
the archive data-server returns, or the June-2026 pre-release VOTable). One row per
field-of-view transit, CCD-level arrays inside each row.

Model (along-scan abscissa w, mas, relative to the reference point ra0/dec0):
  single star: w = da* sin(th) + dd cos(th) + plx f_al + mua* t sin(th) + mud t cos(th)
  orbit adds:  (B X + G Y) sin(th) + (A X + F Y) cos(th)
  X = cos E - e,  Y = sqrt(1-e^2) sin E,  E - e sin E = 2 pi (t - T0) / P
th = scan_pos_angle, t = years from J2017.5 TCB (barycentric-corrected), f_al = parallax_factor_al.

CCD measurements flagged used_by_agis_al are averaged into one abscissa per transit
(inverse-variance weights; the scan angle and parallax factor are constant within a
transit). Each transit has variance sigma_t^2 + s^2, where s is an astrometric jitter
fitted by maximum likelihood separately for each model.
"""
import csv
import io
import sys
import zipfile

import numpy as np
from scipy.optimize import minimize, minimize_scalar

csv.field_size_limit(10**8)
NS_PER_YR = 365.25 * 86400e9
# J2017.5 TCB minus 2010-01-01T00:00:00 TCB, in Julian years.
# J2010.0 = JD 2455197.5; J2017.5 = JD 2457936.875 -> 2739.375 d (was 2738.5 before Dec 5 fix)
T_REF_YR = 2739.375 / 365.25
DAY_PER_YR = 365.25


def _arr(s):
    s = s.strip()
    if s.startswith('('):
        s = s[1:-1]
    if not s:
        return np.array([])
    return np.array([float(x) if x.strip() not in ('', 'null', 'None', 'nan') else np.nan
                     for x in s.split(',')])


def _bool_arr(s):
    s = s.strip().strip('()')
    return np.array([x.strip().lower() in ('true', '1', 't') for x in s.split(',')]) if s else np.array([], bool)


def read_rows(path, source_id):
    """Return list of per-transit dicts (raw) for source_id from a zip (CSV) or VOTable."""
    rows = []
    if path.endswith('.zip'):
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                if not name.lower().endswith('.csv'):
                    continue
                txt = z.read(name).decode('utf-8')
                for r in csv.DictReader(io.StringIO(txt)):
                    if int(r['source_id']) == int(source_id):
                        rows.append(r)
    else:
        from astropy.io.votable import parse
        t = parse(path).get_first_table().to_table()
        t = t[t['source_id'] == int(source_id)]
        for r in t:
            d = {}
            for c in t.colnames:
                v = np.ma.asarray(r[c])
                if v.dtype.kind == 'b':
                    d[c] = '(' + ','.join('true' if (x is True or x == 1) else 'false' for x in np.ma.filled(v, False).ravel()) + ')' if v.ndim else str(bool(v))
                elif v.ndim:
                    d[c] = '(' + ','.join(str(x) for x in np.ma.filled(v.astype(float), np.nan)) + ')'
                else:
                    d[c] = str(np.ma.filled(v, np.nan))
            rows.append(d)
    return rows


def transits(rows):
    """Bin used CCD observations into transits. Returns dict of numpy arrays."""
    out = {k: [] for k in ('t', 'sin', 'cos', 'pf', 'w', 'sig', 'nccd', 'scat', 'tid')}
    meta = {}
    for r in rows:
        tt = _arr(r['obs_time_tcb'])
        w = _arr(r['centroid_pos_al'])
        e = _arr(r['centroid_pos_error_al'])
        th = _arr(r['scan_pos_angle'])
        used = _bool_arr(r['used_by_agis_al'])
        bc = float(r['obs_time_bary_corr']) if r['obs_time_bary_corr'] not in ('', 'nan') else np.nan
        pf = float(r['parallax_factor_al']) if r['parallax_factor_al'] not in ('', 'nan') else np.nan
        n = min(len(tt), len(w), len(e), len(th), len(used))
        if n == 0 or not np.isfinite(bc) or not np.isfinite(pf):
            continue
        m = used[:n] & np.isfinite(w[:n]) & np.isfinite(e[:n]) & np.isfinite(tt[:n]) & (e[:n] > 0)
        if m.sum() == 0:
            continue
        wi = 1.0 / e[:n][m] ** 2
        wm = np.sum(wi * w[:n][m]) / wi.sum()
        out['t'].append((np.mean(tt[:n][m]) + bc) / NS_PER_YR - T_REF_YR)
        thr = np.deg2rad(np.mean(th[:n][m]))
        out['sin'].append(np.sin(thr))
        out['cos'].append(np.cos(thr))
        out['pf'].append(pf)
        out['w'].append(wm)
        out['sig'].append(np.sqrt(1.0 / wi.sum()))
        out['nccd'].append(int(m.sum()))
        out['scat'].append(np.std(w[:n][m]) / np.sqrt(max(m.sum() - 1, 1)) if m.sum() > 1 else np.nan)
        out['tid'].append(int(r['transit_id']))
        meta = {'ra0': float(r['ra0']), 'dec0': float(r['dec0']),
                'agis_excess_noise': float(r['agis_source_excess_noise']),
                'g_mag': float(r['g_mag']) if r.get('g_mag') not in (None, '', 'nan') else np.nan}
    d = {k: np.array(v) for k, v in out.items()}
    o = np.argsort(d['t'])
    d = {k: v[o] for k, v in d.items()}
    d['meta'] = meta
    return d


def lin_basis(d):
    s, c, t = d['sin'], d['cos'], d['t']
    return np.column_stack([s, c, d['pf'], t * s, t * c])


def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(50):
        f = E - e * np.sin(E) - M
        dE = f / (1 - e * np.cos(E))
        E -= dE
        if np.max(np.abs(dE)) < 1e-12:
            break
    return E


def orbit_basis(d, P, e, T0):
    """Columns multiplying (A, B, F, G); t in days rel. J2017.5, T0 in days rel. J2017.5."""
    tday = d['t'] * DAY_PER_YR
    M = 2 * np.pi * (tday - T0) / P
    E = kepler_E(np.mod(M, 2 * np.pi), e)
    X = np.cos(E) - e
    Y = np.sqrt(1 - e * e) * np.sin(E)
    s, c = d['sin'], d['cos']
    return np.column_stack([X * c, X * s, Y * c, Y * s])  # A, B, F, G


def wls(Mx, y, var):
    w = 1.0 / var
    Aw = Mx * np.sqrt(w)[:, None]
    yw = y * np.sqrt(w)
    p, *_ = np.linalg.lstsq(Aw, yw, rcond=None)
    r = y - Mx @ p
    return p, r, np.sum(r * r * w)


def neg2lnL(r, sig, s):
    v = sig ** 2 + s ** 2
    return np.sum(r * r / v + np.log(2 * np.pi * v))


def fit_with_jitter(Mx, y, sig, n_iter=30):
    """Alternate WLS and ML jitter. Returns params, residuals, jitter, -2lnL, chi2."""
    s = 0.0
    for _ in range(n_iter):
        p, r, _ = wls(Mx, y, sig ** 2 + s ** 2)
        res = minimize_scalar(lambda x: neg2lnL(r, sig, abs(x)), bounds=(0, max(10 * np.std(r), 1e-3)), method='bounded')
        s_new = abs(res.x)
        if abs(s_new - s) < 1e-6:
            s = s_new
            break
        s = s_new
    p, r, chi2 = wls(Mx, y, sig ** 2 + s ** 2)
    return p, r, s, neg2lnL(r, sig, s), chi2


def campbell(A, B, F, G):
    p = np.hypot(A + G, B - F)  # a0 (1 + cos i)
    q = np.hypot(A - G, B + F)  # a0 (1 - cos i)
    a0 = 0.5 * (p + q)
    cosi = (p - q) / (p + q)
    wpO = np.arctan2(B - F, A + G)
    wmO = np.arctan2(-(B + F), A - G)
    omega = 0.5 * (wpO + wmO)
    Omega = 0.5 * (wpO - wmO)
    if Omega < 0:
        Omega += np.pi
        omega += np.pi
    return a0, np.degrees(np.arccos(np.clip(cosi, -1, 1))), np.degrees(omega) % 360, np.degrees(Omega) % 180


def grid_search(d, var, Pmin=10.0, Pmax=None, ofac=10, egrid=(0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9), nT0=12):
    """Return periods, best chi2 per period, and best (e, T0) per period, at fixed variances."""
    T = (d['t'].max() - d['t'].min()) * DAY_PER_YR
    if Pmax is None:
        Pmax = 3 * T
    fmin, fmax = 1 / Pmax, 1 / Pmin
    nf = int(np.ceil((fmax - fmin) * T * ofac)) + 1
    freqs = np.linspace(fmin, fmax, nf)
    L = lin_basis(d)
    w = 1 / var
    sw = np.sqrt(w)
    Lw = L * sw[:, None]
    yw = d['w'] * sw
    # project out the linear model
    Q, _ = np.linalg.qr(Lw)
    y_perp = yw - Q @ (Q.T @ yw)
    chi2_ss = y_perp @ y_perp
    tday = d['t'] * DAY_PER_YR
    s, c = d['sin'], d['cos']
    combos = [(0.0, 0.0)] + [(e, k / nT0) for e in egrid if e > 0 for k in range(nT0)]
    eccs = np.array([x[0] for x in combos])
    phs = np.array([x[1] for x in combos])
    best = np.full(nf, np.inf)
    beste = np.zeros(nf)
    bestT = np.zeros(nf)
    for i, f in enumerate(freqs):
        P = 1 / f
        M = 2 * np.pi * (f * tday[None, :] - phs[:, None])  # (K,N)
        E = M + eccs[:, None] * np.sin(M)
        for _ in range(30):
            E = E - (E - eccs[:, None] * np.sin(E) - M) / (1 - eccs[:, None] * np.cos(E))
        X = np.cos(E) - eccs[:, None]
        Y = np.sqrt(1 - eccs[:, None] ** 2) * np.sin(E)
        cols = np.stack([X * c, X * s, Y * c, Y * s], axis=2) * sw[None, :, None]  # (K,N,4)
        cols = cols - np.einsum('nm,kmj->knj', Q, np.einsum('nm,knj->kmj', Q, cols))
        Nm = np.einsum('kni,knj->kij', cols, cols)
        b = np.einsum('kni,n->ki', cols, y_perp)
        try:
            sol = np.linalg.solve(Nm + 1e-12 * np.eye(4)[None], b[..., None])[..., 0]
        except np.linalg.LinAlgError:
            continue
        chi2 = chi2_ss - np.einsum('ki,ki->k', b, sol)
        k = np.argmin(chi2)
        best[i] = chi2[k]
        beste[i] = eccs[k]
        bestT[i] = phs[k] * P  # T0 in days rel. J2017.5 (mod P)
    return 1 / freqs, best, beste, bestT, chi2_ss


def find_peaks(P, chi2, chi2_ss, T, n=3):
    """Top-n distinct local minima of chi2 vs frequency, separated by > 1/T in frequency."""
    f = 1 / P
    idx = [i for i in range(1, len(chi2) - 1) if chi2[i] <= chi2[i - 1] and chi2[i] <= chi2[i + 1]]
    idx = sorted(idx, key=lambda i: chi2[i])
    picked = []
    for i in idx:
        if all(abs(f[i] - f[j]) > 1.0 / T for j in picked):
            picked.append(i)
        if len(picked) >= n:
            break
    return [(P[i], chi2_ss - chi2[i]) for i in picked], picked


def alias_flags(P):
    flags = []
    if abs(P - 62.97) / 62.97 < 0.05:
        flags.append('~62.97d scan')
    for k in range(1, 9):
        h = 365.25 / k
        if abs(P - h) / h < 0.03:
            flags.append(f'~365.25/{k}')
    return ';'.join(flags)


def refine(d, P0, e0, T00, s, Pbounds=None):
    """Nelder-Mead over (lnP, e, T0) with linear parameters profiled; fixed jitter s."""
    L = lin_basis(d)
    var = d['sig'] ** 2 + s ** 2

    def obj(x):
        P = np.exp(x[0])
        e = x[1]
        if not (0 <= e < 0.97) or (Pbounds and not (Pbounds[0] <= P <= Pbounds[1])):
            return 1e30
        Mx = np.column_stack([L, orbit_basis(d, P, e, x[2])])
        return wls(Mx, d['w'], var)[2]

    best = None
    for e_start in sorted({e0, min(max(e0, 0.05), 0.9), 0.3, 0.6}):
        x0 = np.array([np.log(P0), e_start, T00])
        r = minimize(obj, x0, method='Nelder-Mead',
                     options={'xatol': 1e-7, 'fatol': 1e-6, 'maxiter': 4000, 'initial_simplex': [
                         x0, x0 + [0.01, 0, 0], x0 + [0, 0.1, 0], x0 + [0, 0, 0.2 * P0]]})
        if best is None or r.fun < best.fun:
            best = r
    return np.exp(best.x[0]), best.x[1], best.x[2] % np.exp(best.x[0]), best.fun


def full_orbit_fit(d, P, e, T0):
    L = lin_basis(d)
    Mx = np.column_stack([L, orbit_basis(d, P, e, T0)])
    p, r, s, m2l, chi2 = fit_with_jitter(Mx, d['w'], d['sig'])
    return p, r, s, m2l, chi2


def fit_source(d, Pmin=10.0, ofac=10, n_iter_jit=2, verbose=True):
    N = len(d['t'])
    T = (d['t'].max() - d['t'].min()) * DAY_PER_YR
    L = lin_basis(d)
    p_ss, r_ss, s_ss, m2l_ss, chi2_ss = fit_with_jitter(L, d['w'], d['sig'])
    # orbit search: start with jitter 0 floor of 0.02 mas, then iterate with the orbit-model ML jitter
    s = 0.02
    for it in range(n_iter_jit):
        var = d['sig'] ** 2 + s ** 2
        Ps, c2, be, bT, c2ss = grid_search(d, var, Pmin=Pmin, ofac=ofac)
        peaks, pidx = find_peaks(Ps, c2, c2ss, T, n=3)
        cands = []
        for (Pp, _), i in zip(peaks, pidx):
            P1, e1, T1, _ = refine(d, Pp, be[i], bT[i], s, Pbounds=(Pp * 0.8, Pp * 1.25))
            pp, rr, ss, m2l, ch = full_orbit_fit(d, P1, e1, T1)
            cands.append((m2l, P1, e1, T1, pp, ss, ch))
        cands.sort(key=lambda x: x[0])
        s = max(cands[0][5], 1e-3)
    m2l, P, e, T0, pp, sj, ch = cands[0]
    # final refine with final jitter and re-fit jitter
    P, e, T0, _ = refine(d, P, e, T0, sj)
    pp, rr, sj, m2l, ch = full_orbit_fit(d, P, e, T0)
    A, B, F, G = pp[5:9]
    a0, inc, om, Om = campbell(A, B, F, G)
    k_ss, k_orb = 6, 13
    bic_ss = m2l_ss + k_ss * np.log(N)
    bic_orb = m2l + k_orb * np.log(N)
    # second-best peak penalty (alias ambiguity), from the final-jitter periodogram
    alt = [c for c in cands[1:] if abs(c[1] / P - 1) > 0.05]
    dlnl_alt = (alt[0][0] - cands[0][0]) if alt else np.nan
    alt_desc = ''
    if alt:
        aa0, ainc, _, _ = campbell(*alt[0][4][5:9])
        alt_desc = f"P={alt[0][1]:.2f} e={alt[0][2]:.3f} a0={aa0:.3f} i={ainc:.1f} d(-2lnL)={dlnl_alt:.1f}"
    res = dict(N_transits=N, N_ccd=int(d['nccd'].sum()), baseline_d=T,
               plx_ss=p_ss[2], pmra_ss=p_ss[3], pmdec_ss=p_ss[4], jitter_ss=s_ss,
               chi2r_ss=chi2_ss / (N - 5),
               P=P, e=e, T0_rel_J2017p5=T0, A=A, B=B, F=F, G=G, a0=a0, inc=inc, omega=om, Omega=Om,
               plx_orb=pp[2], pmra_orb=pp[3], pmdec_orb=pp[4], jitter_orb=sj,
               dBIC=bic_ss - bic_orb, d2lnL=m2l_ss - m2l,
               peaks=peaks, peak_flags=[alias_flags(x[0]) for x in peaks],
               alt_peak_d2lnL=dlnl_alt, alt_solution=alt_desc, periodogram=(Ps, c2ss - c2))
    if verbose:
        print(f"N={N} T={T:.0f}d  ss: plx={p_ss[2]:.3f} jit={s_ss:.3f} chi2r={chi2_ss/(N-5):.2f}")
        print(f"orbit: P={P:.2f} e={e:.3f} a0={a0:.3f} i={inc:.1f} plx={pp[2]:.3f} jit={sj:.3f} dBIC={res['dBIC']:.1f}")
        print('alt:', alt_desc)
        print('peaks:', [(round(x[0], 2), round(x[1], 1)) for x in peaks], res['peak_flags'])
    return res


def bootstrap(d, best, nboot=200, seed=1, Pmin=10.0, ofac=5):
    """Resample transits with replacement; full coarse period search + refinement each time."""
    rng = np.random.default_rng(seed)
    N = len(d['t'])
    T = (d['t'].max() - d['t'].min()) * DAY_PER_YR
    s = best['jitter_orb']
    out = []
    for b in range(nboot):
        ii = np.sort(rng.integers(0, N, N))
        db = {k: v[ii] for k, v in d.items() if k != 'meta'}
        var = db['sig'] ** 2 + s ** 2
        Ps, c2, be, bT, c2ss = grid_search(db, var, Pmin=Pmin, ofac=ofac, egrid=(0.0, 0.3, 0.6, 0.85), nT0=8)
        peaks, pidx = find_peaks(Ps, c2, c2ss, T, n=2)
        cand = []
        for (Pp, _), i in zip(peaks, pidx):
            hi = 3.0 if Pp > T / 2 else 1.25
            P1, e1, T1, f = refine(db, Pp, be[i], bT[i], s, Pbounds=(Pp * 0.8, Pp * hi))
            cand.append((f, P1, e1, T1))
        # also start from the full-data solution (catches long periods the coarse grid under-resolves)
        P1, e1, T1, f = refine(db, best['P'], best['e'], best['T0_rel_J2017p5'], s, Pbounds=(Pmin, 3 * T))
        cand.append((f, P1, e1, T1))
        f, P1, e1, T1 = min(cand)
        Mx = np.column_stack([lin_basis(db), orbit_basis(db, P1, e1, T1)])
        p, r, _ = wls(Mx, db['w'], var)
        a0, inc, _, _ = campbell(*p[5:9])
        out.append((P1, a0, e1, inc, p[2]))
    return np.array(out)


if __name__ == '__main__':
    path, sid = sys.argv[1], int(sys.argv[2])
    d = transits(read_rows(path, sid))
    fit_source(d)
