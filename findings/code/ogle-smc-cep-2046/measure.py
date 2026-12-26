"""Every number quoted for OGLE-SMC-CEP-2046, from the attached tables (numpy only).  usage: python measure.py   -> prints, and writes seasons.csv
Swing = largest minus smallest value of the fitted main pulsation (first overtone, 0.7347 d). OGLE: each season is fitted by least squares with a constant, the main pulsation (2 waves) and the second one (second overtone, 0.5928 d, 1 wave).
Gaia (14 to 20 points a season): a constant and the light-curve shape of OGLE's last season, free in size and timing. TESS: 3 waves. Errors come from 200 resamplings."""
import csv, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); P1, P2 = .7346764, .59283; rng = np.random.default_rng(7); GI = 1.43   # GI: Gaia G swing / I swing, median of Magellanic overtone Cepheids
yr = lambda jd: 2000+(jd+2450000-2451544.5)/365.25; X = np.linspace(0, 1, 240, endpoint=False); OUT = []
def read(name): return list(csv.DictReader(open(f'{H}/{name}')))
O = read('ogle.csv'); og = lambda s, b='I': np.array([[float(r['hjd_minus_2450000']), float(r['mag']), float(r['error'])] for r in O if r['source'].startswith(s) and r['band'] == b])
DIA, PSF, O3, O3V, O4, O4V = og('OGLE-II database, diff'), og('OGLE-II database, prof'), og('OGLE-III'), og('OGLE-III', 'V'), og('OGLE-IV'), og('OGLE-IV', 'V')
g = read('gaia.csv'); GA = np.array([[float(r['g_time_bjd_tcb_minus_2455197.5'])+5197.5, float(r['g_mag'])] for r in g])
def waves(t, fr): return np.column_stack([h(2*np.pi*f*t) for f in fr for h in (np.cos, np.sin)])
def swing(c, n): return np.ptp(sum(c[2*k]*np.cos(2*np.pi*(k+1)*X)+c[2*k+1]*np.sin(2*np.pi*(k+1)*X) for k in range(n)))
def fit(t, y, p1=P1, p2=P2, n=2, second=True):
    A = np.c_[np.ones(len(t)), waves(t, [k/p1 for k in range(1, n+1)]+([1/p2] if second else []))]; q = np.ones(len(t), bool)
    for _ in range(4): c = np.linalg.lstsq(A[q], y[q], rcond=None)[0]; r = y-A@c; q = abs(r) < 4*r[q].std()
    return swing(c[1:], n), 2*np.hypot(c[-2], c[-1]) if second else np.nan, c[0], r[q].std()
def first(t, y, p, n, second=True):                                                    # first wave of the main pulsation: complex size (magnitudes) and its two errors, along and across
    A = np.c_[np.ones(len(t)), waves(t, [k/p for k in range(1, n+1)]+([1/P2] if second else []))]; q = np.ones(len(t), bool)
    for _ in range(4): c = np.linalg.lstsq(A[q], y[q], rcond=None)[0]; r = y-A@c; q = abs(r) < 4*r[q].std()
    V = np.linalg.inv(A[q].T@A[q])*(r[q]@r[q])/(q.sum()-A.shape[1]); z = c[1]+1j*c[2]; e = np.array([[z.real, z.imag], [-z.imag, z.real]])/abs(z); return z, *np.sqrt(np.diag(e@V[1:3, 1:3]@e.T)), c
_u = O4[O4[:, 0] >= 7120]; _z, _, _, _c = first(_u[:, 0], _u[:, 1], P1, 2); _w = _c[3]+1j*_c[4]; R21, F21 = abs(_w)/abs(_z), 2*np.angle(_z)-np.angle(_w)   # second wave of OGLE's last season: relative size and timing
shape = lambda x: np.cos(2*np.pi*x)+R21*np.cos(4*np.pi*x+F21); SHIFT = np.arange(0, 1, .005)
def shaped(t, y, p1=P1, full=False):                                                   # fixed shape, free size and timing
    S = shape(t/p1+SHIFT[:, None]); S = S-S.mean(1)[:, None]; k = S@(y-y.mean())/(S**2).sum(1); left = ((y-y.mean()-k[:, None]*S)**2).sum(1); left[k <= 0] = np.inf; i = np.argmin(left); z = k[i]*np.ptp(shape(X)), np.nan, y.mean()-k[i]*(shape(t/p1+SHIFT[i])).mean(), np.sqrt(left[i]/len(t)); return (z, -SHIFT[i]) if full else z
def boot(t, y, fit=None, **k):
    with np.errstate(all='ignore'): return np.std([(fit or globals()['fit'])(t[i], y[i], **k)[:2] for i in rng.integers(0, len(t), (200, len(t)))], axis=0)
def season(tag, a, edges, scale=1, how=None, **k):
    for lo, hi in zip(edges[:-1], edges[1:]):
        u = a[(a[:, 0] >= lo) & (a[:, 0] < hi)]
        if len(u) < 11: continue
        z, e = (how or fit)(u[:, 0], u[:, 1], **k), boot(u[:, 0], u[:, 1], fit=how, **k); OUT.append((tag, f'{yr(u[:, 0].mean()):.2f}', len(u), *(f'{v:.3f}' for v in (z[0]/scale, e[0]/scale, z[1]/scale, e[1]/scale, z[2])))); print(f'  {tag:38s} {OUT[-1][1]} n={len(u):4d}  main {z[0]/scale:.3f} +- {e[0]/scale:.3f}   second {z[1]/scale:.3f} +- {e[1]/scale:.3f}   mean {z[2]:.3f}')
E2 = [560, 850, 1230, 1650, 1900]; E3 = [2000, 2360, 2720, 3080, 3450, 3820, 4180, 4550, 4960]; E4 = [5300, 5640, 6030, 6400, 6760, 7120, 7500]
if __name__ == '__main__':
    print('1. The 1997-2000 I points of the OGLE-III Cepheid file against the OGLE-II database, same nights')
    for n, a in (('difference images', DIA), ('profile fits', PSF)):
        j = np.array([np.argmin(abs(O3[:, 0]-t)) for t in a[:, 0]]); q = abs(O3[j, 0]-a[:, 0]) < .012; x, y = a[q, 1], O3[j[q], 1]; k, c = np.polyfit(x, y, 1); print(f'  {n:18s} {q.sum()} common points, file = {k:.4f} x database + constant, left over {(y-k*x-c).std():.4f} mag')
    print('2. Swing in I (magnitudes), season by season'); season('OGLE-II database, difference images', DIA, E2); season('OGLE-II database, profile fits', PSF, E2); season('OGLE-III', O3, E3); season('OGLE-IV', O4, E4); season('OGLE-III file, 1997-2000 as printed', O3, E2)
    m = np.array([float(r[7]) for r in OUT if not r[0].startswith('OGLE-III file') and 'profile' not in r[0]]); print('  mean I of the seasons: %.3f to %.3f' % (m.min(), m.max()))
    print('   V band of the same OGLE-III and OGLE-IV files'); [season('V, '+s, a, e, n=1, second=False) for s, a, e in (('OGLE-III file', O3V, [560, 850]), ('OGLE-III file', O3V, [3700, 4180, 4550, 4960]), ('OGLE-IV', O4V, [5300, 5640, 6030]))]
    v, i, f = [float(next(r for r in OUT if r[0] == s and r[1] < '1998')[3]) for s in ('V, OGLE-III file', 'OGLE-II database, difference images', 'OGLE-III file, 1997-2000 as printed')]; print(f'   1997: V swing / I swing = {v/i:.1f} with the database I, {v/f:.1f} with the I of the OGLE-III file (usual for overtone Cepheids: 1.7)')
    EG = [6850, 7250, 7600, 7980, 8350, 8900]; print(f'3. Gaia G swing divided by {GI} (period 0.734857 d, shape of the OGLE curve of 2015-16, second pulsation not fitted)'); season('Gaia, on the I scale', GA, EG, scale=GI, how=shaped, p1=.734857)
    print('4. Second pulsation (0.5928 d) by era: best swing within the resolution, against the same search at 300 other periods')
    for n, a in (('OGLE-II 1997-98', DIA[(DIA[:, 0] > 560) & (DIA[:, 0] < 1230)]), ('OGLE-II 1999-2000', DIA[(DIA[:, 0] > 1230)]), ('OGLE-III 2001-03', O3[(O3[:, 0] > 2000) & (O3[:, 0] < 3080)]), ('OGLE-III 2004-09', O3[O3[:, 0] > 3080]), ('OGLE-IV 2010-13', O4[O4[:, 0] < 6760]), ('OGLE-IV 2014-16', O4[O4[:, 0] > 6760])):
        t, y = a[:, 0], a[:, 1].copy(); ed = E2+E3+E4+[7700]; s = np.digitize(t, ed); C = []
        for i in np.unique(s):
            m = (s == i)
            if m.sum() > 8: C += [m*1.]+[m*v for v in waves(t, [1/P1, 2/P1] if m.sum() > 20 else [1/P1]).T]
        C = np.column_stack(C); ok = abs(C).sum(1) > 0; t, y, C = t[ok], y[ok], C[ok]; Q = np.linalg.qr(C)[0]; y = y-Q@(Q.T@y); d = np.ptp(t)
        for _ in range(2): w = abs(y) < 4*y.std(); t, y, Q = t[w], y[w], np.linalg.qr(Q[w])[0]; y = y-Q@(Q.T@y)
        def b(f0, step=np.linspace(-.6, .6, 7)):
            r = []
            for f in f0+step/d: A = waves(t, [f]); A = A-Q@(Q.T@A); r.append(2*np.hypot(*np.linalg.lstsq(A, y, rcond=None)[0]))
            return max(r)
        N = [b(f) for f in rng.uniform(1.45, 1.95, 300) if abs(f-1/P2) > 4/d]; v = b(1/P2); print(f'  {n:18s} n={len(t):4d}  {v:.3f}   other periods: median {np.median(N):.3f}, 95% {np.percentile(N, 95):.3f}, largest {max(N):.3f}')
    T = read('tess_flux.csv')+read('tess_flux_comparison.csv'); ST = {r['number']: r for r in read('tess_stars.csv')}; KEEP = {}
    def tess(star, sec, p1, p2):
        a = np.array([[float(r['btjd']), float(r['flux']), float(r['background'])] for r in T if r['star'] == star and r['sector'] == str(sec)]); t, y, bg = a.T; B = [bg-bg.mean()]
        for s in np.split(np.arange(len(t)), np.where(np.diff(t) > .7)[0]+1):          # slow trends: one polynomial per stretch without gaps
            if len(s) > 24:
                u = 2*(t[s]-t[s].mean())/np.ptp(t[s])
                for k in range(1+int(min(5, np.ptp(t[s])/2.2))): v = np.zeros(len(t)); v[s] = u**k; B.append(v)
        B = np.array(B).T; ok = abs(B[:, 1:]).sum(1) > 0; t, y, B = t[ok], y[ok], B[ok]; M = [waves(t, [1/p1, 2/p1, 3/p1]+([1/p2] if p2 else [])), B]; q = np.ones(len(t), bool)
        for _ in range(5): A = np.c_[tuple(M)]; c = np.linalg.lstsq(A[q], y[q], rcond=None)[0]; r = y-A@c; q = abs(r-np.median(r[q])) < 4*1.48*np.median(abs(r[q]-np.median(r[q])))
        t, y, B = t[q], y[q], B[q]; main = waves(t, [1/p1, 2/p1, 3/p1])
        def extra(f, base):
            A = np.c_[waves(t, [f]), base]; z = np.linalg.lstsq(A, y, rcond=None)[0]; return 2*np.hypot(z[0], z[1]), np.arctan2(-z[1], z[0])/2/np.pi % 1
        KEEP[star, sec] = (t, y-np.c_[waves(t, [1/p2]) if p2 else np.zeros((len(t), 2)), B]@np.r_[c[6:8] if p2 else [0, 0], c[-B.shape[1]:]]); return swing(c[:6], 3), t.mean()-2450000+2457000, extra, np.c_[main, B], B
    fr = lambda A: 10**(.2*A)-10**(-.2*A); print('5. TESS: swing in electrons per second, and in I magnitudes through five steady Cepheids within 4 arcmin'); K = {}
    for s in (1, 27, 28, 67, 68, 94, 95):
        K[s] = [tess(c, s, float(r['period']), float(r['second_period'] or 0))[0]/fr(float(r['swing_I']))/10**(-.4*(float(r['I'])-17)) for c, r in ST.items() if c != '2046']; print(f'  sector {s:2d}: e/s per unit of light for the five comparison stars', np.round(K[s], 1), 'median %.1f' % np.median(K[s]))
    al = np.concatenate(list(K.values())); k0 = np.median(al); per = np.array(list(K.values())); print('  all: median %.1f, scatter %.0f%%; each star against its own median: scatter %.0f%%, worst %.0f%%' % (k0, 148*np.median(abs(al/k0-1)), 100*(per/np.median(per, 0)-1).std(), 100*abs(per/np.median(per, 0)-1).max()))
    cmp = np.array([[tess(c, s, float(r['period']), float(r['second_period'] or 0))[0] for s in K] for c, r in ST.items() if c != '2046']); print('  comparison stars, median swing of 2023-25 over that of 2018:', np.round(np.median(cmp[:, 3:], 1)/cmp[:, 0], 2)); MAIN = []
    I0 = 10**(-.4*(float(ST['2046']['I'])-17)); inv = lambda a: np.interp(a/k0/I0, fr(np.linspace(0, 2, 4000)), np.linspace(0, 2, 4000))
    Z = {}
    for s in K:
        a, tm, extra, base, B = tess('2046', s, P1, P2); MAIN.append(a); N1 = np.array([extra(f, B)[0] for f in np.arange(.9, 2.6, .02) if abs(f-1/P1) > .1 and abs(f-1/P2) > .1]); v, ph = extra(1/P2, base); N = np.array([extra(f, base)[0] for f in np.arange(1.45, 2.4, .01) if abs(f-1/P2) > .07])
        Z[s] = lambda f, e=extra, b=base: (lambda r: r[0]*np.exp(-2j*np.pi*r[1]))(e(f, b))
        OUT.append(('TESS, on the I scale', f'{yr(tm):.2f}', len(base), f'{inv(a):.3f}', '', f'{inv(v):.3f}', '', '')); print(f'  sector {s:2d} {yr(tm):.2f}  main {a:.2f} e/s = {inv(a):.2f} mag (other periods: 95% {np.percentile(N1, 95):.2f} e/s)   second {v:.2f} e/s = {inv(v):.3f} mag, phase {ph:.2f}; {len(N)} other periods: median {np.median(N):.2f}, 95% {np.percentile(N, 95):.2f}, largest {N.max():.2f} e/s')
    both = lambda f: abs(Z[27](f)+Z[28](f))/2; N = [both(f) for f in np.arange(1.45, 2.4, .01) if abs(f-1/P2) > .07]
    print(f'  sectors 27 and 28 as one series: second pulsation {both(1/P2):.2f} e/s = {inv(both(1/P2)):.3f} mag; {len(N)} other periods: median {np.median(N):.2f}, 95% {np.percentile(N, 95):.2f}, largest {max(N):.2f} e/s')
    print(f'  this star, median swing of 2023-25 over that of 2018: {np.median(MAIN[3:])/MAIN[0]:.2f}')
    print(f'6. Timing on one clock of {P1} d (cycles late; first wave of each season)'); W = []
    for a, ed in ((DIA, E2), (O3, E3), (O4, E4)):
        for lo, hi in zip(ed[:-1], ed[1:]):
            u = a[(a[:, 0] >= lo) & (a[:, 0] < hi)]; z, e1, e2, _ = first(u[:, 0], u[:, 1], P1, 2); W.append((u[:, 0].mean(), z, e1, e2))
    ph = np.unwrap([np.angle(w[1]) for w in W])/2/np.pi; ref = ph[-1]; print('  OGLE: '+', '.join(f'{yr(w[0]):.1f}: {p-ref:+.2f}+-{w[3]/abs(w[1])/2/np.pi:.2f}' for w, p in zip(W, ph)))
    G = [(lambda u: (u[:, 0].mean(), shaped(u[:, 0], u[:, 1], P1, True)[1]-ref))(GA[(GA[:, 0] >= lo) & (GA[:, 0] < hi)]) for lo, hi in zip(EG[:-1], EG[1:])]; g = np.unwrap([2*np.pi*v[1] for v in G])/2/np.pi; print('  Gaia: '+', '.join(f'{yr(v[0]):.1f}: {p-round(g[0]):+.2f}' for v, p in zip(G, g)))
    print('7. Two steady close periods drifting in and out of step, against the size and timing of the 18 OGLE seasons'); t = np.array([w[0] for w in W]); T0 = (t-t.mean())/365.25; z = np.array([w[1] for w in W]); n = z/abs(z)
    def pair(d1, d2, extra):
        s1, s2 = (np.hypot([w[k] for w in W], extra/2) for k in (2, 3)); D = np.conj(n)[:, None]*np.exp(2j*np.pi*np.outer(T0, (d1, d2))); y = np.conj(n)*z; A = np.r_[np.c_[D.real, -D.imag]/s1[:, None], np.c_[D.imag, D.real]/s2[:, None]]; c = np.linalg.lstsq(A, np.r_[y.real/s1, y.imag/s2], rcond=None)[0]
        q = D@(c[:2]+1j*c[2:]); return ((np.r_[y.real/s1, y.imag/s2]-A@c)**2).sum(), 2*abs(q), np.angle(q)/2/np.pi
    F = np.arange(-.3, .3001, .005)
    for extra in (0, .01):
        b = min((pair(f, h, extra)[0], f, h) for i, f in enumerate(F) for h in F[i+1:])
        for st in (.001, .0002): b = min((pair(b[1]+i*st, b[2]+j*st, extra)[0], b[1]+i*st, b[2]+j*st) for i in range(-6, 7) for j in range(-6, 7) if b[2]+j*st-b[1]-i*st > 1e-4)
        m, late = pair(b[1], b[2], extra)[1:]; print(f'  extra error {extra:.2f} mag: best chi-square {b[0]:.0f} for {2*len(W)-6} degrees of freedom; model swing 1997 {m[0]:.2f}, lowest {m.min():.2f}, last {m[-1]:.2f} (seen, first wave only: {2*abs(z[0]):.2f}, {2*abs(z).min():.2f}, {2*abs(z[-1]):.2f}); largest miss in timing {abs(late).max():.2f} cycle')
    with open(H+'/seasons.csv', 'w', newline='') as f: csv.writer(f, lineterminator='\n').writerows([('data', 'year', 'points', 'main_swing_mag', 'error', 'second_swing_mag', 'error2', 'mean_mag')]+OUT)
