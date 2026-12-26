"""Recomputes the numbers on the page from the tables in this folder. Run: uv run --with numpy,pandas python check.py   (about 25 seconds)"""
import numpy as np, pandas as pd
rng = np.random.default_rng(1)
S = pd.read_csv('stars.csv').set_index('star'); C = [c for c in S.index if c != 'v991']   # C: the six steady giants with Gaia, Hipparcos and Tycho magnitudes
yr = lambda jd: 2000 + (np.asarray(jd) - 2451545) / 365.25

def wave(t, m, P, g=None):
    """Least-squares sine with one level per group g: mean level, full height, rms, share of the scatter explained."""
    g = np.zeros(len(t)) if g is None else np.asarray(g)
    D = np.array([(g == u) * 1. for u in np.unique(g)]).T; A = np.c_[D, np.cos(2*np.pi*t/P), np.sin(2*np.pi*t/P)]
    c = np.linalg.lstsq(A, m, rcond=None)[0]; r = m - A @ c; r0 = m - D @ np.linalg.lstsq(D, m, rcond=None)[0]
    return c[:-2].mean(), 2*np.hypot(*c[-2:]), r.std(), 1 - (r**2).sum() / (r0**2).sum()
def best(t, m, g=None, lo=5, hi=60):
    f = np.arange(1/hi, 1/lo, .1/np.ptp(t)); p = [wave(t, m, 1/q, g)[3] for q in f]; return 1/f[int(np.argmax(p))], max(p)

print('1. HIPPARCOS AND TYCHO (1990-93) AGAINST GAIA (2014-17). Positive = fainter in 1990-93')
drop = {}
for old, new, err in (('Hp', 'V_gaia', .024), ('VT', 'V_gaia', .026), ('BT', 'B_gaia', .051)):   # err: catalogue error of V991 Her
    x = S[old] - S[new]; drop[old] = x.v991 - x[C].mean(), np.hypot(x[C].std(), err)
    print(f'   {old}: V991 Her {drop[old][0]:+.2f} +- {drop[old][1]:.2f} mag; the six steady giants scatter by {x[C].std():.3f}')
print(f'   change of B-V (BT minus VT): {drop["BT"][0]-drop["VT"][0]:+.2f} +- {np.hypot(drop["BT"][1], drop["VT"][1]):.2f}; ordinary dust taking {drop["VT"][0]:.2f} mag in V would give {drop["VT"][0]/3.1:+.2f}')
L = pd.read_csv('like_giants.csv')   # every steady single Hipparcos giant of like colour and brightness
for old, new, err in (('Hp', 'V_gaia', .024), ('VT', 'V_gaia', .026), ('BT', 'B_gaia', .051)):
    y = L[old] - L[new]; m = y.median(); print(f'   {old} against {len(L)} giants of like colour (V 8 to 10, steady in both missions): V991 Her {S[old].v991-S[new].v991-m:+.2f}; the giants scatter by {1.4826*(y-m).abs().median():.3f} (robust), largest offset {max(y.max()-m, m-y.min()):.2f}')
y = (L.BT - L.VT) - (L.B_gaia - L.V_gaia); print(f'   change of BT-VT against them: {(S.BT.v991-S.VT.v991)-(S.B_gaia.v991-S.V_gaia.v991)-y.median():+.2f} +- {np.hypot(y.std(), np.hypot(.026, .051)):.2f}')
x = S.Hp - S.V_gaia; h = pd.read_csv('hipparcos.csv'); V = h.hp - x[C].mean(); V0 = S.V_gaia.v991; nights = V.groupby(np.floor(h.jd)).mean()
print(f'   Hipparcos on the V scale: {yr(h.jd.min()):.1f} to {yr(h.jd.max()):.1f}, {len(h)} points on {len(nights)} dates, range {V.min():.2f} to {V.max():.2f}; Gaia {V0:.2f}')
t, m = h.jd.values, V.values; P, _ = best(t, m); w = wave(t, m, P)
for name, v in (('median of all points', V.median()), ('mean of the dates', nights.mean()), (f'middle of one sine through all points (period {P:.2f} d, wave {w[1]:.2f})', w[0])):
    print(f'   {name}: V {v:.2f}, {v-V0:.2f} mag fainter than Gaia 2014-17, {100*10**(-.4*(v-V0)):.0f} % of its light')
g = (yr(t) >= 1991).astype(int) + (yr(t) >= 1992); print(f'   wave with a level for each year: {wave(t, m, P, g)[1]:.2f} mag')
k = (yr(t) >= 1991) & (yr(t) < 1992); print(f'   wave in 1991 alone: {wave(t[k], m[k], 20.19)[1]:.2f} mag ({k.sum()} points on {len(set(np.floor(t[k])))} dates). 1990 alone has only {len(set(np.floor(t[yr(t)<1991])))} dates: too few for a fit')

print('2. PLATES: V991 Her minus the median of the six steady giants on the same plate')
M = pd.read_csv('plates.csv'); M['yr'] = yr(M.jd); G = C + [c for c in M if c[0] == 'g']   # G: all 25 giants
B = [(1900, 1915), (1915, 1930), (1930, 1940), (1940, 1953), (1965, 1978), (1978, 1985), (1985, 1990)]; head = ' '.join(f'{a}-{b%100:02d}' for a, b in B)
def diff(s, o, need=3):
    """Star s against the others o, each other star first moved to the common level."""
    off = {c: (M[c] - M[[x for x in o if x != c]].median(axis=1)).median() for c in o}
    R = (M[o] - pd.Series(off)).where(M[o].notna().sum(axis=1) >= need).median(axis=1); return M[s] - R, off
bins = lambda d, k=True: [d[(M.yr >= a) & (M.yr < b) & k].dropna() for a, b in B]
d, off = diff('v991', C); M['d'] = d; z = bins(d)[0].median(); lab = S.B_gaia.v991 - np.median([S.B_gaia[c] - off[c] for c in C]); sc = np.std([S.B_gaia[c] - off[c] for c in C])
print(f'   plates {len(M)}; after 1965: {M.series[M.yr > 1965].value_counts().to_dict()}'); print('   years     ', head)
print('   V991 Her  ', ' '.join(f'{x.median()-z:+7.2f}' for x in bins(d)))
print('   error     ', ' '.join(f'{1.2533*x.std()/len(x)**.5:7.3f}' for x in bins(d)))
print('   plates    ', ' '.join(f'{len(x):7d}' for x in bins(d)))
for c in C: y = [x.median() for x in bins(diff(c, [o for o in C if o != c])[0])]; print(f'   {c:10s}', ' '.join(f'{v-y[0]:+7.2f}' for v in y), ' (steady giant treated the same way)')
print(f'   against the blue brightness in 2014-17 (tie good to {sc:.2f}):', ' '.join(f'{x.median()-lab:+.2f}' for x in bins(d)))

print('   THE SAME AGAINST 25 GIANTS (six above, 19 of giants19.csv), all plates and series by series. giants: middle, most brightened, most faded')
D25 = {s: diff(s, [c for c in G if c != s], 8)[0] for s in ['v991'] + G}
for ser in ('all', 'ac', 'am', 'ai', 'dnb'):
    k = np.ones(len(M), bool) if ser == 'all' else (M.series == ser).values
    T = pd.DataFrame({s: [x.median() if len(x) >= 12 else np.nan for x in bins(D25[s], k)] for s in D25}); T = T - T.bfill().iloc[0]; first = True
    for (a, b), (_, r) in zip(B, T.iterrows()):
        q = r[G].dropna()
        if np.isnan(r.v991) or len(q) < 10: continue
        if first: print(f'   {ser:4s}{a}-{b%100}: start'); first = False; continue
        print(f'   {ser:4s}{a}-{b%100}: V991 Her {r.v991:+.2f}; {len(q)} giants {q.median():+.2f}, {q.min():+.2f}, {q.max():+.2f}; giants that faded as much: {(q >= r.v991).sum()}')

Q = pd.read_csv('giants19.csv').set_index('star'); X = pd.concat([S[['g', 'bp_rp']], Q[['g', 'bp_rp']]]); X = X - X.loc['v991']; X.insert(0, 'one', 1.)   # does the drift of a giant depend on its brightness and colour?
T = pd.DataFrame({s: [x.median() for x in bins(D25[s])] for s in D25}); T = T - T.iloc[0]
print('   drift expected for a giant as bright and red as V991 Her, from a fit to the 25:', ' '.join(f'{a}-{b%100}: {np.linalg.lstsq(X.loc[G].values, r[G].values.astype(float), rcond=None)[0][0]:+.2f}' for (a, b), (_, r) in list(zip(B, T.iterrows()))[1:]))

BT_ = pd.concat([S.B_gaia[C], Q.b_est]); lev = M[G].median(); com = (M[G] - lev).where(M[G].notna().sum(axis=1) >= 8).median(axis=1)   # plate scale: a line through the 25 giants in each period
r = []; sl = []
for a, b in B:
    k = (M.yr >= a) & (M.yr < b); y = (M.loc[k, G].sub(com[k], axis=0)).median(); L1 = np.polyfit(BT_[G].astype(float), y, 1)
    for _ in range(4): e = y - np.polyval(L1, BT_[G].astype(float)); q = e.abs() < 3*e[e.abs() < 3*e.std()].std(); L1 = np.polyfit(BT_[G][q].astype(float), y[q], 1)
    r.append(((M.v991 - com)[k].median() - L1[1])/L1[0]); sl.append(L1[0])
r = np.array(r); print('   PLATE SCALE: one magnitude of the giants (B from Gaia) is', ' '.join(f'{v:.2f}' for v in sl), 'mag on the plates'); print('   V991 Her with that scale undone, fade from 1900-15:', ' '.join(f'{v:+.2f}' for v in r - r[0]), '; against 2014-17:', ' '.join(f'{v:+.2f}' for v in r - S.B_gaia.v991))

print('3. TWENTY-DAY WAVE ON PLATES, phase free in each year, against waves planted in shuffled data (peak to peak)')
F = np.arange(1/26, 1/15.5, 3e-4); N = 40
for a, b, plant, clip in ((1900, 1915, (.15,), .6), (1915, 1930, (.15,), .6), (1930, 1940, (.15,), .6), (1980, 1990, (.2, .3), .8), (1985, 1990, (.2, .3), .8)):
    q = M[(M.yr >= a) & (M.yr < b) & M.d.notna()]; ye = np.floor(q.yr); y = q.d - q.groupby(ye).d.transform('median'); k = (abs(y) < clip).values; t, y, ye = q.jd.values[k], y.values[k], ye.values[k]; W = 0; T = 0; n = 0
    for u in np.unique(ye):
        i = np.where(ye == u)[0]
        if len(i) < 12: continue
        sh = lambda A: [rng.permutation(y[i]) + A/2*np.sin(2*np.pi*t[i]/20.18 + rng.uniform(0, 6.28)) for _ in range(N)]
        Z = np.array([y[i]] + sh(0) + sum([sh(A) for A in plant], [])).T; Z = Z - Z.mean(0); T = T + (Z**2).sum(0); n += len(i); o = []
        for v in F: A = np.c_[np.cos(2*np.pi*v*t[i]), np.sin(2*np.pi*v*t[i])]; Q = np.linalg.qr(A - A.mean(0))[0]; o.append(((Q.T @ Z)**2).sum(0))
        W = W + np.array(o)
    s = (W/T).max(0); txt = '; '.join(f'planted {A} mag: {np.median(p):.2f}, stronger than the real data in {(p > s[0]).mean()*100:.0f} % of trials' for A, p in zip(plant, s[1+N:].reshape(len(plant), N)))
    print(f'   {a}-{b}: {n} plates, strongest wave explains {s[0]:.2f}; shuffled {np.median(s[1:1+N]):.2f}, at most {s[1:1+N].max():.2f}; {txt}')

Z = pd.read_csv('bordeaux.csv').set_index('star'); x = Z.v_m - S.V_gaia; c = [i for i in Z.index if i != 'v991']; print(f'4. BORDEAUX MERIDIAN CIRCLE, {Z.mean_epoch.v991:.1f}: V991 Her {x.v991-x[c].mean():.2f} +- {np.hypot(Z.err.v991, x[c].std()):.2f} mag fainter than Gaia 2014-17, tied with {len(c)} of the steady giants (they scatter by {x[c].std():.3f})')
print('   ASAS-3 (V)'); a = pd.read_csv('asas3_yearly.csv'); print(f'   level {a.v_mean_of_wave.min():.2f} to {a.v_mean_of_wave.max():.2f}, wave {a.wave_peak_to_peak.min():.2f} to {a.wave_peak_to_peak.max():.2f} mag')
print('5. GAIA BRIGHTNESS (G) AND COLOUR (BP-RP), yearly medians'); E = pd.read_csv('gaia_brightness.csv'); E['c'] = E.bp - E.rp; Y = E.groupby(np.floor(E.year).astype(int))[['g', 'c']].median()
print('  ', ' '.join(f'{y}: {r.g:.2f} {r.c:.3f}' for y, r in Y.iterrows())); f19 = Y.g[2019] - E.g[E.year < 2017.4].median()
print(f'   2019 is {f19:.2f} mag fainter than 2014-17 in G: against 2019 the star was {w[0]-V0-f19:.2f} to {V.median()-V0-f19:.2f} mag fainter in 1990-93')
P, s = best(E.day.values, E.g.values, np.floor(E.year)); print(f'   best period {P:.2f} d (explains {s:.2f}), wave', ' '.join(f'{lo}-{hi}: {wave(x.day.values, x.g.values, 20.18, np.floor(x.year))[1]:.2f}' for lo, hi in ((2014, 2016), (2016, 2018), (2018, 2020)) for x in [E[(E.year >= lo) & (E.year < hi)]]))

print('6. GAIA VELOCITIES'); R = pd.read_csv('gaia_velocities.csv'); t, v, e = R.day.values, R.rv.values, R.err.values; w = 1/e**2; mu = (w*v).sum()/w.sum(); vb = R.broadening.median()
print(f'   {len(v)} visits over {np.ptp(t):.0f} d, mean {mu:.1f}, scatter {v.std(ddof=1):.2f}, median error {np.median(e):.2f} km/s, chi2/dof {(((v-mu)/e)**2).sum()/(len(v)-1):.1f}, line broadening {vb:.0f} km/s')
q = [wave(t, v, p) for p in np.arange(19.5, 21, .01)]; j = int(np.argmax([x[3] for x in q])); sh = [max(wave(t, u, p)[3] for p in np.arange(19.5, 21, .05)) for u in (rng.permutation(v) for _ in range(1000))]
print(f'   best orbit near the spin period: K {q[j][1]/2:.2f} km/s, explains {q[j][3]:.2f}; shuffled visits do as well in {np.mean(np.array(sh) >= q[j][3])*100:.0f} % of trials')
def msini(K, P, M1):
    m = .01
    for _ in range(60): m = K*(P/365.25)**(1/3)*(M1+m)**(2/3)/29.785
    return m
for P in (5, 10.1, 20.18, 40.4, 100, 400, 1000, 1500):   # largest circular orbit whose scatter would not exceed the observed one in 95 % of trials, counting only the measurement errors as noise
    for K in np.arange(.1, 9, .1):
        if np.mean([(K*np.sin(2*np.pi*t/P+f) + rng.normal(0, e)).std(ddof=1) > v.std(ddof=1) for f in rng.uniform(0, 2*np.pi, 400)]) > .95: break
    print(f'   P {P:7.1f} d: K < {K:.1f} km/s, M sin i < {msini(K, P, 1):.3f} (star of 1 Msun) or {msini(K, P, 2.5):.3f} (2.5 Msun)')
for M1 in (1, 1.5, 2.5):
    K = 29.785*.08/(M1+.08)**(2/3)*(20.18/365.25)**(-1/3); i = np.arcsin(.8/K); print(f'   a 0.08 Msun companion at 20.18 d, edge-on, gives K {K:.1f} km/s around {M1} Msun; hidden below 0.8 km/s within {np.degrees(i):.0f} degrees of face-on ({(1-np.cos(i))*100:.1f} % of random orbits)')

print('7. ROUGH ESTIMATES (blackbodies, no limb darkening)')
f = lambda lam, T: 1/(np.exp(14388/(lam*T)) - 1)
for dm in (.84, 1.0, 1.24):
    L = 1 - 10**(-.4*dm); A = L/(1 - f(.55, 3500)/f(.55, 4750)); print(f'   {dm:.2f} mag lost over a whole turn: spots cover {L*100:.0f} % of the disc if black, {A*100:.0f} % if 3,500 K on a 4,750 K star; B-V change {-2.5*np.log10(1-A*(1-f(.44, 3500)/f(.44, 4750)))-dm:+.2f}')
for Rs in (6., 7.): ve = 50.6*Rs/20.18; print(f'   radius {Rs:.0f} Rsun turning in 20.18 d: {ve:.0f} km/s at the equator; line broadening of {vb:.0f} or 9.5 km/s (Gaia DR4, DR3) puts the spin axis {np.degrees(np.arcsin(vb/ve)):.0f} or {np.degrees(np.arcsin(9.5/ve)):.0f} degrees from the line of sight')
