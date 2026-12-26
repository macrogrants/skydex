"""Recomputes the numbers on the page from the tables in this folder.  Run here:  uv run --with numpy python check_period.py [number of shuffled copies, default 5]   (about a minute)
Times are barycentric (TDB), in days after JD 2457850.5. Gaia fluxes in electrons per second; TESS fluxes in electrons per second with slow changes removed (make_tess.py)."""
import sys, numpy as np
F0 = 160.15442; SEC = (65, 99, 100, 101, 102); T00 = 2457850.5
def rows(fn): return np.genfromtxt(fn, delimiter=',', names=True, dtype=None, encoding='utf8')
wrap = lambda x: (x + .5) % 1 - .5; size = lambda b: np.hypot(b[1], b[2]); phase = lambda b: np.arctan2(b[2], b[1]) / 2 / np.pi; year = lambda d: 2000 + (d + T00 - 2451545) / 365.25
def gaia(b):
    """days, flux / median - 1, weights (1.2 percent added to every error), number of wild visits left out"""
    z = rows('gaia.csv'); z = z[z['band'] == b]; m = np.median(z['flux']); y = z['flux'] / m - 1; k = abs(y) < .6; return z['day'][k], y[k], 1 / np.hypot(z['flux_error'][k] / m, .012), int((~k).sum())
def tess(s): z = rows(f'tess_s{s}.csv'); return z['day'], z['flux']
def sine(t, y, w, f, fd=0., harm=1):
    """weighted fit of mean + cosine + sine (+ overtones); coefficients and chi-square"""
    a = 2 * np.pi * ((f * t + .5 * fd * t * t) % 1); X = np.stack([np.ones(len(t))] + [g(k * a) for k in range(1, harm + 1) for g in (np.cos, np.sin)], 1) * w[:, None]; b = np.linalg.lstsq(X, y * w, rcond=None)[0]; return b, ((y * w - X @ b) ** 2).sum()
def search(t, y, w, lo, hi, df, n=4096):
    """test value n ln(chi2 without wave / chi2 with wave) at every frequency"""
    W = w ** 2 / (w ** 2).sum(); y = y - (W * y).sum(); yy = (W * y * y).sum(); t = t - t.mean(); E = np.exp(2j * np.pi * np.outer(np.arange(n) * df, t)); E2 = E * E; F = np.arange(lo, hi, n * df); g = np.empty(n * len(F))
    for i, f in enumerate(F):
        u = np.exp(2j * np.pi * f * t); A = E @ (W * y * u); C = E @ (W * u); D = E2 @ (W * u * u); cc = .5 * (1 + D.real) - C.real ** 2; ss = .5 * (1 - D.real) - C.imag ** 2; cs = .5 * D.imag - C.real * C.imag
        g[i * n:i * n + n] = -len(t) * np.log(1 - (A.real ** 2 * ss + A.imag ** 2 * cc - 2 * A.real * A.imag * cs) / (cc * ss - cs * cs) / yy)
    return (F[:, None] + np.arange(n) * df).ravel(), g
def wave(t, v, f): return 2 * abs((v * np.exp(-2j * np.pi * ((f * t) % 1))).mean())
def period(n=200):
    """Gaia G: period, errors (chi-square curve; resampled visits), time of a light maximum near the middle of the data and its error"""
    t, y, w, _ = gaia('G'); tm = (w ** 2 * t).sum() / (w ** 2).sum(); ff = F0 + np.arange(-6e-5, 6e-5, 1e-6); c = np.array([sine(t, y, w, f)[1] for f in ff]); i = c.argmin(); ok = ff[c < c[i] * (1 + 1 / (len(t) - 4))]; rng = np.random.default_rng(5); B = []
    for _ in range(n): k = rng.integers(0, len(t), len(t)); f = ff[np.argmin([sine(t[k], y[k], w[k], f)[1] for f in ff[::3]]) * 3]; B.append((86400 / f, phase(sine(t[k] - tm, y[k], w[k], f)[0]) / f))
    return 86400 / ff[i], 86400 / F0 ** 2 * np.ptp(ok) / 2, np.std(B, 0), T00 + tm + phase(sine(t - tm, y, w, ff[i])[0]) / ff[i]
def tessphase(s, f=F0):
    """middle of the sector, phase of the wave there (0 = light maximum), its error"""
    T, v = tess(s); b = sine(T - T.mean(), v, np.ones(len(T)), f)[0]; return T.mean(), phase(b), v.std() * np.sqrt(2 / len(v)) / size(b) / 2 / np.pi
def centre():
    """place of the TESS signal: a round star image fitted to the wave in every pixel; chi-square at a place (arcsec east, north of the star)"""
    z = rows('tess_pixels.csv'); g = np.arange(-24, 24.1, 1.)
    def chi(x, y, q, s=16.): m = np.exp(-.5 * ((q['east_arcsec'] - x) ** 2 + (q['north_arcsec'] - y) ** 2) / s ** 2); v = 1 / q['error'] ** 2; a = (v * m * q['wave']).sum() / (v * m * m).sum(); return (v * (q['wave'] - a * m) ** 2).sum()
    allsec = lambda x, y: sum(chi(x, y, z[z['sector'] == k]) for k in SEC); C = np.array([[allsec(x, y) for y in g] for x in g]); i = np.unravel_index(C.argmin(), C.shape); return g[i[0]], g[i[1]], np.sqrt((C < C.min() + 1).sum() / np.pi), allsec, len(z)
def clock(free=False, jit=.015):
    """one clock for the Gaia G visits and the five TESS sectors. free: TESS may run ahead or behind Gaia by a constant. jit: extra error of a TESS phase, in cycles.
    Returns chi-square for every change of frequency FD and frequency F, plus the TESS misses and the offset"""
    t, y, w, _ = gaia('G'); F = F0 + np.arange(-9e-4, 9e-4, 5e-6); FD = np.arange(-2.4e-7, 1.6e-7, 4e-9); G = np.array([[(lambda b, c: (c, phase(b)))(*sine(t, y, w, f, d)) for f in F] for d in FD]); tm, p, e = np.array([tessphase(s) for s in SEC]).T; e = np.hypot(e, jit)
    r = wrap(F[None, :, None] * tm + .5 * FD[:, None, None] * tm ** 2 - G[:, :, 1, None] + p); o = np.zeros(r.shape[:2])
    if free: o = np.angle((np.exp(2j * np.pi * r) / e ** 2).sum(2)) / 2 / np.pi; r = wrap(r - o[:, :, None])
    return G[:, :, 0] / (G[:, :, 0].min() / (len(t) - 4)) + ((r / e) ** 2).sum(2), F, FD, r, o
if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 5; rng = np.random.default_rng(2)
    print('GAIA'); t, y, w, _ = gaia('G'); df = .2 / np.ptp(t); F, g = search(t, y, w, 16, 1080, df); i = g.argmax(); far = abs(F - F[i]) > .05; print(f'  G, all periods from 80 s to 90 min ({len(F)} frequencies): best {86400 / F[i]:.3f} s, test value {g[i]:.0f}; next best unrelated {g[far].max():.0f}', flush=True)
    H = []
    for _ in range(N): k = rng.permutation(len(t)); H.append(search(t, y[k], w[k], 16, 1080, df)[1].max())
    print(f'  same visits, brightness shuffled, {N} copies: best test values, highest five {np.round(np.sort(H)[-5:], 1)}', flush=True)
    P, e1, e2, Tm = period(); print(f'  G: period {P:.5f} s, error {e1:.5f} (chi-square) and {e2[0]:.5f} (resampled visits); a light maximum at BJD {Tm:.5f} +- {e2[1]:.5f} TDB')
    for f, h, n in ((F[i] / 2, .002, 'half the frequency (18-minute orbit)'), (432 - F0, .02, 'the mirror frequency of the 200 s TESS images, 317.8 s'), (55.10065, .002, "the frequency in Gaia DR4's short-timescale table, 26.1 min")): print(f'  test value at {n}: {search(t, y, w, f - h, f + h, h / 2000)[1].max():.0f}')
    S = {}
    for b in ('G', 'BP', 'RP'): T, v, u, cut = gaia(b); c = sine(T, v, u, F0)[0]; B = [sine(T[k], v[k], u[k], F0)[0] for k in rng.integers(0, len(T), (1000, len(T)))]; S[b] = np.array([size(q) / (1 + q[0]) for q in B]); print(f'  {b}: {len(T)} visits ({cut} left out), half-size {100 * size(c) / (1 + c[0]):.1f} +- {100 * S[b].std():.1f} % of the mean, light maximum at {phase(c) % 1:.3f} +- {np.std([wrap(phase(q) - phase(c)) for q in B]):.3f} cycle')
    print(f'  BP minus RP half-size: {100 * (S["BP"] - S["RP"]).mean():.1f} +- {100 * (S["BP"] - S["RP"]).std():.1f} %'); c1, x1 = sine(t, y, w, F0); c2, x2 = sine(t, y, w, F0, harm=2); print(f'  G, sine: chi-square {x1:.0f} for {len(t)} visits; with an overtone {x2:.0f}, half-size of the overtone {100 * np.hypot(c2[3], c2[4]) / (1 + c2[0]):.1f} %')
    print('TESS (wave at the Gaia period; noise = random error of a half-size)'); Q = []; d = rng.uniform(100, 214, 3000); d = d[abs(d - F0) > .5]
    for s in SEC: T, v = tess(s); n = v.std() * np.sqrt(2 / len(v)); a = wave(T, v, F0); D = max(wave(T, v, f) for f in d); tm, p, e = tessphase(s); print(f'  sector {s} ({year(tm):.2f}): {a:.3f} electrons/s = {a / n:.1f} times the noise; best of {len(d)} random other frequencies {D / n:.1f}; a light maximum at BJD {T00 + tm + p / F0:.5f} +- {e / F0:.5f} TDB'); Q.append((T, v / v.std()))
    T = np.concatenate([q[0] for q in Q[1:]]); v = np.concatenate([q[1] for q in Q[1:]]); n = np.sqrt(2 / len(T)); ff = F0 + np.linspace(-.05, .05, 401); A = np.array([wave(T, v, f) for f in ff]); print(f'  four 2026 sectors together: strongest at {ff[A.argmax()]:.4f} a day ({86400 / ff[A.argmax()]:.3f} s), {A.max() / n:.1f} times the noise; best of {len(d)} random others {max(wave(T, v, f) for f in d) / n:.1f}; at half the frequency {wave(T, v, F0 / 2) / n:.1f}')
    x = np.pi * 200 * F0 / 86400; print(f'  a 200 s image softens the wave by {100 * (1 - np.sin(x) / x):.0f} %'); a, b, e, f, m = centre(); print(f'  place of the signal, all five sectors: {a:+.0f} arcsec east, {b:+.0f} north of the star, +- {e:.1f}; chi-square there {f(a, b):.0f} for {m} pixels')
    print('NEIGHBOURS (Gaia DR4)'); z = rows('neighbours.csv'); q = z[z['separation_arcsec'].argmin()]; print(f'  {len(z)} within 22 arcsec; nearest: {q["separation_arcsec"]:.1f} arcsec, G {q["G"]:.1f}')
    for q in z[z['G'] < 18.5]: print(f'  G {q["G"]:.2f} at {q["separation_arcsec"]:.1f} arcsec: chi-square with the TESS signal there {f(q["east_arcsec"], q["north_arcsec"]):.0f}')
    print('ONE CLOCK FOR 2014 TO 2026'); ep = 86400 / P; tg = Tm - T00
    for s in SEC: tm, p, e = tessphase(s); late = wrap((tm - tg) * ep + p); s1 = np.hypot(np.hypot(e, .015), (tm - tg) * ep * e2[0] / P); print(f'  sector {s}: light maximum {late:+.2f} +- {s1:.2f} cycle later than the constant Gaia period predicts')
    for free in (False, True):
        C, F, FD, r, o = clock(free); z = abs(FD).argmin(); j = C[z].argmin(); i = np.unravel_index(C.argmin(), C.shape); ok = -FD[C.min(1) < C.min() + 4] / F0 * 365.25e7; print(f'  {"TESS may be ahead or behind by a constant" if free else "one clock"}: constant period chi-square {C[z, j]:.0f} (P {86400 / F[j]:.4f} s); steady change {C.min():.0f} (P {86400 / F[i[1]]:.4f} s on 2017-04-07, change {-FD[i[0]] / F0 * 365.25e7:+.1f}e-7 of the period a year, 2 sigma {ok.min():.1f} to {ok.max():.1f}; offset {o[i]:+.2f} cycle); about 107 degrees of freedom')
    print('BRIGHTNESS'); px, e, wd = .148, .058, 8.; pm = px + 3 * e; ab = lambda p: 17.83 + 5 * np.log10(p) - 10; D = 10 ** ((17.83 - wd + 5) / 5)
    print(f'  parallax {px} +- {e} mas: {1 / px:.1f} kpc and absolute G {ab(px):.1f} before dust ({ab(px - e):.1f} to {ab(px + e):.1f} for one sigma); at most {pm:.2f} mas at 3 sigma, so farther than {1 / pm:.1f} kpc and brighter than {ab(pm):.1f}; a white dwarf of absolute G {wd:.0f} would sit at {D:.0f} pc, parallax {1e3 / D:.1f} mas')
