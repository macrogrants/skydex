"""Second way to the main number: no line model, only sums. Light above a straight line drawn through both sides of each line, divided by that line, added up over a fixed window.
Run in this folder: uv run --with numpy python check.py"""
import numpy as np
C = 299792.458
HE = {'He I 3890': 3889.75, 'He I 4027': 4027.33, 'He I 4473': 4472.73, 'He I 5877': 5877.25, 'He I 6680': 6680.0, 'He I 7067': 7067.14}
STAR = {'G band': (4305., 18), 'Mg b': (5177., 22), 'Fe 5271': (5271., 11), 'Ca II 8544': (8544.44, 10), 'Ca II 8664': (8664.52, 10)}      # bright star: centre, half window (A)
OTHER = [(3934.8, 12), (3969.6, 12), (4341.7, 8), (4862.7, 10), (6564.6, 10)]                                                                  # more lines of the bright star, never used as background
T = np.genfromtxt('exposures.csv', delimiter=',', skip_header=1); w = T[:, 0]; F, E = T[:, 1::2].T, T[:, 2::2].T; V = np.where(np.isfinite(E), 1/np.where(np.isfinite(E), E, 1)**2, 0); F = np.nan_to_num(F); dw = np.gradient(w)

def blocked(c):
    m = (w > 5886.5) & (w < 5904)                             # sodium
    for a, s in list(STAR.values()) + OTHER: m |= (abs(w - a*(1 + 30/C)) < s) & (abs(a - c) > 1)
    for a in HE.values(): m |= (abs(w/a - 1 - 135/C)*C < 550) & (abs(a - c) > 1)
    return m

def strength(f, v, c, mid, half, gap):
    x = w - mid; g = (v > 0) & ~blocked(c); s = g & (abs(x) > gap) & (abs(x) < gap + 55); q = g & (abs(x) < half); p, cov = np.polyfit(x[s], f[s], 1, w=np.sqrt(v[s]), cov='unscaled'); r = (f[s] - np.polyval(p, x[s]))*np.sqrt(v[s]); k = max(1, r.std()); b = np.polyval(p, x[q]); full = dw[abs(x) < half].sum()/dw[q].sum()
    return ((f[q]/b - 1)*dw[q]).sum()*full, np.sqrt((dw[q]**2/v[q]/b**2).sum()*full**2 + (2*half)**2*cov[1, 1]/p[1]**2)*k

R = {}
for n, c in HE.items(): R[n] = np.array([strength(F[k], V[k], c, c*(1 + 135/C), c*430/C, c*600/C) for k in range(4)])
for n, (c, h) in STAR.items(): R[n] = np.array([strength(F[k], V[k], c, c*(1 + 30/C), h, 1.2*h) for k in range(4)])
print('strength (A, emission positive) in exposures 1 to 4')
for n, e in R.items(): print(f'{n:11s}', '  '.join(f'{a:6.2f} +- {b:4.2f}' for a, b in e))

def common(names):
    """one ratio r for all lines: exposure 4 = r times the strength in exposures 1 to 3, by least squares over a fine grid of r"""
    r = np.arange(-1, 5, .001); t = np.zeros_like(r)
    for n in names: a, s = R[n].T; W = (s[:3]**-2).sum(); m = (a[:3]/s[:3]**2).sum()/W; t += (a[3] - r*m)**2/(s[3]**2 + r**2/W)
    i = t.argmin(); ok = r[t < t[i] + 1]; return r[i], (ok[-1] - ok[0])/2

for t, k in (('helium 3890, 4027, 4473', list(HE)[:3]), ('helium 5877, 6680, 7067', list(HE)[3:]), ('all six helium lines', list(HE)), ('five lines of the bright star', list(STAR))): print(f'exposure 4 over 1 to 3, {t}: %.2f +- %.2f' % common(k))
