"""The magnetic field of WDJ1321-1301 from its emission lines, in the SDSS and VLT spectra separately.

usage: python fit_field.py   (under a minute; needs hydrogen_lines.csv, spectrum_sdss.csv, spectrum_vlt.csv)

1. Search: hydrogen lines computed for every field from 5 to 150 million gauss are compared with the whole spectrum. Control: the same search in stretched and in mirrored copies of the spectrum.
2. Fit: field and spread of the field, each line with its own height, for two line shapes: symmetric lines with one common shift, and lines with a wing to the red.
3. The two lines that hardly move with field: where they start and end, against the largest wavelength they can have at any field."""
import numpy as np, pandas as pd
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares, nnls
from scipy.ndimage import gaussian_filter1d
from scipy.special import erfcx
c0 = 299792.458; H = pd.read_csv('hydrogen_lines.csv'); LAM = {}; STR = {}
for (low, q, up), g in H.groupby(['low', 'q', 'up']):
    g = g.sort_values('field_MG'); x = np.log(g.field_MG.to_numpy()); LAM[low, q, up] = CubicSpline(x, g.wave_vac.to_numpy()); STR[low, q, up] = CubicSpline(x, g.f.to_numpy())
wav = lambda k, B: LAM[k](np.log(B)); AIR = ((5570, 5590), (6860, 6935), (7585, 7720))   # sky line, oxygen bands
SP = {n: pd.read_csv(f'spectrum_{n}.csv').to_numpy() for n in ('sdss', 'vlt')}

# --- 1. search
GR = np.arange(np.log(4000.), np.log(7560.), 5e-4); WG = np.exp(GR)                       # 150 km/s steps
def flat(s, W=170.):                                          # spectrum over a smooth curve, minus 1, with errors
    w, f, e = s.T; ed = np.append(GR - 2.5e-4, GR[-1] + 2.5e-4); i = np.digitize(np.log(w), ed) - 1; k = (i >= 0) & (i < len(GR)); iv = np.bincount(i[k], 1/e[k]**2, len(GR)); y = np.bincount(i[k], f[k]/e[k]**2, len(GR))/np.maximum(iv, 1e-30)
    for a, b in AIR: iv[(WG > a) & (WG < b)] = 0
    k = (iv > 0)*1.; z = np.where(iv > 0, y, 0); sg = W/WG.mean()/5e-4
    for _ in range(4): c = gaussian_filter1d(z*k, sg)/np.maximum(gaussian_filter1d(k*1., sg), 1e-6); k = ((iv > 0) & (y < 1.025*c))*1.   # peaks do not pull the curve up
    v = np.where(iv > 0, 1/(1/np.maximum(iv, 1e-30)/c**2 + .01**2), 0); return np.where(iv > 0, y/c - 1, 0), v
FB = np.exp(np.arange(np.log(5), np.log(150), .01))
def template(B):                                              # three columns: H-alpha, H-beta, higher lines; heights follow the computed strengths; field spread 2.5 %
    T = np.zeros((3, len(GR)))
    for k in LAM:
        l = float(wav(k, B)); f = float(STR[k](np.log(B))); n = 0 if k in HA else 1 if k in HB else 2
        if f <= 0 or not 3800 < l < 7900: continue
        s = np.hypot(6., .025*B*abs(float(LAM[k](np.log(B), 1)))/B); T[n] += f/s*np.exp(-.5*((WG - l)/s)**2)
    return T
at5 = {k: float(wav(k, 5.)) for k in LAM}; HA = {k for k in LAM if at5[k] > 6000}; HB = {k for k in LAM if 4650 < at5[k] <= 6000}
TT = np.array([template(B) for B in FB]); PP = {(i, j): TT[:, i]*TT[:, j] for i in range(3) for j in range(i, 3)}; SH = np.arange(-4, 5)                             # shifts of -600 to +600 km/s
def search(r, v):
    best = (-1, 0, 0)
    for s in SH:
        R, V = np.roll(r, -s), np.roll(v, -s); b = TT@(R*V); M = np.zeros((len(FB), 3, 3)); M[:] = 1e-12*np.eye(3)
        for (i, j), p in PP.items(): z = p@V; M[:, i, j] += z; M[:, j, i] = M[:, i, j]
        for sub in ((0, 1, 2), (0, 1), (0, 2), (1, 2), (0,), (1,), (2,)):                    # best non-negative mix of the three columns
            ix = np.ix_(range(len(FB)), sub, sub); a = np.linalg.solve(M[ix], b[:, sub][..., None])[..., 0]; g = np.where((a >= 0).all(1), (a*b[:, sub]).sum(1), -1); j = g.argmax()
            if g[j] > best[0]: best = (g[j], FB[j], s*150)
    return best
out = {}
for n in SP:
    r, v = flat(SP[n]); g, B, s = search(r, v); k = v > 0; tot = (r**2*v).sum(); cp = []
    for mirror in (0, 1):
        for st in np.r_[np.arange(-.15, -.0149, .003), np.arange(.015, .151, .003)]:
            i = int(round(st/5e-4)); R, V = (r[::-1], v[::-1]) if mirror else (r, v); cp.append(search(np.roll(R, i), np.roll(V, i))[0])
    out[n] = (g, B, s, cp); print('%-4s search 5-150 MG: best %.1f MG, removes %.0f of chi-square %.0f; %d stretched or mirrored copies remove at most %.0f (median %.0f)' % (n.upper(), B, g, tot, len(cp), max(cp), np.median(cp)), flush=True)

# --- 2. fit with free heights
WIN = [(6180, 6460, [('2p-1', 0, 0), ('2s0', 0, 1), ('2p0', 0, 2)]), (6938, 7560, [('2p+1', -1, 3), ('2s0', -1, 1), ('2p-1', -1, 0), ('2p0', -1, 0)]),        # H-alpha
       (4500, 4710, [('2p-1', -1, 1), ('2p0', 0, 4), ('2s0', 0, 2)]), (4800, 4900, [('2p0', -1, 1)]), (5090, 5150, [('2s0', -1, 2)])]                             # H-beta
X = np.linspace(-2.5, 2.5, 41); G = np.exp(-.5*X**2); G /= G.sum()
def shape(d, s, t):                                           # Gaussian of width s, smeared to the red by an exponential of scale t
    if t < 1e-3: return np.exp(-.5*(d/s)**2)
    z = (s/t - d/s)/np.sqrt(2); return np.where(z > -20, np.exp(-.5*(d/s)**2)*erfcx(np.maximum(z, -20)), 2*np.exp(np.minimum(.5*(s/t)**2 - d/t, 0)))
def resid(p, s):
    B, dB, s0, v = p[:4]; t = p[4] if len(p) > 4 else 0; out = []
    for lo, hi, lab in WIN:
        k = (s[:, 0] > lo) & (s[:, 0] < hi); w, f, e = s[k].T; e = np.hypot(e, .005*f); u = 2*(w - lo)/(hi - lo) - 1; m = (lo + hi)/2
        C = [(G*shape(w[:, None] - wav(l, np.maximum(B + dB*X, 5))*(1 + v*100/c0), s0*m/6500, t*100/c0*m)).sum(1) for l in lab]
        pol = [u**j for j in range(5 if hi - lo > 300 else 3)]; M = np.array(C + pol + [-q for q in pol]).T/e[:, None]; out.append(f/e - M@nnls(M, f/e)[0])
    return np.concatenate(out)
print()
for n in SP:
    for name, wing in (('symmetric, one shift', 0), ('wing to the red', 1)):
        b = None
        for B in (59.5, 61.5):
            for s0 in (2., 5.):
                q = least_squares(resid, [B, 1., s0, .5 if wing else 3.] + [2.]*wing, args=(SP[n],), bounds=([40, .02, .4, -10] + [.01]*wing, [90, 10, 20, 10] + [20]*wing), diff_step=1e-3)
                if b is None or q.cost < b.cost: b = q
        N = len(b.fun); e = np.sqrt(np.diag(np.linalg.pinv(b.jac.T@b.jac)*max(1, 2*b.cost/N))); print('%-4s %-20s field %.2f +- %.2f MG, spread %.1f MG, shift %+.0f +- %.0f km/s%s; chi-square %.0f for %d points' % (n.upper(), name, b.x[0], e[0], b.x[1], 100*b.x[3], 100*e[3], ', wing %.0f +- %.0f km/s' % (100*b.x[4], 100*e[4]) if wing else '', 2*b.cost, N), flush=True)

# --- 3. the two lines that hardly move with field (VLT)
print(); b = np.linspace(40, 90, 5000); w, f, e = SP['vlt'].T; rng = np.random.default_rng(1)
for k, lo, hi, line in ((('2s0', -1, 2), 5095, 5150, 'H-beta'), (('2s0', -1, 1), 7060, 7135, 'H-alpha')):
    m = (w > lo) & (w < hi); side = (w[m] < lo + 18) | (w[m] > hi - 18); top = wav(k, b).max(); R = []
    for _ in range(300):
        y = f[m] + (rng.normal(0, 1, m.sum())*e[m] if _ else 0); y = y/np.polyval(np.polyfit(w[m][side] - lo, y[side], 1), w[m] - lo) - 1; j = y[~side].argmax() + np.where(~side)[0][0]; h = y[j]/2
        i = j
        while y[i] > h: i -= 1
        r = j
        while y[r] > h: r += 1
        x = w[m]; R.append((x[i] + (h - y[i])/(y[i+1] - y[i])*(x[i+1] - x[i]), x[r-1] + (h - y[r-1])/(y[r] - y[r-1])*(x[r] - x[r-1]), (y*x)[~side].sum()/y[~side].sum(), y[j]))
    R = np.array(R); s = R.std(0); print('VLT  %-7s line, computed limit %.1f A (%.1f A at 55 MG, %.1f at 65): half of peak height reached at %.2f +- %.2f and %.2f +- %.2f A, mean place %.1f +- %.1f A, peak %.0f %%' % (line, top, wav(k, 55.), wav(k, 65.), R[0, 0], s[0], R[0, 1], s[1], R[0, 2], s[2], 100*R[0, 3]))
