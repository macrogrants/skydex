"""Rebuilds the numbers of the entry from exposures.csv. Run in this folder: uv run --with numpy,scipy python measure.py
Wavelengths, and the names of all lines, are vacuum values; the table is Sun-centred. SDSS multiplies every exposure by a smooth curve, so brightness between exposures means nothing;
the strength of a line relative to the light around it (equivalent width) is safe, and only that is compared."""
import json, numpy as np
from scipy.ndimage import median_filter, gaussian_filter1d
from scipy.optimize import least_squares, minimize
C = 299792.458
HE = {'He I 3890': 3889.75, 'He I 4027': 4027.33, 'He I 4473': 4472.73, 'He I 5877': 5877.25, 'He I 6680': 6680.0, 'He I 7067': 7067.14}       # vacuum
STAR = {'Ca K': (3934.77, 5), 'G band': (4305., 8), 'Mg b': (5177., 12), 'Fe 5271': (5271., 5), 'Ca II 8544': (8544.44, 4), 'Ca II 8664': (8664.52, 4)}   # absorption lines of the bright star: centre, sigma (A)
VHE, SHE, VSTAR = 135., 190., 30.                             # km/s: common shift and sigma of the helium lines, shift of the bright star's lines
SODIUM = (5886.5, 5904.)                                      # the bright star's sodium lines, beside helium 5877: left out everywhere
STRONG = ('He I 4473', 'He I 5877', 'He I 6680', 'He I 7067')
KNOWN = {'GP Com': (42.4, .4, 18.2, 23.2), 'V396 Hya': (39.4, 2.5, 11.2, 16.0)}      # km/s: mean shift of the central peak of the same four lines, Kupfer et al. 2016, table 4

def load():
    T = np.genfromtxt('exposures.csv', delimiter=',', skip_header=1); w = T[:, 0]; y, e = T[:, 1::2].T, T[:, 2::2].T; ok = np.isfinite(e) & (e > 0); y, v = np.where(ok, y, 0), np.where(ok, 1/np.where(ok, e, 1)**2, 0); lev = []
    for k in range(4): good = np.flatnonzero(v[k] > 0); lev.append(gaussian_filter1d(median_filter(np.interp(np.arange(len(w)), good, y[k][good]), 201, mode='nearest'), 60))
    n, nv = y/np.array(lev), v*np.array(lev)**2; out = v.copy()                       # n: each exposure divided by its own smooth level, only to find cosmic rays
    for k in range(4):
        o = np.arange(4) != k; s = nv[o].sum(0); m = (n[o]*nv[o]).sum(0)/np.where(s > 0, s, 1); hot = (n[k] - m)/np.sqrt(1/np.where(nv[k] > 0, nv[k], 1e-9) + 1/np.where(s > 0, s, 1e-9)) > 5; hot |= np.roll(hot, 1) | np.roll(hot, -1); out[k, hot] = 0
    return w, y, out

def others(w, c):
    """pixels of the other listed lines"""
    m = (w > SODIUM[0]) & (w < SODIUM[1])
    for a, s in STAR.values(): m |= (np.abs(w - a*(1 + VSTAR/C)) < 3*s) & (abs(a - c) > 1)
    for a in HE.values(): m |= (np.abs(w - a*(1 + VHE/C)) < a*600/C) & (abs(a - c) > 1)
    return m

def strength(w, y, v, c, mu, sg, half=80):
    """equivalent width (A, emission positive), flux and errors of a Gaussian of fixed place and width on a parabola"""
    q = (np.abs(w - c) < half) & (v > 0) & ~others(w, c); x = (w[q] - c)/half; g = np.exp(-.5*((w[q] - mu)/sg)**2); A = np.stack([np.ones_like(x), x, x*x, g], 1)*np.sqrt(v[q])[:, None]; cov = np.linalg.inv(A.T@A); b = cov@(A.T@(y[q]*np.sqrt(v[q]))); f = max(1, ((A@b - y[q]*np.sqrt(v[q]))**2).sum()/(q.sum() - 4)); k = sg*np.sqrt(2*np.pi); return b[3]*k/b[0], np.sqrt(cov[3, 3]*f)*k/b[0], b[3]*k, np.sqrt(cov[3, 3]*f)*k

def ratio(e):
    """strength in exposure 4 over the mean of exposures 1 to 3"""
    a, s = e[:3, 0], e[:3, 1]; W = (s**-2).sum(); m = (a/s**2).sum()/W; return e[3, 0]/m, abs(e[3, 0]/m)*np.hypot(e[3, 1]/e[3, 0], W**-.5/m)

def stack3(y, v): s = v[:3].sum(0); return (y[:3]*v[:3]).sum(0)/np.where(s > 0, s, 1), s

def velocity(w, y, v, c, half=80):
    """free centre and width"""
    q = (np.abs(w - c) < half) & (v > 0) & ~others(w, c); x = (w[q] - c)/half; s = np.sqrt(v[q]); u = (w[q]/c - 1)*C; m = np.median(y[q]); f = lambda p: (p[0]*m*np.exp(-.5*((u - p[1])/p[2])**2) + m*(p[3] + p[4]*x + p[5]*x*x) - y[q])*s; r = least_squares(f, (.2, 130, 190, 1, 0, 0), x_scale=(.1, 50, 50, 1, 1, 1)); e = np.sqrt(np.diag(np.linalg.inv(r.jac.T@r.jac))*max(1, 2*r.cost/(q.sum() - 6))); return r.x[1], e[1], abs(r.x[2]), e[2]

def shape(w, y, v):
    """Exposures 1 to 3, the four strong lines together (own place and height each, one common width): one peak against two equal peaks d km/s apart, and light in two wings where V396 Hya has its disc peaks (1118 km/s apart)."""
    m, s = stack3(y, v); D = []
    for n in STRONG: u = (w/HE[n] - 1)*C; q = (np.abs(u) < 3000) & (s > 0) & ~others(w, HE[n]); D.append((u[q], m[q], np.sqrt(s[q])))
    G = lambda u, a, b: np.exp(-.5*((u - a)/b)**2)
    def chi(p, d):
        if p[0] < 70: return 1e9                                # narrower than the spectrograph can show
        t = 0
        for (u, f, e), c in zip(D, p[1:]):
            A = np.stack([np.ones_like(u), u/3000, (u/3000)**2, G(u, c - d/2, p[0]) + G(u, c + d/2, p[0])], 1)*e[:, None]; b = np.linalg.lstsq(A, f*e, rcond=None)[0]; t += ((A@b - f*e)**2).sum() if b[3] > 0 else 1e9
        return t
    fit = lambda d: min((minimize(chi, (g, 180, 105, 130, 130), args=(d,), method='Nelder-Mead', options=dict(maxiter=4000, maxfev=4000, xatol=.5, fatol=.01)) for g in (90, 180)), key=lambda r: r.fun)
    one = fit(0); seps = np.arange(20, 420, 20); two = np.array([fit(d).fun for d in seps]); W = []
    for (u, f, e), c in zip(D, one.x[1:]):
        A = np.stack([np.ones_like(u), u/3000, (u/3000)**2, G(u, c, one.x[0])/one.x[0], (G(u, c - 559, 250) + G(u, c + 559, 250))/250], 1)*e[:, None]; cov = np.linalg.inv(A.T@A); b = cov@(A.T@(f*e)); k = max(1, ((A@b - f*e)**2).sum()/(len(u) - 5)); W.append((2*b[4]/b[3], 2*np.sqrt(cov[4, 4]*k)/b[3]))
    W = np.array(W); g = W[:, 1]**-2
    return {'one_peak_chi2': round(float(one.fun), 1), 'pixels': sum(len(x[0]) for x in D), 'one_peak_sigma_km_s': round(float(one.x[0])), 'two_peaks_best_chi2': round(float(two.min()), 1), 'two_peaks_apart_km_s_where_chi2_is_9_worse': round(float(np.interp(9, (two - one.fun)[seps >= 200], seps[seps >= 200]))), 'light_in_disc_wings_over_light_in_peak': {**{n: [round(float(a), 2), round(float(b), 2)] for n, (a, b) in zip(STRONG, W)}, 'mean': [round(float((W[:, 0]*g).sum()/g.sum()), 2), round(float(g.sum()**-.5), 2)]}}

def pattern(x, e):
    """Do the shifts differ from line to line as in the two known stars? Common shift, its error and chi-square (3 degrees of freedom) after taking out their pattern"""
    x, W = np.array(x, float), np.array(e, float)**-2; o = {}
    for n, p in {'equal shifts': (0, 0, 0, 0), **KNOWN}.items(): z = x - np.array(p); c = (z*W).sum()/W.sum(); o[n] = [round(float(c)), round(float(W.sum()**-.5)), round(float(((z - c)**2*W).sum()), 1)]
    return o

def without_bright_star(w, y, v, c, half=110, line=True):
    """Exposures 1 to 3 = smooth factor x exposure 4 + smooth light + a line at c. Exposure 4 carries the bright star's own absorption lines, so no model of that star is needed. Returns flux and error of what is left at c."""
    m, s = stack3(y, v); t = gaussian_filter1d(y[3]*(v[3] > 0), .8)/np.maximum(gaussian_filter1d((v[3] > 0)*1., .8), 1e-9); q = (np.abs(w - c) < half) & (s > 0) & (v[3] > 0)
    for a in HE.values(): q &= ~((np.abs(w - a*(1 + VHE/C)) < a*600/C) & (abs(a - c) > 1))
    x = (w[q] - c)/half; g = np.exp(-.5*((w[q]/c - 1)*C - VHE)**2/SHE**2); e = np.sqrt(1/s[q] + (.35**2)*.45/v[3][q]); A = np.stack([t[q], t[q]*x, np.ones_like(x), x, g], 1)/e[:, None]; cov = np.linalg.inv(A.T@A); b = cov@(A.T@(m[q]/e)); f = max(1, ((A@b - m[q]/e)**2).sum()/(q.sum() - 5)); k = c*SHE/C*np.sqrt(2*np.pi); return float(b[4]*k), float(np.sqrt(cov[4, 4]*f)*k)

if __name__ == '__main__':
    w, y, v = load(); N = {'strength_A_exposures_1_to_4': {}, 'exposure_4_over_exposures_1_to_3': {}}; R = {}
    for n, c in list(HE.items()) + [(n, t[0]) for n, t in STAR.items()]:
        mu, sg = (c*(1 + VHE/C), c*SHE/C) if n in HE else (c*(1 + VSTAR/C), STAR[n][1]); e = np.array([strength(w, y[k], v[k], c, mu, sg) for k in range(4)]); N['strength_A_exposures_1_to_4'][n] = [[round(float(a), 2), round(float(b), 2)] for a, b in e[:, :2]]; R[n] = ratio(e); N['exposure_4_over_exposures_1_to_3'][n] = [round(float(t), 2) for t in R[n]]
    mean = lambda K: (sum(R[k][0]/R[k][1]**2 for k in K)/sum(R[k][1]**-2 for k in K), sum(R[k][1]**-2 for k in K)**-.5)
    N['helium_blue_3890_4027_4473'] = [round(float(t), 2) for t in mean(list(HE)[:3])]; N['helium_red_5877_6680_7067'] = [round(float(t), 2) for t in mean(list(HE)[3:])]
    N['helium_other_grouping_3890_4027_4473_5877'] = [round(float(t), 2) for t in mean(list(HE)[:4])]; N['helium_other_grouping_6680_7067'] = [round(float(t), 2) for t in mean(list(HE)[4:])]
    N['bright_star_G_band_Mg_b_Fe_5271_Ca_II'] = [round(float(t), 2) for t in mean([n for n in STAR if n != 'Ca K'])]      # Ca K is not seen for sure in exposures 1 to 3, so its ratio means little
    N['delivered_light_near_5600_A_exposures_1_to_4'] = [round(float(np.median(y[k][(w > 5400) & (w < 5800) & (v[k] > 0)])), 1) for k in range(4)]
    a = v.sum(0); allm = (y*v).sum(0)/np.where(a > 0, a, 1)
    N['helium_shift_and_sigma_km_s_all_exposures'] = {n: [round(float(t)) for t in velocity(w, allm, a, c)] for n, c in list(HE.items())[2:]}
    t = N['helium_shift_and_sigma_km_s_all_exposures']; N['common_shift_error_chi2_after_known_pattern'] = pattern([t[n][0] for n in STRONG], [t[n][1] for n in STRONG]); N['line_shape_exposures_1_to_3'] = shape(w, y, v)
    N['helium_strength_A_all_exposures'] = {n: [round(float(t), 2) for t in strength(w, allm, a, c, c*(1 + VHE/C), c*SHE/C)[:2]] for n, c in HE.items()}
    N['flux_left_after_taking_out_the_bright_star'] = {n: [round(t, 1) for t in without_bright_star(w, y, v, c)] for n, c in (('H-alpha', 6564.61), ('H-beta', 4862.68), ('He II 4687', 4687.0), *list(HE.items())[2:])}
    json.dump(N, open('numbers.json', 'w'), indent=1); print(json.dumps(N, indent=1))
