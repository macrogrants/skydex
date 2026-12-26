"""How many cool white dwarfs have a brightness wave of 5 to 65 minutes? Rebuilds the numbers of the entry from the tables beside it.
  python rate.py          everything (seconds)
  python rate.py --boot   also the error with found stars and planted stars drawn again, 60 times (under a minute)
Two searches, A and B, each with its own code, its own rules and its own planted waves (planted.csv); both use the same measurements.
Columns. population files: T (K) and M (Suns) from the catalogue, hydrogen atmosphere assumed; pc = distance; lines = DESI type (H, none, or blank: other or no spectrum); heavy = 1 for a mass of 0.75 Suns or more in Kilic et al. (2026).
`heavy` and M use different mass scales: Kilic et al. take helium-rich atmospheres for stars without lines, which makes those typically 0.1 to 0.25 Suns lighter than M (32 of the 709 are heavy, against 410 by M).
magnetic = 1 for DESI types DAH, DAHe, DAH:, DAH? (hydrogen-line stars only); variable = 1 for the most variable stars in Gaia, the group searched first.
stars.csv: size = half-size in per cent, blank if that search did not pass the star; two_humps: does the cycle take two waves, by our test (J0752+4724 and J1446+2826 may do so too, see their rows: the full-cycle rates would then be 2.9 and 2.6); earlier_report 'period only' = the period stands in a table that does not call the star variable;
check (only stars without an earlier claim of a period) = result of a blind search by a third program, with tests of one-day copies, neighbours and seasons: vetted = found again, chance below 1 in 1,000;
likely = found again, but less clearly, or (J1840+4221) found clearly but not seen in the few older Pan-STARRS data; failed = not found again. Failed: only J0628+6626, which had passed B. It is left out of every count here; one line of the output gives B with it.
Search A first skipped 453 listed stars by a coding error. They were tested later with the same rules; J1840+4221 and J1912+2044 passed and are counted.
Rate = sum over found stars of 1 / (sum over listed stars of the chance that a wave of that size would be caught at that brightness)."""
import sys, os, numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.stats import fisher_exact
D = os.path.dirname(os.path.abspath(__file__)) + '/'
P = pd.concat([pd.read_csv(D + f'population_{i}.csv') for i in (1, 2)]).set_index('gaia_dr4')
S = pd.read_csv(D + 'stars.csv').set_index('gaia_dr4'); S = S[S.wave_s.between(300, 3900)]
ALL = S; S = S[S.check != 'failed']
W = pd.read_csv(D + 'planted.csv'); COLD = pd.read_csv(D + 'cooler.csv')
EDGE = np.linspace(15.5, 19.5, 81); MID = (EDGE[1:] + EDGE[:-1]) / 2

def caught(p, size, G):                      # chance of being caught: rises with size, falls with faintness, levels off below 1
    s = (np.log(size / 100) - (p[1] + p[2] * (G - 18.5) + p[3] * (G - 18.5)**2)) / np.exp(p[4])
    return 1 / (1 + np.exp(-(p[0] + p[5] * (G - 18.5)))) / (1 + np.exp(-s))
def fit(size, G, hit, start=(2.5, np.log(.018), .35, 0., -1.2, 0.), tol=1e-2):
    def loss(p): c = np.clip(caught(p, size, G), 1e-6, 1 - 1e-6); return -np.sum(np.where(hit, np.log(c), np.log(1 - c)))
    return minimize(loss, start, method='Nelder-Mead', options=dict(maxiter=6000, maxfev=6000, xatol=1e-3, fatol=tol)).x
def weights(G, sizes, p): n = np.histogram(G, EDGE)[0]; return np.array([1000 / (n * caught(p, a, MID)).sum() for a in sizes])
FIT = {k: fit(w.size_pct.values, w.G.values, w.caught.values == 1) for k, w in W.groupby('search')}
def rate(L, k, least=1.5, full=False, skip=()):   # L: listed stars; k: search; least: smallest half-size counted, per cent; full: count full cycles; skip: stars to leave out
    f = S[S.index.isin(L.index) & (S['size_pct_' + k] >= least) & ~S.index.isin(skip)]; w = weights(L.G, f['size_pct_' + k], FIT[k])
    if full: w = w[(f.wave_s * np.where(f.two_humps == 'yes', 2, 1) <= 3900).values]
    return w.sum(), np.sqrt((w**2).sum()), len(w)
def limit(L, k):                             # none found: 95% upper limit for waves of the usual sizes
    a = S['size_pct_' + k]; return 3 * weights(L.G, a[a >= 1.5], FIT[k]).mean()
def text(L, k, kw): r = rate(L, k, **kw); return '%5.2f +- %4.2f (%2d)' % r if r[2] else 'below %4.1f (none)' % limit(L, k)

ROWS = [('whole list', P, {}), ('  1% or more', P, dict(least=1)), ('  2% or more', P, dict(least=2)), ('  3% or more', P, dict(least=3)), ('  full cycle 5 to 65 min', P, dict(full=True)),
        ('within 100 parsecs', P[P.pc < 100], {}), ('6,900 to 9,000 K', P[P['T'] < 9000], {}), ('9,000 to 10,000 K', P[P['T'] >= 9000], {}),
        ('hydrogen lines, 0.75 Msun or more', P[(P.lines == 'H') & (P.heavy == 1)], {}), ('hydrogen lines, lighter', P[(P.lines == 'H') & (P.heavy == 0)], {}),
        ('no lines, 0.75 Msun or more', P[(P.lines == 'none') & (P.heavy == 1)], {}), ('no lines, lighter', P[(P.lines == 'none') & (P.heavy == 0)], {})]
def cold():                                  # the 784 most variable stars at 5,000 to 6,900 K, against the most variable stars of the list
    f = S[S.size_pct_B >= 1.5]; f = f[P.variable.reindex(f.index) == 1]; box = P[P.variable == 1]
    e = sum(weights(box.G, [a], FIT['B'])[0] / weights(COLD.G, [a], FIT['B'])[0] for a in f.size_pct_B); n = len(f); return e, n, (1 + e / n)**-(n + .5)
def boot(k, N=60, seed=1):
    r = np.random.default_rng(seed); w = W[W.search == k]; u = w.star.unique(); f = S[S['size_pct_' + k] >= 1.5]['size_pct_' + k].values; g = {i: x for i, x in w.groupby('star')}; o = []
    for _ in range(N):
        x = pd.concat([g[i] for i in r.choice(u, len(u))]); p = fit(x.size_pct.values, x.G.values, x.caught.values == 1, FIT[k], .1); o.append(weights(P.G, r.choice(f, r.poisson(len(f))), p).sum())
    return np.mean(o), np.std(o), np.percentile(o, [2.5, 97.5])
def wave(d, f):                              # one steady wave: half-size (per cent), error, time of maximum (cycles)
    x = 2 * np.pi * f * (d.mjd_tdb.values - 58600); X = np.c_[pd.get_dummies(d.band).values.astype(float), np.cos(x), np.sin(x)] / d.err.values[:, None]
    C = np.linalg.inv(X.T @ X); c = C @ X.T @ (d.mag / d.err).values; a = np.hypot(c[-2], c[-1]); return a / .010857, np.sqrt((C[-1, -1] + C[-2, -2]) / 2) / .010857, np.arctan2(-c[-1], -c[-2]) / 2 / np.pi

if __name__ == '__main__':
    po = S.earlier_report.str.startswith('period only'); no = S.earlier_report == 'none found'; print(f'{len(P)} listed stars; {len(S)} found with a wave of 300 to 3,900 s, any size: {(~po & ~no).sum()} reported before, {po.sum()} with only a period in a table, {no.sum()} with neither')
    a, b = S.size_pct_A >= 1.5, S.size_pct_B >= 1.5; print(f'1.5% or more: {a.sum()} in A, {b.sum()} in B, {(a & b).sum()} in both; two unequal humps in {(a & (S.two_humps == "yes")).sum()} of the {a.sum()} in A')
    print('\nstars per 1,000 with a wave of 1.5% or more       listed   search A             search B')
    for lab, L, kw in ROWS: print(f'{lab:48s} {len(L):7d}   ' + '   '.join(text(L, k, kw) for k in 'AB'))
    new = (po | no) & (a | b); un = S.index[new & (S.check != 'vetted')]
    print(f'\ncounted in A or B: {(a | b).sum()} stars, {new.sum()} of them without an earlier claim of a period, {len(un)} of these not "vetted": without those the rates are ' + ' and '.join('%.1f +- %.1f' % rate(P, k, skip=un)[:2] for k in 'AB'))
    q = [rate(P, k) for k in 'AB']; print(f'mean of A and B: {(q[0][0] + q[1][0]) / 2:.2f} per 1,000, 1 in {2000 / (q[0][0] + q[1][0]):.0f}')
    f = ALL[ALL.check == 'failed']; w = weights(P.G, f.size_pct_B, FIT['B'])[0]; print(f'with {f.star.iloc[0]}, which passed B and failed the later check, B would be {q[1][0] + w:.2f} ({q[1][2] + 1} stars)')
    late = S.index[S.star.isin(['J1840+4221', 'J1912+2044'])]; print('A without the two stars of the 453 tested late: %.2f +- %.2f (%d)' % rate(P, 'A', skip=late))
    print('\nHydrogen-line stars, heavy against light')
    for k in 'AB':
        H = P[P.lines == 'H']; f = H.index.isin(S.index[S['size_pct_' + k] >= 1.5]); h = (H.heavy == 1).values; t = [[(f & h).sum(), (~f & h).sum()], [(f & ~h).sum(), (~f & ~h).sum()]]
        print(f'  {k}: {t[0][0]} of {h.sum()} at 0.75 Msun or more, {t[1][0]} of {(~h).sum()} lighter; chance {fisher_exact(t)[1]:.0e}; magnetic: {(f & h & (H.magnetic == 1)).sum()} of the {t[0][0]}, {(h & (H.magnetic == 1)).sum()} of all {h.sum()} heavy, {(~h & (H.magnetic == 1)).sum()} of the {(~h).sum()} lighter')
    e, n, c = cold(); print(f'\n5,000 to 6,900 K: {e:.1f} waves expected among the {len(COLD)} most variable stars at the rate of the list (from {n} stars), none of 1.5% or more found (one of 1.0%: LHS 2273, 6,877 K, already published); chance {c:.0e}; so below {3 / e * rate(P, "B")[0]:.1f} per 1,000 (95%)')
    E = pd.read_csv(D + 'epochs_new.csv'); print('\nStars of the table in the entry: half-size (%) in Gaia and in ZTF at the listed wave, and Gaia peak minus ZTF peak (cycles)')
    for s, d in E.groupby('star'):
        q = pd.read_csv(D + 'new_stars.csv').set_index('star').wave_s[s]; g, z = wave(d[d.band == 'G'], 86400 / q), wave(d[d.band != 'G'], 86400 / q)
        print(f'  {s}  {q:10.4f} s   {g[0]:.1f} +- {g[1]:.1f}   {z[0]:.1f} +- {z[1]:.1f}   {(g[2] - z[2] + .5) % 1 - .5:+.2f}')
    if '--boot' in sys.argv:
        for k in 'AB': m, s, q = boot(k); print(f'planted stars drawn again too, search {k}: {m:.2f} +- {s:.2f}, 95% {q[0]:.1f} to {q[1]:.1f}')
