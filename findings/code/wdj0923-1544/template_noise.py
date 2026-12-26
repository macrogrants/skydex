"""Why our first analysis read the 2024 exposure as 0.77 (1 = 2012 average) although the lines are at full strength. It compared each exposure with the raw average spectrum of 2012 as line shape.
The noise of that spectrum sits in all four exposures of 2012 but not in the one of 2024, so only 2024 is read too low. Here: the same measure with the raw shape and with the shape smoothed by 6 angstrom
(full width at half maximum), for the real exposures and for 300 simulated exposures of true strength 1 (two Gaussians fitted to the average, no noise) with the noise of 2024. Writes template_noise.json.
usage: uv run --with numpy,scipy python template_noise.py      (a few seconds)"""
import csv, json, numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import curve_fit
S = {}
for r in csv.DictReader(open('spectra.csv')): S.setdefault((r['exposure'], r['camera']), []).append([float(r[k]) for k in ('wave', 'flux', 'ivar')])
S = {k: np.array(v).T for k, v in S.items()}; LN = dict(Ha=(6564.6, 90), Hb=(4862.7, 70), Hg=(4341.7, 55), Hd=(4102.9, 45)); EX = ['2012-1', '2012-2', '2012-3', '2012-4', '2024']; rng = np.random.default_rng(2); OUT = {}
def window(k, n): w, f, iv = S[k]; l, wd = LN[n]; s = (abs(w - l) < 3.2*wd) & (iv > 0); return w[s], f[s], iv[s], abs(w[s] - l) > 1.3*wd
def curve(w, y, iv, m): x = (w - w.mean())/np.ptp(w); return np.polyval(np.polyfit(x[m], y[m], 2, w=iv[m]**.5), x)
def shape(n, fwhm): w, f, iv, m = window(('2012-coadd', 'both'), n); q = f/curve(w, f, iv, m) - 1; return w, gaussian_filter1d(q, fwhm/2.355/np.median(np.diff(w))) if fwhm else q
def clean(n): w, q = shape(n, 0); iv = window(('2012-coadd', 'both'), n)[2]; g = lambda x, a, s, b, u: -a*np.exp(-.5*((x - LN[n][0])/s)**2) - b*np.exp(-.5*((x - LN[n][0])/u)**2); return w, g(w, *curve_fit(g, w, q, (.1, 8, .1, 35), sigma=iv**-.5, bounds=([0, 2, 0, 8], [1, 15, 1, 70]))[0])
def strength(D, T):
    a = b = 0.
    for n, (w, y, iv, m) in D.items(): k = curve(w, y, iv, m); r = y/k - 1; e = k*k*iv; q = np.interp(w, *T[n]); v = 1/(e*q*q).sum(); s = (e*q*r).sum()*v; v *= max(1, (e*(r - s*q)**2).sum()/len(w)); a += s/v; b += 1/v
    return a/b, b**-.5
data = lambda e, L: {n: window((e, 'red' if n == 'Ha' else 'blue'), n) for n in L}
for name, L in (('Halpha to Hdelta', list(LN)), ('Hbeta, Hgamma, Hdelta', ['Hb', 'Hg', 'Hd'])):
    raw, smooth = ({n: shape(n, h) for n in L} for h in (0, 6.)); D = data('2024', L); true = {n: clean(n) for n in L}; sim = []
    for _ in range(300): Q = {n: (w, curve(w, y, iv, m)*(1 + np.interp(w, *true[n])) + rng.normal(size=len(w))*iv**-.5, iv, m) for n, (w, y, iv, m) in D.items()}; sim.append([strength(Q, raw)[0], strength(Q, smooth)[0]])
    sim = np.array(sim); o = OUT[name] = {}
    for j, (k, T) in enumerate((('raw shape', raw), ('smoothed shape', smooth))):
        v = np.array([strength(data(e, L), T) for e in EX]); w = v[[0, 2, 3], 1]**-2; o[k] = dict(values=v.round(2).tolist(), second_over_others=round(float(v[1, 0]/((w*v[[0, 2, 3], 0]).sum()/w.sum())), 2), simulated_true_1=[round(float(sim[:, j].mean()), 2), round(float(sim[:, j].std()), 2)]); print(name, '|', k, '|', o[k])
json.dump(OUT, open('template_noise.json', 'w'), indent=1)
