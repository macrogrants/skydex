"""Recomputes the numbers on the page from munoz2022.csv, ztf_nights.csv, forced.csv and atlas_nights.csv. Needs numpy; takes seconds."""
import csv, datetime, numpy as np
CB, CA, CD = 782.20, 825.23, 2458.47          # published delays in days after image C: B, A, D (Munoz et al. 2022)
DELAY = dict(B=CB, A=CA, D=CD)
day = lambda m: (datetime.date(1858, 11, 17)+datetime.timedelta(int(m))).isoformat()
num = lambda s: float(s) if s else np.nan

def clean(t, m, e, emax=.35):
    """drop poor nights and single wild ones (over 0.35 mag, and over 4 sigma, from the running median of 9 nights)"""
    k = np.isfinite(m) & np.isfinite(e) & (e < emax); t, m, e = t[k], m[k], np.hypot(e[k], .01)
    r = m-np.array([np.median(m[max(0, i-4):i+5]) for i in range(len(m))]); k = abs(r) < np.maximum(.35, 4*e); return t[k], m[k], e[k]
rows = list(csv.DictReader(open('munoz2022.csv'))); mj = np.array([float(r['mjd']) for r in rows]); CUT = mj.max()
OLD = {i: clean(mj, np.array([num(r[i]) for r in rows]), np.array([num(r['e'+i]) for r in rows]), .25) for i in 'ABCD'}
rows = list(csv.DictReader(open('ztf_nights.csv')))
def get(i, b): return tuple(np.array([float(r[c]) for r in rows if r['image'] == i and r['band'] == b]) for c in ('mjd', 'mag', 'err'))
ZTF = {(i, b): clean(*get(i, b)) for i in 'ABCD' for b in 'gr'}

def smooth(c, x, h=15, gap=20):
    """Gaussian-weighted mean (15 d) of curve c at times x; empty unless 3 nights lie within 20 d"""
    t, m, e = c; y = np.full(len(x), np.nan)
    for i, a in enumerate(x):
        if (abs(t-a) < gap).sum() < 3: continue
        k = abs(t-a) < 2.5*h; w = np.exp(-.5*((t[k]-a)/h)**2)/np.hypot(e[k], .03)**2; y[i] = (w*m[k]).sum()/w.sum()
    return y
def bins(c, w, nmin=1):
    t, m, e = c; b = np.floor(t/w); o = []
    for u in np.unique(b):
        k = b == u
        if k.sum() >= nmin: q = 1/e[k]**2; o.append(((t[k]*q).sum()/q.sum(), (m[k]*q).sum()/q.sum(), q.sum()**-.5))
    return np.array(o).T
def months(c, nmin=3, start=0):
    t, m, e = c; b = np.floor((t+start)/30); return np.array([(t[b == u].mean(), np.median(m[b == u])) for u in np.unique(b) if (b == u).sum() >= nmin]).T
rms = lambda x: np.sqrt(np.mean(x**2))

def zero_point():
    z = []
    for i in 'ABC':
        t, m, e = ZTF[i, 'r']; k = t < CUT; d = m[k]-smooth(OLD[i], t[k], 10, 12); z.append(np.nanmedian(d))
    return z
ZP = float(np.median(zero_point()))

def test_D(width, deep, span=800, show=True):
    c = ZTF['D', 'r']
    if deep: a = ZTF['A', 'r']; ok = set(np.floor(a[0][a[2] < .10])); k = np.array([int(x) in ok for x in c[0]]); c = tuple(x[k] for x in c)
    T = bins(c, width, 1 if width == 10 else 2); T = T[:, T[0] > CUT]; D = bins(OLD['D'], 10); ov = D[:, D[0] > CUT-span]
    off = np.nanmedian(ov[1]-smooth(OLD['C'], ov[0]-CD)); f = smooth(OLD['C'], T[0]-CD)+off+ZP; k = np.isfinite(f)
    last = np.median(D[1][D[0] > D[0].max()-60])+ZP; d = T[1][k]-f[k]
    if show: print(f"  {width}-day averages, {'deep' if deep else 'all'} nights, offset from last {span} d ({off:+.2f}): {k.sum()} averages {day(T[0][k].min())} to {day(T[0][k].max())}; "
        f"error rms {rms(d):.3f} (mean {d.mean():+.3f}); 'stays the same' {rms(T[1][k]-last):.3f}; its own later mean {T[1][k].std():.3f}; correlation {np.corrcoef(T[1][k], f[k])[0, 1]:.2f}")
    return T, f

def private(i, nmin, lo, hi, start=0):
    """changes of (trailing image minus image C shifted by its delay) between months lo to hi days apart, r band, both data sets joined"""
    J = {}
    for x in 'C'+i:
        a, z = OLD[x], ZTF[x, 'r']; k = z[0] > CUT; J[x] = tuple(np.r_[p+(ZP if n == 1 else 0), q[k]] for n, (p, q) in enumerate(zip(a, z)))
    t, m = months(J[i], nmin, start); d = m-smooth(J['C'], t-DELAY[i]); k = np.isfinite(d); t, d = t[k], d[k]
    c = np.array([d[b]-d[a] for a in range(len(t)) for b in range(len(t)) if lo < t[b]-t[a] < hi]); return c.std(), abs(c).max(), len(t)

def level(i, b, lo, hi):
    """mean flux from all forced measurements in the alert packets (non-detections included), relative to the reference image"""
    q = np.array([[float(r[c]) for c in ('mjd', 'diff_over_ref', 'err', 'ref_mag')] for r in csv.DictReader(open('forced.csv')) if r['image'] == i and r['band'] == b])
    q = q[(q[:, 0] > lo) & (q[:, 0] < hi)]
    if not len(q): return None
    w = 1/(q[:, 2]**2+.03**2); f = (q[:, 1]*w).sum()/w.sum(); e = w.sum()**-.5; r = q[0, 3]; mag = lambda x: r-2.5*np.log10(x)
    return len(q), mag(1+f), 1.0857*e/(1+f), mag(1+f+.05), mag(1+f-.05), day(q[0, 0]), day(q[-1, 0])

def joined(i):
    """r band of 2003-2025 on the ZTF scale: Munoz et al. until June 2018, ZTF after"""
    a, z = OLD[i], ZTF[i, 'r']; k = z[0] > CUT; return np.r_[a[0], z[0][k]], np.r_[a[1]+ZP, z[1][k]], np.r_[a[2], z[2][k]]

uJy = lambda m: 3631e6*10**(-.4*m)
def atlas(i, b): return np.array([[float(r[c]) for c in ('mjd', 'flux_change_uJy', 'err')] for r in csv.DictReader(open('atlas_nights.csv')) if r['image'] == i and r['band'] == b]).T
def amean(q, lo, hi, seed=1):
    """weighted mean of the nights (6 uJy added to each error for night-to-night scatter), 4-sigma clipped; error from resampling the nights"""
    t, m, e = q[:, (q[0] >= lo) & (q[0] < hi)]
    if len(t) < 2: return None
    e = np.hypot(e, 6); w = e**-2; a = (m*w).sum()/w.sum(); k = abs(m-a) < 4*e; m, w = m[k], w[k]; I = np.random.default_rng(seed).integers(0, len(m), (1000, len(m)))
    return (m*w).sum()/w.sum(), ((m[I]*w[I]).sum(1)/w[I].sum(1)).std(), len(m)
def offset(i, b):
    U = bins(ZTF[i, b], 10); p = smooth(ZTF['C', b], U[0]-DELAY[i]); k = np.isfinite(p) & (U[0] > U[0].max()-400); return np.median(U[1][k]-p[k]), k.sum()
def forecast_AB(x, b='r'):
    """light of A plus B in uJy, from the ZTF curve of image C to May 2025 only; summer gaps of C bridged by a straight line"""
    c = bins(ZTF['C', b], 10); c = c[:, c[0] < 60900]; f = 0
    for i in 'AB': f = f+uJy(np.interp(x-DELAY[i], c[0], c[1], left=np.nan, right=np.nan)+offset(i, b)[0])
    return f
BLEND = .78   # share of A+B that a point-source fit placed midway between them (1.9 arcsec from each) recovers in ATLAS's 4.5 arcsec images

if __name__ == '__main__':
    print('Magnitude step from Munoz r to ZTF r in spring 2018, from images A, B, C:', ' '.join('%.3f' % x for x in zero_point()), '-> used', round(ZP, 3))
    print('\n1. Image D in ZTF against image C of 2011-2018, shifted by the published', CD, 'd. Nothing after', day(CUT), 'enters the prediction.')
    for w, deep in ((10, False), (10, True), (30, False), (30, True)): test_D(w, deep)
    for s in (1500, 3000): test_D(10, False, s)
    T, f = test_D(10, False, show=False); S = []
    for x in np.arange(200, 5200, 20):
        p = smooth(OLD['C'], T[0]-x); k = np.isfinite(p)
        if k.sum() >= 50 and abs(x-CD) > 150: S.append((x, np.corrcoef(T[1][k], p[k])[0, 1], np.std(T[1][k]-p[k])))
    S = np.array(S); k = np.isfinite(f); print(f'  {len(S)} wrong delays: correlation at most {S[:, 1].max():.2f}; scatter at least {S[:, 2].min():.3f}, against {np.std((T[1]-f)[k]):.3f} for the published delay')
    print('  scatter for delays near the published one:', ' '.join('%d:%.3f' % (x, np.nanstd(T[1]-smooth(OLD['C'], T[0]-x))) for x in range(2400, 2530, 10)))
    rng = np.random.default_rng(1); c0 = np.corrcoef(T[1][k], f[k])[0, 1]; g = np.arange(0, 2600, 10.); x = T[0][k]-T[0][k].min()
    for tau in (200, 400, 800):   # pairs of unrelated random curves with a memory of tau days, sampled like the data
        a = np.exp(-10/tau); w = rng.normal(size=(2, 10000, len(g))); w[..., 1:] *= np.sqrt(1-a*a)
        for j in range(1, len(g)): w[..., j] += a*w[..., j-1]
        j = np.rint(x/10).astype(int); u, v = (y[:, j]-y[:, j].mean(1, keepdims=True) for y in w); r = (u*v).sum(1)/np.sqrt((u*u).sum(1)*(v*v).sum(1))
        print(f'  chance: unrelated random curves with a memory of {tau} d reach a correlation of 0.81 in {100*np.mean(r >= .81):.2f}% and {c0:.2f} in {100*np.mean(r >= c0):.2f}% of 10,000 trials')
    for i in 'ABC': p = smooth(ZTF[i, 'r'], T[0]); q = np.isfinite(p); print(f'  control, D against {i} at the same moment: correlation {np.corrcoef(T[1][q], p[q])[0, 1]:+.2f}')

    print('\n2. Image C lately (ZTF catalogue, 30-day medians)')
    for b in 'gr':
        t, m, e = ZTF['C', b]; k = t > 60600; q = np.floor(t[k]/30); print(' ', b, ' '.join(f'{day(t[k][q == u].mean())}:{np.median(m[k][q == u]):.2f}({(q == u).sum()})' for u in np.unique(q)))
    print('   forced measurements from the alert packets, non-detections included')
    for i in 'CA':
        for b in 'gr':
            for lo, hi in ((60300, 60400), (60940, 60990), (60990, 61080), (60940, 61080)):
                L = level(i, b, lo, hi)
                if L: n, m, e, a, z, d1, d2 = L; print(f'   {i} {b} {d1} to {d2}: {n} exposures, {m:.2f} +- {e:.2f}; {a:.2f} to {z:.2f} if the reference flux is off by 5%')
    for i in 'CB':
        j = joined(i); t, m = months(j); o = np.argsort(-m)[:5]
        print(f'   faintest months of {i} in r since 2003 (at least 3 nights):', ' '.join(f'{day(t[x])}:{m[x]:.2f}' for x in o), '| faintest night before July 2018 %.2f' % (OLD[i][1].max()+ZP))
        c = [(m[y]-m[x], day(t[x]), day(t[y])) for x in range(len(t)) for y in range(len(t)) if 0 < t[y]-t[x] < 330]; print(f'   largest earlier fade of {i} within 330 d: %.2f mag, %s to %s; largest rise %.2f' % (*max(c), -min(c)[0]))
        v = []
        for a in range(0, 30, 5): t, m = months(j, 3, a); v.append(max(m[y]-m[x] for x in range(len(t)) for y in range(len(t)) if 0 < t[y]-t[x] < 330))
        print('      the same for six ways to cut the calendar into months:', ' '.join('%.2f' % x for x in v))
        for how in ('medians', 'weighted means'):   # a 30-day window moved day by day, at least 5 nights
            S = []
            for x in np.arange(j[0].min(), j[0].max()+1):
                k = abs(j[0]-x) <= 15
                if k.sum() >= 5: S.append((j[0][k].mean(), np.median(j[1][k]) if how == 'medians' else np.average(j[1][k], weights=1/np.hypot(j[2][k], .03)**2)))
            t, m = np.array(S).T; g = t[None]-t[:, None]; f = np.where((g > 0) & (g < 330), m[None]-m[:, None], -9); a, b = np.unravel_index(f.argmax(), f.shape)
            print(f'      the same with a sliding 30-day window, {how}: {f[a, b]:.2f} ({day(t[a])} to {day(t[b])})')
    t, m = months(joined('D')); k = t < 53200; print('   image D in 2004 repeats image C in 1997 (D minus C taken as 0.49):', ' '.join(f'{day(a-CD)}:{v-.49:.2f}' for a, v in zip(t[k], m[k])))
    t, m = months(ZTF['C', 'g']); o = np.argsort(-m)[:3]; print('   faintest months in g since 2018:', ' '.join(f'{day(t[x])}:{m[x]:.2f}' for x in o))
    n = {int(a): v for a, v in zip(*ZTF['C', 'r'][:2])}; q = np.array([(v, v-n[int(a)]) for a, v in zip(*ZTF['C', 'g'][:2]) if int(a) in n])
    print('   colour of C, g minus r on the same night:', ' '.join(f'g {a}-{b}: {np.median(q[(q[:, 0] >= a) & (q[:, 0] < b), 1]):+.2f};' for a, b in ((19.2, 19.5), (19.5, 19.8), (19.8, 20.1), (20.1, 20.4), (20.4, 20.8))), f"low state {level('C', 'g', 60940, 61080)[1]-level('C', 'r', 60940, 61080)[1]:+.2f}")

    print('\n3. Changes private to B or A against image C, delays removed (r, 2003-2025)')
    for i in 'BA':
        for nmin, lo, hi in ((3, 200, 330), (3, 250, 450), (1, 250, 450)): s, x, n = private(i, nmin, lo, hi); print(f'  {i}, months with at least {nmin} night(s), {lo}-{hi} d apart: rms {s:.2f}, largest {x:.2f} mag ({n} months)')
        print(f'  {i}, months with at least 3 nights, 200-450 d apart, for six ways to cut the calendar into months: largest', ' '.join('%.2f' % private(i, 3, 200, 450, a)[1] for a in range(0, 30, 5)))

    half = lambda c, x: np.array([np.average(c[1][k], weights=c[2][k]**-2) if (k := abs(c[0]-a) < 91).sum() > 1 else np.nan for a in x])   # half-year means
    for i in 'AB':   # the years, bins and data range of Hawkins 2020, figure 2 (he gives 1.10 and 0.98 mag)
        x = np.arange(52990, 54640, 182.6); d = half(OLD['C'], x)-half(OLD[i], x+DELAY[i]); print(f'  image C minus image {i} in half-year means, {day(x[0])} to {day(x[-1])}, delay removed: range {np.nanmax(d)-np.nanmin(d):.2f} mag ({np.isfinite(d).sum()} means)')
    t, m = months(joined('B')); d = m-smooth(joined('C'), t-CB); k = np.isfinite(d) & (t > 55530) & (t < 55720); print('  B minus shifted C when B was at its minimum:', ' '.join(f'{day(a)}:{v:+.2f}' for a, v in zip(t[k], d[k])))

    print('\n4. ATLAS, difference images, uJy')
    W = dict(winter=(60640, 60730), before_gap=(60815, 60900), low=(60930, 61170), late_May_June_2026=(61180, 61210), autumn=(61300, 61400))
    for b in 'oc':
        q = atlas('C', b); r = {n: amean(q, *w) for n, w in W.items()}; print(f'  C {b}:', '; '.join(f'{n} {day(W[n][0])} to {day(W[n][1])}: {v[0]:+.1f} +- {v[1]:.1f} ({v[2]} nights)' for n, v in r.items() if v))
        loss, back = r['winter'][0]-r['low'][0], r['autumn'][0]-r['low'][0]; e = np.hypot(r['autumn'][1], r['low'][1])/loss; base = {'o': 'r', 'c': 'gr'}[b]
        full = np.mean([uJy(np.median(ZTF['C', x][1][(ZTF['C', x][0] > 60640) & (ZTF['C', x][0] < 60730)])) for x in base])
        print(f'     lost {loss:.1f} of about {full:.0f} uJy ({100*loss/full:.0f}%); regained {100*back/loss:.0f} +- {100*e:.0f}% of the loss by autumn 2026')
    q = atlas('C', 'o'); print('  C, orange nights around the gap of summer 2025 and in May 2026:', ' '.join(f'{day(a)}:{v:.0f}' for a, v in zip(q[0], q[1]) if 60820 < a < 60960 or 61165 < a < 61210))
    q = atlas('A+B', 'o'); q = q[:, q[0] > 61010]; p = BLEND*forecast_AB(q[0]); w = 1/(q[2]**2+36); k = np.isfinite(p); q, p, w = q[:, k], p[k], w[k]
    r = q[1]-p; r -= (r*w).sum()/w.sum(); c = q[1]-(q[1]*w).sum()/w.sum(); z = (q[1]-q[1].mean()) @ (p-p.mean())/len(p)/q[1].std()/p.std()
    print(f'  A+B, orange, {day(q[0].min())} to {day(q[0].max())}, {len(p)} nights, against the forecast from C (one free offset): chi2 {(r*r*w).sum():.0f}; no change {(c*c*w).sum():.0f}; correlation {z:.2f}')
    P = lambda lo, hi: p[(q[0] >= lo) & (q[0] < hi)].mean()
    for n, lo, hi in (('mid December 2025 to January 2026', 61010, 61072), ('April-May 2026', 61140, 61192), ('November 2026', 61340, 61375), ('11-23 December 2026', 61385, 61400)): a = amean(q, lo, hi); print(f'     {n}: measured {a[0]:+.1f} +- {a[1]:.1f} ({a[2]} nights), forecast {P(lo, hi)-P(61140, 61192):+.1f} relative to April-May; measured relative {a[0]-amean(q, 61140, 61192)[0]:+.1f}')

    print('\n5. If the fade of C is the quasar itself')
    first, last = 60951.5, 61170   # 3 October 2025, seen low by ZTF and ATLAS; about 10 May 2026 in ATLAS
    for i, dl in DELAY.items(): print(f'  C was faint by {day(first)} (its first clear measurement after the summer gap) and until about {day(last)}: {i} is faint by {day(first+dl)} and until about {day(last+dl)}')
    for i in 'BA':
        for b in 'gr':
            off, n = offset(i, b); L = level('C', b, 60940, 61080); C = L[1]
            x = np.array([61405, 61436, 61466, 61497, 61527, 61558, 61588, 61603.]); y = smooth(ZTF['C', b], x-DELAY[i])+off
            print(f'  {i} {b}: offset to C {off:+.2f} ({n} averages); ', ' '.join(f'{day(a)}:{v:.2f}' for a, v in zip(x, y) if np.isfinite(v)), f'; low level {C+off:.2f} ({L[3]+off:.2f} to {L[4]+off:.2f} for a 5% error of the reference flux)')
    a = months(ZTF['C', 'g']); a = a[1][a[0] < 60900][-1]; o = offset('B', 'g')[0]; C = level('C', 'g', 60940, 61080)[1]
    print(f'  test of image B: C went from g {a:.2f} (last month before the gap) to {C:.2f}. If the quasar did a share q of that (counted in magnitudes), B reaches g', ', '.join(f'{a+o+q*(C-a):.2f} (q={q})' for q in (0, .25, .5, .75, 1)))
