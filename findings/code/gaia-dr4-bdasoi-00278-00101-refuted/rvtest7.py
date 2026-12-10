"""Run 7: test a Gaia DR4 Gaia-BDASOI orbit against HARPS RVs by the pre-registered rule.

Usage: python3 rvtest7.py <rv.csv> <name> <P> <sigP> <e> <Klo2p5> <Khi97p5> <Klo0p15>

Model: nightly-binned RVs, separate offsets before/after the 2015 fibre upgrade, one
Keplerian at fixed P and e with K, omega, T0 free (linear in K cos w, K sin w for a fixed
T0 grid). Jitter is set so that the tested model has reduced chi2 = 1.
"""
import sys, json, math, os
import numpy as np

UPGRADE = float(os.environ.get('UPGRADE', '2457174.5'))
RVCOL = os.environ.get('RVCOL', 'DRVmlcnzp')


def load(path):
    import csv
    t, v, s = [], [], []
    for r in csv.DictReader(open(path)):
        try:
            b, rv, e = float(r['BJD']), float(r[RVCOL]), float(r['e_' + RVCOL])
        except (ValueError, KeyError):
            continue
        if b < 2400000:
            b += 2400000
        if np.isfinite(rv) and np.isfinite(e) and e > 0:
            t.append(b); v.append(rv); s.append(e)
    t, v, s = map(np.array, (t, v, s))
    night = np.floor(t - 0.5).astype(int)
    T, V, S = [], [], []
    for n in np.unique(night):
        m = night == n; w = 1 / s[m] ** 2
        T.append(np.sum(t[m] * w) / w.sum()); V.append(np.sum(v[m] * w) / w.sum()); S.append(1 / math.sqrt(w.sum()))
    return np.array(T), np.array(V), np.array(S), len(t)


def nu_of(t, P, e, tp):
    M = 2 * np.pi * (((t - tp) / P) % 1.0); E = M.copy()
    for _ in range(80):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def offsets(t):
    cols = [(t < UPGRADE).astype(float), (t >= UPGRADE).astype(float)]
    return [c for c in cols if c.sum() > 0]


def wls(X, y, s, jit):
    w = 1 / (s ** 2 + jit ** 2)
    A = X * np.sqrt(w)[:, None]; b = y * np.sqrt(w)
    beta, *_ = np.linalg.lstsq(A, b, rcond=None)
    r = y - X @ beta
    return beta, np.sum(r ** 2 * w), np.linalg.pinv(A.T @ A)


def jitter_for(X, y, s):
    n, k = X.shape
    if n <= k:
        return 0.0
    if wls(X, y, s, 0.0)[1] / (n - k) <= 1:
        return 0.0
    lo, hi = 0.0, 1e5
    for _ in range(70):
        mid = (lo + hi) / 2
        if wls(X, y, s, mid)[1] / (n - k) > 1: lo = mid
        else: hi = mid
    return hi


def kep_X(t, P, e, tp):
    nu = nu_of(t, P, e, tp)
    off = offsets(t)
    return np.column_stack(off + [np.cos(nu) + e, -np.sin(nu)]), len(off)


def _chi2_tps(t, y, s, P, e, jit, tps):
    """Vectorised: chi2 for each T0 in tps (offsets + K cos w + K sin w, weighted least squares)."""
    M = 2 * np.pi * (((t[None, :] - tps[:, None]) / P) % 1.0); E = M.copy()
    for _ in range(80):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    off = offsets(t)
    X = np.concatenate([np.broadcast_to(np.column_stack(off)[None], (len(tps), len(t), len(off))),
                        (np.cos(nu) + e)[..., None], (-np.sin(nu))[..., None]], axis=2)
    sw = np.sqrt(1 / (s ** 2 + jit ** 2))
    A = X * sw[None, :, None]; b = y * sw
    ATA = np.einsum('tnk,tnj->tkj', A, A) + 1e-12 * np.eye(X.shape[2])[None]
    ATb = np.einsum('tnk,n->tk', A, b)
    beta = np.linalg.solve(ATA, ATb[..., None])[..., 0]
    r = b[None, :] - np.einsum('tnk,tk->tn', A, beta)
    return np.sum(r ** 2, axis=1)


def best_tp(t, y, s, P, e, jit, ntp, levels=3):
    """Coarse T0 grid, then three rounds of zooming in around the best point."""
    tps = t[0] + P * np.arange(ntp) / ntp
    c = _chi2_tps(t, y, s, P, e, jit, tps); i = int(np.argmin(c))
    best = (float(c[i]), float(tps[i])); step = P / ntp
    for _ in range(levels):
        fine = best[1] + np.linspace(-step, step, 25)
        cf = _chi2_tps(t, y, s, P, e, jit, fine); j = int(np.argmin(cf))
        if cf[j] <= best[0]:
            best = (float(cf[j]), float(fine[j]))
        step = step / 12
    return best


def fit_model(t, y, s, P, e, jit_guess, ntp=120):
    """Best T0 at a trial jitter, then jitter for that model (reduced chi2 = 1), then K and sigma_K."""
    _, tp = best_tp(t, y, s, P, e, jit_guess, ntp)
    X, k0 = kep_X(t, P, e, tp)
    jit = jitter_for(X, y, s)
    _, tp = best_tp(t, y, s, P, e, jit, ntp)
    X, k0 = kep_X(t, P, e, tp)
    beta, chi2, cov = wls(X, y, s, jit)
    kc, ks = beta[k0], beta[k0 + 1]
    K = math.hypot(kc, ks)
    g = np.array([kc / K, ks / K]) if K > 0 else np.array([1.0, 0.0])
    sk = math.sqrt(max(0.0, g @ cov[k0:k0 + 2, k0:k0 + 2] @ g))
    return dict(K=K, sigK=sk, jit=jit, chi2=chi2, tp=tp)


def main():
    path, name = sys.argv[1], sys.argv[2]
    P, sP, e, Klo, Khi, Kb = map(float, sys.argv[3:9])
    t, y, s, nraw = load(path)
    tol = max(3 * sP, 0.01 * P)
    out = dict(name=name, rv_column=RVCOL, n_raw=nraw, n_nights=len(t),
               span_d=round(float(t.max() - t.min()), 1), n_post_upgrade=int((t >= UPGRADE).sum()),
               gaia=dict(P=P, sigP=sP, tol=tol, e=e, K95=[Klo, Khi], K_bound_99p85=Kb))
    X0 = np.column_stack(offsets(t)); jit0 = jitter_for(X0, y, s)
    beta0, chi0, _ = wls(X0, y, s, jit0)
    out['offsets_only'] = dict(jitter=round(jit0, 2), rms=round(float(np.std(y - X0 @ beta0)), 2))
    if len(t) < 5:
        out['verdict'] = 'inconclusive (fewer than 5 nights)'
        print(json.dumps(out, indent=1)); return
    g = fit_model(t, y, s, P, e, jit0)
    out['fit_at_gaia'] = dict(K=round(g['K'], 2), sigK=round(g['sigK'], 2), snr=round(g['K'] / g['sigK'], 2) if g['sigK'] else None, jitter=round(g['jit'], 2))
    # period scan at Gaia e with the jitter of the Gaia-P model held fixed (common chi2 scale)
    span = t.max() - t.min()
    fmin, fmax = 1 / (2 * P), 2 / P
    nf = int(min(40000, max(400, (fmax - fmin) * span * 10)))
    freqs = np.linspace(fmin, fmax, nf)
    fine = 1 / np.linspace(P - tol, P + tol, 201)
    grid = np.unique(np.concatenate([freqs, fine]))
    chis = np.array([best_tp(t, y, s, 1 / f, e, g['jit'], 24)[0] for f in grid])
    i = int(np.argmin(chis)); Pbest = 1 / grid[i]
    out['period_scan'] = dict(n_periods=len(grid), best_P=round(Pbest, 4), best_chi2=round(float(chis[i]), 2),
                              chi2_at_gaia=round(float(g['chi2']), 2), chi2_offsets_only=round(float(wls(X0, y, s, g['jit'])[1]), 2),
                              within_tol=bool(abs(Pbest - P) <= tol))
    # refutation scan
    worst = None
    for Pi in np.linspace(P - tol, P + tol, 41):
        for ei in (e, 0.0):
            m = fit_model(t, y, s, Pi, ei, g['jit'], ntp=60)
            val = m['K'] + 3 * m['sigK']
            if worst is None or val > worst[0]:
                worst = (val, Pi, ei, m['K'], m['sigK'])
    out['refute_scan'] = dict(max_K_plus_3sig=round(worst[0], 2), at_P=round(worst[1], 4), at_e=worst[2], K=round(worst[3], 2), sigK=round(worst[4], 2))
    supported = g['sigK'] > 0 and g['K'] >= 5 * g['sigK'] and g['K'] >= Klo and abs(Pbest - P) <= tol
    refuted = worst[0] < Kb
    out['verdict'] = 'supported' if supported else ('refuted' if refuted else 'inconclusive')
    if supported and g['K'] > Khi:
        out['note'] = 'K above the 97.5% dark bound: points to a luminous companion'
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
