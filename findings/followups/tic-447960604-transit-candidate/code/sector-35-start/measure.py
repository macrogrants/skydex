"""Our measured numbers on the page, from the tables in this folder (numpy only, about a minute). Run: uv run --with numpy python measure.py"""
import csv, itertools, numpy as np; from math import erf; from common import *
G = np.array([float(r['G']) for r in csv.DictReader(open('stars.csv'))])
def table(name, skip=0):
    r = list(csv.reader(open(name)))[skip:]; return r[0], np.array([[float(v) if v else np.nan for v in x] for x in r[1:]])
H, A = table('sector35_end.csv'); ids = np.array([int(h[1:]) for h in H[2:]]); LIKE = np.abs(G[ids] - G[0]) < 1.4; T = A[A[:, 0] == 1.4, 1]; L = {r: A[A[:, 0] == r, 2:].T for r in (1.0, 1.4, 1.8)}; END = T > 2267.06

print(f'1. End of the sector 35 piece: {len(T)} images, {T[0]:.3f} to {T[-1]:.3f}; {len(ids) - 1} other stars. Changes shared with stars of similar brightness are fitted before 2267.02 only, then removed from the whole piece')
v = L[1.4][0] / np.median(L[1.4][1:][LIKE[1:]], 0); print(f'   before that: target against the median of similar stars falls by {(v[T < 2266.45].mean() - v[(T > 2266.95) & (T < 2267.02)].mean()) * 1e3:.0f} ppt from the first 1.6 hours to 2266.95-2267.02')
rows = []
for r, n, lo, slope in itertools.product((1.0, 1.4, 1.8), (2, 3, 4, 6), (2266.3, 2266.6), (0, 1)):
    fit = (T > lo) & (T < 2267.02); Y = L[r]; d = np.array([rest(Y[k], design(T, shared(Y, LIKE, k, n), slope), fit)[END].mean() * 1e3 for k in range(len(ids))]); rows.append((r, slope, d[0], spread(d[1:]), (d[1:] <= d[0]).sum()))
    if n == 3 and lo < 2266.5: print(f'   radius {r} px, {n} shared changes, slope {"yes" if slope else "no "}: mean after 2267.06 {d[0]:6.1f} ppt; other stars scatter {spread(d[1:]):.1f}, lowest {d[1:].min():.1f}, as low as the target {(d[1:] <= d[0]).sum()} of {len(d) - 1}')
R = np.array(rows)
for s in (0, 1): q = R[R[:, 1] == s]; print(f'   all {len(q)} versions {"with" if s else "without"} a slope: target {q[:, 2].min():.1f} to {q[:, 2].max():.1f}, scatter {q[:, 3].min():.1f} to {q[:, 3].max():.1f}, stars as low {q[:, 4].min():.0f} to {q[:, 4].max():.0f} of {len(ids) - 1} (any in {(q[:, 4] > 0).sum()} versions)')
c = rest(L[1.4][0], design(T, shared(L[1.4], LIKE, 0, 3), 0), T < 2267.02) * 1e3; h = [c[(T > a) & (T <= a + 1 / 48)].mean() for a in np.arange(T[0] - 1e-6, 2267.0, 1 / 48)]
print(f'   before the fade ({(2267.02 - T[0]) * 24:.0f} hours) half-hour means scatter by {np.std(h):.1f} and single images by {c[T < 2267.02].std():.1f} ppt; images in the fade: {(T > 2267.035).sum()} in {(T[-1] - 2267.035) * 24:.1f} hours, of them after 2267.06: {END.sum()}; half-hour means from 2266.98:', ' '.join(f'{c[(T > a) & (T <= a + 1 / 48)].mean():.1f}' for a in np.arange(2266.98, 2267.14, 1 / 48)))

print('2. The same recipe at every data stop in the seven sectors')
S = table('stops.csv')[1]; t0 = S[S[:, 2] == 0]; o = S[S[:, 2] > 0]; ref = t0[np.abs(t0[:, 1] - 2267.146) < .01][0]
print(f'   {len(t0)} stops; target there {ref[3]:.1f} {ref[4]:.1f} {ref[5]:.1f}; at the others', ' '.join(f'{x[4]:.1f}' for x in t0 if x is not ref and abs(x[1] - ref[1]) > .01), '(sector 89: the dip of 3746.73 lies inside the fitted part)')
low = o[o[:, 4] <= ref[4]]; print(f'   other stars: {len(o)} cases, {len(low)} fall at least as far ({len(low) / len(o) * 100:.1f} percent), from {len(set(low[:, 2]))} stars:', '; '.join(f'star {int(x[2])} (G {G[int(x[2])]:.1f}) sector {int(x[0])}: {x[4]:.1f}' for x in low))

print('3. Complete dips (radius 1.4 px, shared changes and a slope fitted together with the dip)')
H, D = table('dips.csv'); di = np.array([int(h[1:]) for h in H[2:]]); rng = np.random.default_rng(3); mids, shape = {}, []
for name, s, near in (('second set', 9, 1566.27), ('second set', 89, 3746.73), ('second set', 110, 4369.66), ('109-day', 8, 1522.86), ('109-day', 36, 2286.06), ('109-day', 110, 4357.77)):
    q = D[(D[:, 0] == s) & (np.abs(D[:, 1] - near) < 1.2)]; t = q[:, 1]; ok = np.isfinite(q[:, 2:]).all(0); Y = q[:, 2:][:, ok].T; i = di[ok]; like = np.abs(G[i] - G[0]) < 1.4; cad = 30 if s < 10 else 10
    B = design(t, shared(Y, like, 0, 3), 1); grid = np.arange(near - .05, near + .05, .002); b = fitdip(Y[0], t, B, grid, np.arange(.22, .38, .01), (.02, .035, .05, .065, .08), cad); X = np.column_stack([B, -dip(t, b[1], b[2], b[3], cad)]); m = X @ np.linalg.lstsq(X, Y[0], rcond=None)[0]
    tr = np.array([fitdip(m + np.roll(Y[0] - m, rng.integers(1, len(t))), t, B, grid, (b[2],), (b[3],), cad) for _ in range(60)]); o = np.array([fitdip(Y[k], t, design(t, shared(Y, like, k, 3), 1), (b[1],), (b[2],), (b[3],), cad)[4] for k in range(1, len(i))]) * 1e3
    mids[s, name] = b[1]; shape += [b[2:]] if name == 'second set' else []
    print(f'   {name}, sector {s}: middle {b[1]:.3f} +- {tr[:, 1].std():.3f}, length {b[2] * 24:.1f} h, depth {b[4] * 1e3:.1f} +- {tr[:, 4].std() * 1e3:.1f} ppt; other stars as deep {(o >= b[4] * 1e3).sum()} of {len(o)}: {[int(x) for x in i[1:][o >= b[4] * 1e3]]}')

print('4. The sector 35 start, if its length and edges are the mean of the three complete dips of the second set')
l, e, dm = np.mean(shape, 0); q = []
for r, n, lo, slope in itertools.product((1.0, 1.4, 1.8), (2, 3, 4), (2266.3, 2266.6), (0, 1)):
    k = T > lo; b = fitdip(L[r][0][k], T[k], design(T, shared(L[r], LIKE, 0, n), slope)[k], np.arange(2267.08, 2267.28, .001), (l,), (e,), 10); q.append((r, b[1], b[4] * 1e3))
q = np.array(q); m35 = np.median(q[:, 1]); print(f'   length {l * 24:.1f} h, edges {e * 24:.1f} h, mean depth {dm * 1e3:.1f}: middle {m35:.3f} ({q[:, 1].min():.3f} to {q[:, 1].max():.3f}), start {m35 - l / 2:.3f}; depth in radius 1.4 px {np.median(q[q[:, 0] == 1.4, 2]):.1f}, all versions {q[:, 2].min():.1f} to {q[:, 2].max():.1f} ppt')
q = [fitdip(L[1.4][0], T, design(T, shared(L[1.4], LIKE, 0, 3), 0), np.arange(2267.08, 2267.32, .002), (l,), (x / 24,), 10) for x in (.1, .5, 1, 1.5, 2, 2.5, 3, 4)]; s2 = min(x[0] for x in q) / (len(T) - 6); print('   duration of the fall in hours, and how much worse than the best (chi2):', ', '.join(f'{x[3] * 24:.1f}: {(x[0] - min(y[0] for y in q)) / s2:.1f}' for x in q))

print('5. Which period? First and last complete dip fix the spacing')
a, z = mids[9, 'second set'], mids[110, 'second set']
for n in (9, 18, 27, 36, 54): P = (z - a) / n; k = np.arange(-2, n + 2); x = a + k * P; near = x[np.argmin(np.abs(x - m35))]; print(f'   {P:8.3f} d: nearest expected dip {near:.3f}, the sector 35 start would be {(m35 - near) * 24:+.1f} hours from it; sector 89 dip {((mids[89, "second set"] - a) / P - round((mids[89, "second set"] - a) / P)) * P * 1440:+.0f} min')
nx = z + (z - a) / 36; print(f'   next dip on the even 77.87-day line: BTJD {nx:.2f} (BTJD 4447.5 is 2027-02-11 00 h)')

print('6. Star 7, a G 13.0 variable star 1.1 arcmin away, fades at the same moment. How much of its changes is seen in the target? (hourly means, a line removed from every 2-day piece, dips left out)')
Q = table('hourly.csv')[1]; DIPS = np.array([1522.86, 1566.27, 2267.17, 2286.06, 3746.73, 4357.77, 4369.66]); X, Y = [], []
for p in np.unique(Q[:, 1]):
    k = (Q[:, 1] == p) & (np.abs(Q[:, 2:3] - DIPS).min(1) > .35) & np.isfinite(Q[:, 3:]).all(1)
    if k.sum() > 12: B = design(Q[k, 2], [], 1); X.append(rest(Q[k, 4], B, slice(None))); Y.append(rest(Q[k, 3], B, slice(None)))
X, Y = np.concatenate(X), np.concatenate(Y); k = np.abs(Y) < .02; X, Y = X[k], Y[k]; f = [np.polyfit(X[j], Y[j], 1)[0] for j in (rng.integers(0, len(X), len(X)) for _ in range(200))]; k7 = list(ids).index(7); d7 = rest(L[1.4][k7], design(T, shared(L[1.4], LIKE, k7, 3), 0), T < 2267.02)[END].mean() * 1e3
print(f'   {len(X)} hours: star 7 scatters by {X.std() * 1e3:.1f} ppt, the target by {Y.std() * 1e3:.1f}; share seen in the target {np.polyfit(X, Y, 1)[0]:.3f} +- {np.std(f):.3f}. Star 7 at the end of sector 35: {d7:.1f} ppt')

print('7. Where the light is lost at the end of sector 35: one star image (width 0.75 pixel) fitted to the loss in 5 x 5 pixels')
f = open('sector35_pixels.csv').readline().split(); x0, y0 = float(f[4]), float(f[5]); x1, y1 = float(f[-2]), float(f[-1]); F = table('sector35_pixels.csv', 1)[1][:, 1:].T
def image(x, y): e = lambda c: np.array([.5 * (erf((i + .5 - c) / .75 / 2 ** .5) - erf((i - .5 - c) / .75 / 2 ** .5)) for i in range(5)]); return np.outer(e(y), e(x)).ravel()
for lo, slope in ((2266.3, 0), (2266.6, 0), (2266.3, 1), (2266.6, 1)):
    fit = (T > lo) & (T < 2267.02); B = design(T, shared(L[1.4], LIKE, 0, 3), slope); r = np.array([rest(p, B, fit) for p in F]); M = -r[:, END].mean(1); k = END.sum(); I = np.where(fit)[0]; E = np.maximum(r[:, fit].std(1) * (1 / k + 1 / fit.sum()) ** .5, np.std([r[:, I[j:j + k]].mean(1) for j in range(0, len(I) - k + 1, k // 2)], 0))
    chi = lambda x, y: (((M - (p := image(x, y)) * (p * M / E ** 2).sum() / (p * p / E ** 2).sum()) / E) ** 2).sum(); g = np.arange(-1.2, 1.21, .05); Z = np.array([[chi(x0 + dx, y0 + dy) for dx in g] for dy in g]); i, j = np.unravel_index(Z.argmin(), Z.shape); sc = Z.min() / 22
    print(f'   from {lo}, slope {"yes" if slope else "no "}: best place {g[j]:+.2f} {g[i]:+.2f} px from the target ({np.hypot(g[i], g[j]) * 21:.0f} arcsec); worse by (scaled chi2) {(chi(x0, y0) - Z.min()) / sc:.0f} at the target, {(chi(x1, y1) - Z.min()) / sc:.0f} at the G 16.4 star 15 arcsec away')

print('8. How far off is the recipe where nothing happened? Two-hour blocks that end before the fade, predicted from the images up to an hour before each block')
for slope in (0, 1):
    M = np.array([[rest(L[r][0], design(T, shared(L[r], LIKE, 0, n), slope), T < e - .127)[(T > e - .087) & (T < e)].mean() * 1e3 for r in (1.0, 1.4, 1.8) for n in (2, 3, 4, 6)] for e in np.arange(2266.75, 2267.031, .04)])
    print(f'   slope {"yes" if slope else "no "}: {len(M)} blocks, 12 versions: target off by {M.min():.1f} to {M.max():.1f} ppt, typically {(M ** 2).mean() ** .5:.1f}')
