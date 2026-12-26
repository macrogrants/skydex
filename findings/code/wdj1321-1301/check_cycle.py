"""Light cycle and emission of WDJ1321-1301.

  python check_cycle.py            size and time of the light cycle in each survey, period error, emission against the cycle (seconds)
  python check_cycle.py search     full search, 0.1 to 720 cycles a day, Gaia alone and Gaia + ZTF, with 100 shuffled light curves (some ten minutes)
  python check_cycle.py search 50  the same up to 50 cycles a day (under a minute)"""
import sys, numpy as np, pandas as pd
D = pd.read_csv('epochs.csv'); T0 = 59000.; P = 149.601; rng = np.random.default_rng(1); BANDS = ('Gaia G', 'ZTF g', 'ZTF r')
def band(b): q = D[D.band == b]; t, y, e = q.bmjd.to_numpy() - T0, q.dmag.to_numpy(), q.err.to_numpy(); w = 1/(e**2 + .01**2); w /= w.sum(); return t, y - (w*y).sum(), w
L = {b: band(b) for b in BANDS}

def gain(f, bands, Y=None):
    """twice the gain in log-likelihood of one wave with a common size and phase over a constant, at the frequencies f; Y may hold many (shuffled) light curves per band"""
    Z = [0]*5; n = 0
    for b in bands:
        t, y, w = L[b]; y = y[:, None] if Y is None else Y[b]; y = y - w@y; v = w@y**2; p = (2*np.pi*((f[:, None]*t[None]) % 1)).astype('f4'); c = np.cos(p); s = np.sin(p); w4 = w.astype('f4')
        C = c@w4; S = s@w4; CC = (c*c)@w4 - C*C; SS = 1 - (c*c)@w4 - S*S; CS = (c*s)@w4 - C*S; wy = (w[:, None]*y).astype('f4'); a = c@wy; h = s@wy; k = (len(t)/v).astype('f4'); n += len(t)
        Z = [Z[0] + k*CC[:, None], Z[1] + k*SS[:, None], Z[2] + k*CS[:, None], Z[3] + k*a, Z[4] + k*h]
    return -n*np.log(1 - np.clip((Z[1]*Z[3]**2 + Z[0]*Z[4]**2 - 2*Z[2]*Z[3]*Z[4])/np.maximum(Z[0]*Z[1] - Z[2]**2, 1e-6)/n, 0, .999))

print('Light cycle at %.3f min; phase 0 is BMJD %.0f' % (P, T0))
for b in BANDS:
    t, y, w = L[b]; q = 2*np.pi*1440/P*t; X = np.column_stack([np.ones(len(t)), np.cos(q), np.sin(q)]); C = np.linalg.inv((X*w[:, None]).T@X); c = C@(X.T@(w*y)); s2 = (w*(y - X@c)**2).sum()/(1 - 3/len(t)); A = np.hypot(c[1], c[2]); eA = np.sqrt(C[1, 1]*s2/len(t))
    print('  %-6s %3d points  half-amplitude %.4f +- %.4f mag, faintest at phase %.2f +- %.2f' % (b, len(t), A, eA, np.arctan2(c[2], c[1])/2/np.pi % 1, eA/A/2/np.pi))
f = 1440/P + np.linspace(-3e-4, 3e-4, 1201); g = gain(f, BANDS)[:, 0]; j = g.argmax(); k = f[g > g[j] - 1]; print('  best period %.5f +- %.5f min (one wave, all three), gain %.1f' % (1440/f[j], 1440/f[j]**2*np.ptp(k)/2, g[j]))
for b in (('Gaia G',), ('ZTF g', 'ZTF r')): print('  gain at this period in', ' + '.join(b), 'alone: %.1f' % gain(np.array([f[j]]), b)[0, 0])

# --- strength of the emission in every single exposure, against the light cycle
E = pd.read_csv('exposures.csv'); wl = np.array([float(c) for c in E.columns[4:]]); F = E[E.what == 'flux'].iloc[:, 4:].to_numpy(float); S = E[E.what == 'err'].iloc[:, 4:].to_numpy(float); I = E[E.what == 'flux'][['telescope', 'bmjd_mid', 'exptime_s']].reset_index(drop=True)
WIN = ((4500, 4590), (4630, 4670), (4828, 4875), (6240, 6400), (6945, 6995), (7065, 7125), (7285, 7365))    # the clearest peaks; free of strong air bands
IV = np.where(np.isfinite(F) & np.isfinite(S), 1/np.maximum(np.nan_to_num(S, nan=1), .004)**2, 0); F = np.nan_to_num(F); st = np.zeros(len(F)); es = st.copy()
for tel in ('SDSS', 'VLT'):
    u = np.where(I.telescope == tel)[0]; v = IV[u].sum(0); m = (F[u]*IV[u]).sum(0)/np.maximum(v, 1e-9); num = np.zeros(len(u)); den = num.copy()
    for lo, hi in WIN:
        k = (wl > lo-60) & (wl < hi+60) & (v > 0); x = (wl[k] - (lo+hi)/2)/100; inn = (wl[k] > lo) & (wl[k] < hi); other = np.zeros(k.sum(), bool)
        for a, b in WIN: other |= (wl[k] > a-6) & (wl[k] < b+6)
        c = np.polyfit(x[~other], m[k][~other], 1); T = np.where(inn, m[k]/np.polyval(c, x) - 1, 0)          # mean shape of the peak
        for i, z in enumerate(u):
            W = IV[z][k]*(inn | ~other); X = np.column_stack([T*np.polyval(c, x), np.ones(len(x)), x]); M = np.linalg.inv((X*W[:, None]).T@X); a = M@(X.T@(W*F[z][k])); num[i] += a[0]/M[0, 0]; den[i] += 1/M[0, 0]
    st[u] = num/den; es[u] = den**-.5; st[u] /= np.average(st[u], weights=1/es[u]**2)
ph = (I.bmjd_mid.to_numpy() - T0)*1440/P; c = [0, 0]
for b in BANDS: t, y, w = L[b]; k = len(t)/(w@y**2); q = 2*np.pi*1440/P*t; c[0] += k*(w*y)@np.cos(q); c[1] += k*(w*y)@np.sin(q)
p0 = np.arctan2(c[1], c[0])/2/np.pi % 1; print('\nEmission: %d SDSS and %d VLT exposures; light faintest at phase %.2f (all three light curves)' % ((I.telescope == 'SDSS').sum(), (I.telescope == 'VLT').sum(), p0))
def fit(y, e, x): X = np.column_stack([np.ones(len(y)), x]); C = np.linalg.inv((X/e[:, None]).T@(X/e[:, None])); a = C@((X/e[:, None]).T@(y/e)); r = (y - X@a)/e; s = max(1, np.sqrt((r**2).sum()/(len(y) - 2))); return a[1], C[1, 1]**.5*s
for lab, u in (('SDSS', I.telescope == 'SDSS'), ('VLT', I.telescope == 'VLT'), ('both', I.telescope != '')):
    u = np.where(u)[0]; x = np.cos(2*np.pi*(ph[u] - p0)); a, s = fit(st[u], es[u], x); n = 8000 if len(u) > 6 else 720
    from itertools import permutations
    R = [fit(st[q], es[q], x)[0] for q in ([u[list(z)] for z in permutations(range(6))] if len(u) == 6 else [rng.permutation(u) for _ in range(4000)])]
    print('  %-4s stronger at light minimum by %+.0f +- %.0f %% of the mean; shuffled exposures as good: %d of %d' % (lab, 100*a, 100*s, (np.array(R) >= a - 1e-12).sum(), len(R)))
for lab in ('SDSS', 'VLT'):                                    # the same with the phase left free
    u = (I.telescope == lab).to_numpy(); y, e, q = st[u], es[u], 2*np.pi*(ph[u] % 1); X = np.column_stack([np.ones(len(y)), np.cos(q), np.sin(q)]); M = np.linalg.inv((X/e[:, None]).T@(X/e[:, None])); a = M@(X.T@(y/e**2)); M = M*max(1, (((y - X@a)/e)**2).sum()/(len(y) - 3)); A = np.hypot(a[1], a[2]); g = np.array([-a[2], a[1]])/A**2/2/np.pi
    print('  %-4s phase left free: strongest at phase %.2f +- %.2f, %+.0f +- %.0f %% of the fitted mean' % (lab, np.arctan2(a[2], a[1])/2/np.pi % 1, np.sqrt(g@M[1:, 1:]@g), 100*A/a[0], 100*np.sqrt(a[1:]@M[1:, 1:]@a[1:])/A/a[0]))
def summed(tel, win, side):
    """the same with the light in the windows simply added up, above a straight line through the parts beside each window; in per cent of the fitted mean"""
    u = np.where(I.telescope == tel)[0]; ok = (IV[u] > 0).all(0); y = np.zeros(len(u)); v = y.copy(); other = np.zeros(len(wl), bool)
    for a, b in win: other |= (wl > a-6) & (wl < b+6)
    for lo, hi in win:
        inn = ok & (wl > lo) & (wl < hi); by = ok & ~other & (wl > lo-side) & (wl < hi+side); X = np.column_stack([np.ones(len(wl)), (wl - (lo+hi)/2)/100])
        for i, z in enumerate(u):
            W = IV[z][by]; M = np.linalg.inv((X[by]*W[:, None]).T@X[by]); c = X@(M@(X[by].T@(W*F[z][by]))); q = X[inn].sum(0); y[i] += 6*(F[z][inn]/c[inn] - 1).sum(); v[i] += 36*((1/IV[z][inn]/c[inn]**2).sum() + q@M@q)
    e = v**.5; r = []
    for free in (False, True):
        q = 2*np.pi*(ph[u] - p0); X = np.column_stack([np.ones(len(u)), np.cos(q)] + ([np.sin(q)] if free else [])); M = np.linalg.inv((X/e[:, None]).T@(X/e[:, None])); a = M@(X.T@(y/e**2)); M = M*max(1, (((y - X@a)/e)**2).sum()/(len(u) - X.shape[1])); r += [(np.arctan2(a[2], a[1])/2/np.pi + p0) % 1] if free else [100*a[1]/a[0], 100*M[1, 1]**.5/a[0]]
    return r
for tel in ('SDSS', 'VLT'):
    R = np.array([summed(tel, [(lo - d + m, hi + d + m) for lo, hi in WIN], side) for side in (60, 90) for d, m in ((0, 0), (6, 0), (-6, 0), (0, 6), (0, -6))])
    print('  %-4s light in the lines added up: %+.0f +- %.0f %% at light minimum, strongest at phase %.2f; with ten choices of windows %+.0f to %+.0f %%, phase %.2f to %.2f' % (tel, *R[0], R[:, 0].min(), R[:, 0].max(), R[:, 2].min(), R[:, 2].max()))
u = I.telescope.to_numpy() == 'VLT'; print('  VLT exposures: phase', (ph[u] % 1).round(2), 'strength', st[u].round(2), '+-', es[u].round(2))

if 'search' in sys.argv:
    NS = 100; top_f = float(sys.argv[-1]) if sys.argv[-1] != 'search' else 720.
    for bands in (('Gaia G',), BANDS):
        span = max(np.ptp(L[b][0]) for b in bands); df = 1/span/4; Y = {b: np.column_stack([L[b][1]] + [rng.permutation(L[b][1]) for _ in range(NS)]) for b in bands}; mx = np.zeros(NS+1); top = []
        for a in range(0, int((top_f - .1)/df), 8000):
            f = .1 + (a + np.arange(8000))*df; g = gain(f, bands, Y); mx = np.maximum(mx, g.max(0)); j = g[:, 0].argmax(); top.append((g[j, 0], 1440/f[j]))
        top.sort(reverse=True); print('\nSearch', ' + '.join(bands), '0.1 to %g cycles a day: best' % top_f, ', '.join('%.4f min (gain %.1f)' % (p, g) for g, p in top[:4]), '\n  best of %d shuffled light curves: median %.1f, highest %.1f; as good: %d' % (NS, np.median(mx[1:]), mx[1:].max(), (mx[1:] >= mx[0]).sum()), flush=True)
