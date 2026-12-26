"""The cycle of WDJ0923+1544 from epochs.csv and atlas.csv: (1) search of all periods from 2 to 72 minutes, Gaia alone and ZTF alone; (2) one wave through Gaia + ZTF; (3) does it predict
Pan-STARRS (2010-2013) and ATLAS (2015-2026), which are not used in 1 and 2; (4) is the true cycle twice as long; (5) where in the cycle the spectra were taken. Writes cycle.json.
usage: uv run --with numpy,numba python fit_cycle.py      (one to two minutes)"""
import csv, json, numpy as np, numba as nb
T0 = 58600.
B = {}
for r in csv.DictReader(open('epochs.csv')): B.setdefault(r['band'], []).append((float(r['bmjd_tdb']) - T0, float(r['mag']), float(r['err'])))
def clean(a):   # 4.5 sigma clip, zero mean, errors multiplied so that the mean of (value/error)^2 is 1
    t, m, e = np.array(a).T; d = m - np.median(m); k = abs(d) < 4.5*np.maximum(e, 1.4826*np.median(abs(d))); t, m, e = t[k], m[k], e[k]
    m = m - np.average(m, weights=1/e**2); return t, m, e*max(1., np.sqrt(np.average(m**2/e**2)))
A = {}   # ATLAS: flux differences in microjansky; one zero point per filter and season; millimagnitudes through the star's mean flux (from its Pan-STARRS g, r, i magnitudes)
FLUX = dict(o=106.7, c=143.7)
for r in csv.DictReader(open('atlas.csv')): t = float(r['bmjd_tdb']); A.setdefault(f"ATLAS_{r['band']}_{int((t - 57230)//365.25)}", []).append((t - T0, -1.0857*float(r['ujy'])/FLUX[r['band']], 1.0857*float(r['err'])/FLUX[r['band']]))
A = {k: clean(v) for k, v in A.items() if len(v) >= 10}; B = {k: clean(v) for k, v in B.items()}; G = {'Gaia_G': B['Gaia_G']}; Z = {k: v for k, v in B.items() if k[:3] == 'ZTF'}; P = {k: v for k, v in B.items() if k[:3] == 'PS1'}
@nb.njit(fastmath=True)
def search(t, y, w, f0, df, n):   # chi-square drop of a sine with a free mean, at f0 + k*df
    N = len(t); W = w.sum(); out = np.empty(n, np.float32); c = np.cos(2*np.pi*((f0*t) % 1.)); s = np.sin(2*np.pi*((f0*t) % 1.)); dc = np.cos(2*np.pi*df*t); ds = np.sin(2*np.pi*df*t); yy = y - (w*y).sum()/W; v = w*yy
    for k in range(n):
        C = S = CC = CS = YC = YS = 0.
        for i in range(N):
            a = c[i]; b = s[i]; C += w[i]*a; S += w[i]*b; CC += w[i]*a*a; CS += w[i]*a*b; YC += v[i]*a; YS += v[i]*b; c[i] = a*dc[i] - b*ds[i]; s[i] = b*dc[i] + a*ds[i]
        SS = W - CC; CC -= C*C/W; CS -= C*S/W; SS -= S*S/W; D = CC*SS - CS*CS; out[k] = (YC*YC*SS - 2*YC*YS*CS + YS*YS*CC)/D if D > 1e-9*W*W else 0
    return out
def scan(L, f0=20., f1=720., df=2.5e-5, m=400000):
    top = []
    for a in range(0, int((f1 - f0)/df), m):
        p = sum(search(t, y, 1/e**2, f0 + a*df, df, m) for t, y, e in L.values()); j = np.argsort(p)[-200:]; top += [(float(p[i]), f0 + (a + i)*df) for i in j]
    o = []
    for p, f in sorted(top, reverse=True):
        if f < f1 and all(abs(f - q[1]) > 2e-3 for q in o): o.append((p, f))
        if len(o) == 3: return o
def fit(L, f):   # one wave of the same size and moment in all bands given, free means: chi-square drop, (cos, sin), covariance
    t, y, e = (np.concatenate(x) for x in zip(*L.values())); i = np.repeat(np.arange(len(L)), [len(v[0]) for v in L.values()]); x = 2*np.pi*((f*t) % 1); O = (i[:, None] == np.arange(len(L))).astype(float)
    A = np.c_[O, np.cos(x), np.sin(x)]/e[:, None]; C = np.linalg.inv(A.T @ A); q = C @ (A.T @ (y/e)); Q = O/e[:, None]; r0 = y/e - Q @ np.linalg.lstsq(Q, y/e, rcond=None)[0]; return (r0**2).sum() - ((y/e - A @ q)**2).sum(), q[-2:], C[-2:, -2:]
def size(L, f): d, q, C = fit(L, f); return dict(half_size_mmag=round(float(1000*np.hypot(*q)), 1), size_error=round(float(1000*np.sqrt(np.trace(C)/2)), 1), brightest_at=round(float(np.arctan2(-q[1], -q[0])/2/np.pi % 1), 3), drop=round(float(d), 1))
R = {}
for n, L in (('Gaia', G), ('ZTF', Z)): R['search_'+n] = [dict(period_min=round(float(1440/f), 4), drop=round(p, 1)) for p, f in scan(L)]; print(n, 'best periods 2 to 72 min:', R['search_'+n], flush=True)
rng = np.random.default_rng(1)
def shuffled(L): return {k: (t,)+tuple(np.array([y, e])[:, rng.permutation(len(t))]) for k, (t, y, e) in L.items()}
R['search_shuffled'] = {n: [round(scan(shuffled(L))[0][0], 1) for _ in range(3)] for n, L in (('Gaia', G), ('ZTF', Z))}; print('highest peak of shuffled data:', R['search_shuffled'], flush=True)
F = 1440/R['search_ZTF'][0]['period_min'] + np.arange(-2e-3, 2e-3, 2e-6); GZ = {**G, **Z}; J = np.array([fit(GZ, f)[0] for f in F]); k = J.argmax(); a = np.polyfit(F[k-10:k+11] - F[k], J[k-10:k+11], 2); f = F[k] - a[1]/2/a[0]; ef = (-a[0])**-.5
R['joint'] = dict(per_day=round(float(f), 6), per_day_error=round(float(ef), 6), period_s=round(float(86400/f), 4), period_error_s=round(float(86400/f**2*ef), 4), **size(GZ, f)); print('Gaia + ZTF', R['joint'])
R['bands'] = {n: size(L, f) for n, L in (('Gaia G', G), ('ZTF g', {k: v for k, v in Z.items() if k[4] == 'g'}), ('ZTF r', {k: v for k, v in Z.items() if k[4] == 'r'}), ('ATLAS o', {k: v for k, v in A.items() if k[6] == 'o'}), ('ATLAS c', {k: v for k, v in A.items() if k[6] == 'c'}), ('ATLAS', A), ('Pan-STARRS', P))}; print(R['bands'])
q = lambda *k: (np.average([R['bands'][n]['half_size_mmag'] for n in k], weights=[R['bands'][n]['size_error']**-2 for n in k]), sum(R['bands'][n]['size_error']**-2 for n in k)**-.5)
R['red_minus_green_mmag'] = {n: dict(difference=round(float(a[0] - b[0]), 1), error=round(float(np.hypot(a[1], b[1])), 1)) for n, a, b in (('ZTF', q('ZTF r'), q('ZTF g')), ('ATLAS', q('ATLAS o'), q('ATLAS c')), ('both', q('ZTF r', 'ATLAS o'), q('ZTF g', 'ATLAS c')))}; print('red minus green:', R['red_minus_green_mmag'])
def two(L, f):   # chi-square drop of a wave at f plus one at f/2
    t, y, e = (np.concatenate(x) for x in zip(*L.values())); i = np.repeat(np.arange(len(L)), [len(v[0]) for v in L.values()]); x = 2*np.pi*((f*t/2) % 1); O = (i[:, None] == np.arange(len(L))).astype(float)/e[:, None]
    d = lambda A: ((y/e - A @ np.linalg.lstsq(A, y/e, rcond=None)[0])**2).sum(); return d(O) - d(np.c_[O, np.c_[np.cos(2*x), np.sin(2*x), np.cos(x), np.sin(x)]/e[:, None]])
R['double_period_extra_drop'] = round(float(two(GZ, f) - fit(GZ, f)[0]), 1); print('extra chi-square drop from a wave of twice the period (2 free numbers):', R['double_period_extra_drop'])
def project(c, f, sh=0., P=P):
    n = q = 0.
    for t, m, e in P.values(): x = 2*np.pi*(f*t + sh); s = c[0]*np.cos(x) + c[1]*np.sin(x); w = 1/e**2; s = s - np.average(s, weights=w); n += (w*s*m).sum(); q += (w*s*s).sum()
    return n/q, q**-.5
c = fit(GZ, f)[1]; s, es = project(c, f); N = np.array([(lambda z: z[0]/z[1])(project(c, rng.uniform(20, 700), rng.uniform())) for _ in range(20000)])
R['pan_starrs'] = dict(points=sum(len(v[0]) for v in P.values()), share_of_predicted_wave=round(float(s), 2), error=round(float(es), 2), chance=round(float((N >= s/es).mean()), 4)); print('Pan-STARRS', R['pan_starrs'])
s, es = project(c, f, P=A); N = np.array([(lambda z: z[0]/z[1])(project(c, rng.uniform(20, 700), rng.uniform(), A)) for _ in range(5000)]); w = fit(A, f); d = (np.arctan2(-w[1][1], -w[1][0])/2/np.pi - R['joint']['brightest_at'] + .5) % 1 - .5
R['atlas'] = dict(points=sum(len(v[0]) for v in A.values()), share_of_predicted_wave=round(float(s), 2), error=round(float(es), 2), sigma=round(float(s/es), 1), best_of_5000_random_waves_sigma=round(float(N.max()), 1), brightest_later_by_cycles=round(float(d), 3), error_of_that=round(float(np.sqrt(np.trace(w[2])/2)/np.hypot(*w[1])/2/np.pi), 3)); print('ATLAS', R['atlas'], flush=True)
p0 = R['joint']['brightest_at']; tm = np.average(np.concatenate([v[0] for v in GZ.values()]), weights=np.concatenate([1/v[2]**2 for v in GZ.values()])); cov = fit(GZ, f)[2]; e0 = np.sqrt(np.trace(cov)/2)/np.hypot(*c)/2/np.pi
R['spectra'] = {r['exposure']: dict(phase=round(float((f*(float(r['bmjd_tdb_middle']) - T0) - p0) % 1), 3), error=round(float(np.hypot(e0, abs(float(r['bmjd_tdb_middle']) - T0 - tm)*ef)), 3), covers=round(float(float(r['seconds'])/86400*f), 2)) for r in csv.DictReader(open('exposures.csv'))}; print('phase of the middle of each exposure, 0 = brightest:', R['spectra'])
json.dump(R, open('cycle.json', 'w'), indent=1, default=float)
