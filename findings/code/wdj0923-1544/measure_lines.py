"""Strength of the hydrogen lines of WDJ0923+1544 in every single exposure (spectra.csv), three ways (A, B, C), and further checks (D to H). Writes lines.json. Run fit_cycle.py first (cycle.json gives the point of the cycle of each exposure).
A: each line has its own quadratic continuum; the line shape is two Gaussians fitted to the 2012 co-add; one strength for Hbeta+Hgamma+Hdelta, one for Halpha. 1 = co-add.
B: all blue lines and ONE smooth continuum (Chebyshev, 3,850-5,300 A) together; the line shape is the average of the three strong exposures (never the one being measured). 1 = strong exposures.
C: plain equivalent width between straight lines through side windows.
D: where in the lines the change sits. E: exposures 1 and 4 of 2012, taken at nearly the same point of the cycle; are the three strong exposures equal; one wave through all four.
F: widths of helium lines. G: shift of the hydrogen lines. H: signal-to-noise.
usage: uv run --with numpy,scipy python measure_lines.py      (a few seconds)"""
import csv, json, numpy as np
from scipy.optimize import least_squares, minimize_scalar
S = {}
for r in csv.DictReader(open('spectra.csv')): S.setdefault((r['exposure'], r['camera']), []).append([float(r[k] or 'nan') for k in ('wave', 'flux', 'ivar', 'counts')])
S = {k: np.array(v).T for k, v in S.items()}; LN = dict(Ha=6564.6, Hb=4862.7, Hg=4341.7, Hd=4102.9); EX = ['2012-1', '2012-2', '2012-3', '2012-4', '2024']; OUT = {}
# --- A
H = 150.
def shape(p, x): return p[0]*np.exp(-.5*(x/p[1])**2) + p[2]*np.exp(-.5*(x/p[3])**2)
def poly(x): return np.c_[np.ones(len(x)), x/H, (x/H)**2]
def template(l0):
    w, f, iv, _ = S['2012-coadd', 'both']; x = w - l0; m = (abs(x) <= H) & (iv > 0); W = iv[m]**.5
    def res(p): A = poly(x[m])*(1 - shape(p, x[m]))[:, None]; return (f[m] - A @ np.linalg.lstsq(A*W[:, None], f[m]*W, rcond=None)[0])*W
    return min((least_squares(res, p, bounds=([0, 2, 0, 8], [1, 15, 1, 70])) for p in ([.2, 5, .1, 30], [.1, 8, .2, 50], [.3, 4, .05, 15])), key=lambda r: r.cost).x
TA = {n: template(l) for n, l in LN.items()}
def strengthA(ex, lines):
    s = 1.
    for _ in range(12):
        N = D = 0.
        for n in lines:
            w, f, iv, _c = S[ex, 'red' if n == 'Ha' else 'blue']; x = w - LN[n]; m = (abs(x) <= H) & (iv > 0); x = x[m]; W = iv[m]**.5; q = shape(TA[n], x); A0 = poly(x)*(1 - s*q)[:, None]
            c = np.linalg.lstsq(A0*W[:, None], f[m]*W, rcond=None)[0]; k = poly(x) @ c; A = np.c_[A0, -k*q]*W[:, None]; C = np.linalg.inv(A.T @ A); d = C @ (A.T @ ((f[m] - k*(1 - s*q))*W)); N += d[3]/C[3, 3]; D += 1/C[3, 3]
        s += N/D
    return s, D**-.5
# --- B
C0 = [3890.2, 3971.2, 4102.9, 4341.7, 4862.7]; HW = [18, 28, 60, 85, 110]; E = np.arange(3850, 5301, 4.); X = (E[1:] + E[:-1])/2; U = (X - X.mean())/(np.ptp(X)/2); FREE = np.all([abs(X - c) > h for c, h in zip(C0, HW)], 0)
def binned(ex): w, f, iv, _ = S[ex, 'blue']; k = np.digitize(w, E) - 1; g = (k >= 0) & (k < len(X)) & (iv > 0); b = np.bincount(k[g], iv[g], len(X)); return np.bincount(k[g], f[g]*iv[g], len(X))/np.maximum(b, 1e-12), b
Y = {e: binned(e) for e in EX}
def strengthB(ex, o):
    n = d = 0.
    for e in ('2012-1', '2012-3', '2012-4'):
        if e == ex: continue
        y, iv = Y[e]; m = FREE & (iv > 0); c = np.polyval(np.polyfit(U[m], y[m], o, w=iv[m]**.5), U); n = n + y*c*iv; d = d + iv*c*c
    T = np.convolve(n/np.maximum(d, 1e-12) - 1, [.25, .5, .25], 'same'); T[FREE] = 0; y, iv = Y[ex]; m = iv > 0; V = np.polynomial.chebyshev.chebvander(U, o); A = np.arange(-.3, 2.01, .02); L = []
    for a in A: M = V*(1 + a*T)[:, None]*iv[:, None]**.5; r = y*iv**.5; L.append(((r[m] - M[m] @ np.linalg.lstsq(M[m], r[m], rcond=None)[0])**2).sum())
    L = np.array(L); k = min(max(L.argmin(), 3), len(A) - 4); p = np.polyfit(A[k-3:k+4], L[k-3:k+4], 2); return -p[1]/2/p[0], p[0]**-.5*max(1, L.min()/(m.sum() - o - 2))**.5
# --- C
def width(ex, n, hw=60, a=80, b=120):
    w, f, iv, _ = S[ex, 'red' if n == 'Ha' else 'blue']; x = w - LN[n]; s = (iv > 0) & (abs(x) >= a) & (abs(x) <= b); c = (iv > 0) & (abs(x) <= hw); A = np.c_[np.ones(s.sum()), x[s]]; K = np.linalg.inv((A*iv[s, None]).T @ A); p = K @ (A.T @ (iv[s]*f[s])); Q = np.c_[np.ones(c.sum()), x[c]]; k = Q @ p; dl = np.gradient(w)[c]
    J = ((dl*f[c]/k**2)[:, None]*Q).sum(0); return ((1 - f[c]/k)*dl).sum(), (np.sum(dl**2/iv[c]/k**2) + J @ K @ J)**.5
def ratio(v): v = np.array(v); w = 1/v[[0, 2, 3], 1]**2; m = (w*v[[0, 2, 3], 0]).sum()/w.sum(); return v[1, 0]/m, np.hypot(v[1, 1]/m, v[1, 0]/m*w.sum()**-.5/m)
def chi(v): v = np.array(v)[:4]; w = 1/v[:, 1]**2; m = (w*v[:, 0]).sum()/w.sum(); return (w*(v[:, 0] - m)**2).sum()
def show(name, v): r = ratio(v); OUT[name] = dict(values=[[round(float(a), 3), round(float(b), 3)] for a, b in v], second_over_others=[round(float(q), 3) for q in r], chi2_constant_2012=round(float(chi(v)), 1)); print(name.ljust(26), ' '.join('%6.2f+-%.2f' % tuple(q) for q in v), '  second/others 2012 %.2f+-%.2f  chi2 (3 dof) %.1f' % (*r, chi(v)))
print(' '*26, '  '.join(e.rjust(11) for e in EX))
for n, l in (('A Hb+Hg+Hd', ['Hb', 'Hg', 'Hd']), ('A Halpha', ['Ha']), ('A Hbeta', ['Hb']), ('A Hgamma', ['Hg']), ('A Hdelta', ['Hd'])): show(n, [strengthA(e, l) for e in EX])
for o in (3, 5, 8): show(f'B blue, continuum order {o}', [strengthB(e, o) for e in EX])
for n in ('Hb', 'Hg', 'Hd', 'Ha'): show(f'C width of {n} (A)', [width(e, n) for e in EX])
w3 = [[width(e, n) for n in ('Hb', 'Hg', 'Hd')] for e in EX]; show('C widths Hb+Hg+Hd added (A)', [(sum(q[0] for q in v), np.sqrt(sum(q[1]**2 for q in v))) for v in w3])
# --- D: depth against distance from the line centre, Hbeta + Hgamma together: exposure 2 over exposures 1, 3 and 4
V0 = np.arange(-4000, 4001, 1000.); acc = {}
for tag, ex in (('others', EX[:1] + EX[2:4]), ('second', EX[1:2])):
    n = np.zeros(len(V0) - 1); d = n.copy()
    for e in ex:
        for l in ('Hb', 'Hg'): w, f, iv, _ = S[e, 'blue']; v = (w/LN[l] - 1)*299792.; a = (abs(v) > 7000) & (abs(v) < 9500) & (iv > 0); k = np.polyval(np.polyfit(v[a]/1e4, f[a], 1, w=iv[a]**.5), v/1e4); b = np.digitize(v, V0) - 1; g = (b >= 0) & (b < len(n)) & (iv > 0); n += np.bincount(b[g], ((1 - f/k)*iv*k*k)[g], len(n)); d += np.bincount(b[g], (iv*k*k)[g], len(n))
    acc[tag] = n/d, d**-.5
OUT['profile_Hb_Hg'] = [dict(km_s=int(V0[j] + 500), depth_others=round(float(acc['others'][0][j]), 3), depth_second=round(float(acc['second'][0][j]), 3), ratio=round(float(acc['second'][0][j]/acc['others'][0][j]), 2), error=round(float(acc['second'][1][j]/acc['others'][0][j]), 2)) for j in range(len(V0) - 1)]; print('D second/others by distance from the centre (km/s):', '  '.join('%d: %.2f+-%.2f' % (q['km_s'], q['ratio'], q['error']) for q in OUT['profile_Hb_Hg']))
c = {k: [float(np.nanmedian(S[e, k][3][(S[e, k][0] > lo) & (S[e, k][0] < hi)])) for e in EX[:4]] for k, lo, hi in (('blue', 4450, 4800), ('red', 6700, 7200))}; OUT['raw_counts_2012'] = {k: [round(float(q/np.mean(v)), 3) for q in v] for k, v in c.items()}; print('raw counts beside the lines, over their mean:', OUT['raw_counts_2012'])
# --- E: the same point of the cycle twice (exposures 1 and 4), scatter among the strong exposures, one wave through the four exposures of 2012
PH = [json.load(open('cycle.json'))['spectra'][e]['phase'] for e in EX]; OUT['repeat'] = {}
for n in ('A Hb+Hg+Hd', 'B blue, continuum order 5'):
    v = np.array(OUT[n]['values'])[:4]; g = v[[0, 2, 3]]; w = 1/g[:, 1]**2; m = (w*g[:, 0]).sum()/w.sum(); X4 = np.c_[np.ones(4), np.cos(2*np.pi*np.array(PH[:4])), np.sin(2*np.pi*np.array(PH[:4]))]/v[:, 1:]; q = np.linalg.lstsq(X4, v[:, 0]/v[:, 1], rcond=None)[0]
    OUT['repeat'][n] = dict(exposure_4_minus_1=round(float(v[3, 0] - v[0, 0]), 3), error=round(float(np.hypot(v[0, 1], v[3, 1])), 3), chi2_strong_three_equal_2dof=round(float((w*(g[:, 0] - m)**2).sum()), 1), wave_through_four_chi2_1dof=round(float(((v[:, 0]/v[:, 1] - X4 @ q)**2).sum()), 1), wave_predicts_2024=round(float(q @ [1, np.cos(2*np.pi*PH[4]), np.sin(2*np.pi*PH[4])]), 2))
    print(n, 'phases of 1 and 4: %.2f, %.2f' % (PH[0], PH[3]), OUT['repeat'][n])
# --- F: helium, equivalent width within 15 and 30 A of the line, parabola through the side windows
def helium(ex, l, hw, a, b):
    w, f, iv, _ = S[ex, 'both' if ex == '2012-coadd' else 'red' if l > 6300 else 'blue']; x = w - l; s = (iv > 0) & (abs(x) >= a) & (abs(x) <= b); c = (iv > 0) & (abs(x) <= hw); A = np.c_[np.ones(s.sum()), x[s], x[s]**2]; K = np.linalg.inv((A*iv[s, None]).T @ A); p = K @ (A.T @ (iv[s]*f[s])); Q = np.c_[np.ones(c.sum()), x[c], x[c]**2]; k = Q @ p; dl = np.gradient(w)[c]
    J = ((dl*f[c]/k**2)[:, None]*Q).sum(0); return round(float(((1 - f[c]/k)*dl).sum()), 2), round(float((np.sum(dl**2/iv[c]/k**2) + J @ K @ J)**.5), 2)
OUT['helium_widths_A'] = {f'{n}, +-{hw} A': {e: helium(e, l, hw, a, b) for e in EX + ['2012-coadd']} for n, l in (('He I 4027', 4027.3), ('He I 4473', 4472.7), ('He I 5017', 5017.1), ('He I 5877', 5877.2), ('He I 6680', 6680.0), ('He II 4687', 4687.0)) for hw, a, b in ((15, 20, 50), (30, 35, 80))}
print('helium, equivalent width (A):', *(f'{k}: ' + '  '.join('%.1f+-%.1f' % q for q in v.values()) for k, v in OUT['helium_widths_A'].items()), sep='\n  ')
# --- G: shift of Hbeta+Hgamma+Hdelta against the laboratory wavelengths (the SDSS wavelengths are already heliocentric); shape = Gaussians of the co-add fitted at +260 km/s
LN0 = dict(LN); LN.update({n: l*(1 + 260/299792.) for n, l in LN0.items()}); TG = {n: template(LN[n]) for n in LN}; V1 = np.arange(-600, 1101, 10.); OUT['line_shift_km_s'] = {}
def chi2(ex, v, s):
    c = 0.
    for n in ('Hb', 'Hg', 'Hd'): w, f, iv, _ = S[ex, 'blue']; y = w - LN0[n]; m = (abs(y) <= H) & (iv > 0); W = iv[m]**.5; A = poly(y[m])*(1 - s*shape(TG[n], w[m] - LN0[n]*(1 + v/299792.)))[:, None]; r = (f[m] - A @ np.linalg.lstsq(A*W[:, None], f[m]*W, rcond=None)[0])*W; c += r @ r
    return c
for e in EX: c = np.array([minimize_scalar(lambda s: chi2(e, v, s), bounds=(-.5, 3), method='bounded').fun for v in V1]); ok = V1[c < c.min() + 1]; OUT['line_shift_km_s'][e] = dict(best=float(V1[c.argmin()]), one_sigma=[float(ok.min()), float(ok.max())])
LN.update(LN0); print('line shift (km/s):', OUT['line_shift_km_s'])
OUT['signal_to_noise_per_pixel_4450_4800'] = {e: round(float(np.median((S[e, 'blue'][1]*S[e, 'blue'][2]**.5)[(S[e, 'blue'][0] > 4450) & (S[e, 'blue'][0] < 4800)])), 1) for e in EX}; print('signal-to-noise per pixel:', OUT['signal_to_noise_per_pixel_4450_4800'])
json.dump(OUT, open('lines.json', 'w'), indent=1)
