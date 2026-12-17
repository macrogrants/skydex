"""Period check from epochs.csv alone. Run in this folder: uv run --with numpy --with pandas --with matplotlib python fit_cycle.py
For every survey on its own: strongest period between 72 minutes and 1 day, then one sine with a common period and phase.
Times are barycentric MJD; magnitudes are relative to each band's mean."""
import sys, numpy as np, pandas as pd
P0 = float(sys.argv[1]) if len(sys.argv) > 1 else 93.66642
E = pd.read_csv('epochs.csv'); E['dmag'] = E['dmag']; E = E[np.isfinite(E.dmag) & (E.err > 0)]; E = E[~E.band.isin([])]
def chi2(f, q, full=False):
    """weighted fit: one mean per band, one amplitude and phase for all"""
    b = q.band.to_numpy(); w = 1 / np.hypot(q.err.to_numpy(), 0.02); t = q.bmjd.to_numpy() - 57500.0
    A = np.array([(b == k) * w for k in np.unique(b)] + [np.cos(2 * np.pi * f * t) * w, np.sin(2 * np.pi * f * t) * w]).T; y = q.dmag.to_numpy() * w
    p, *_ = np.linalg.lstsq(A, y, rcond=None); c = float(np.sum((A @ p - y) ** 2))
    if not full: return c
    C = np.linalg.inv(A.T @ A); a = np.hypot(p[-2], p[-1]); return c, a, np.sqrt(max(C[-1, -1], C[-2, -2])), (np.arctan2(p[-1], p[-2]) / 2 / np.pi) % 1
def scan(F, q):
    """chi2 of the same fit for many frequencies at once"""
    b = q.band.to_numpy(); w = 1 / np.hypot(q.err.to_numpy(), 0.02); t = q.bmjd.to_numpy() - 57500.0; y = q.dmag.to_numpy() * w
    Q, _ = np.linalg.qr(np.array([(b == k) * w for k in np.unique(b)]).T); r = y - Q @ (Q.T @ y); out = []
    for f in np.array_split(F, len(F) // 2000 + 1):
        a = 2 * np.pi * np.outer(f, t); C = np.cos(a) * w; S = np.sin(a) * w; C -= (C @ Q) @ Q.T; S -= (S @ Q) @ Q.T
        cc, ss, cs, yc, ys = (C * C).sum(1), (S * S).sum(1), (C * S).sum(1), C @ r, S @ r
        out.append(r @ r - (yc ** 2 * ss - 2 * yc * ys * cs + ys ** 2 * cc) / (cc * ss - cs ** 2))
    return np.concatenate(out)
f0 = 1440 / P0; print('period tested: %.6f min' % P0)
E['set'] = E.survey.where(E.survey != 'ZTF', 'ZTF ' + E.band)
for s, q in E.groupby('set'):
    flat = chi2(1e-9, q); c, a, ea, ph = chi2(f0, q, True); span = q.bmjd.max() - q.bmjd.min()
    F = np.arange(1, 20, 0.2 / span); R = scan(F, q); k = R.argmin()
    rng = np.random.default_rng(1); r = scan(rng.uniform(1, 20, 3000), q)
    near = np.linspace(f0 - 1.5 / span, f0 + 1.5 / span, 601); fb = near[np.argmin(scan(near, q))]
    print('%-11s %4d points  chi2 flat %.0f, with the cycle %.0f | half-range %.3f +- %.3f mag | faintest at phase %.3f | best nearby period %.4f min | strongest of all %.4f min | random periods as good: %d of 3000' % (s, len(q), flat, c, a, ea, ph, 1440 / fb, 1440 / F[k], int((r <= c).sum())))
