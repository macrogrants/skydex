"""Recomputes the numbers of the page from the tables in this folder.  uv run --with numpy python recheck.py"""
import csv, json
import numpy as np

C = 299792.458
G = json.load(open('geometry.json')); T0 = G['T0_s_of_day']
col = lambda f, *k: [np.array([float(r[c]) if r[c] else np.nan for r in csv.DictReader(open(f))]) for c in k]
v = lambda k: np.array(G[k])
unit = lambda ra, de: np.array([np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))])
S = unit(*G['gaia_source_ra_dec']); WIND, MARS, VMARS = v('wind'), v('mars'), v('mars_velocity_km_s')
ot, ox, oy, oz = col('odyssey_orbit.csv', 'ut_s_of_day', 'x_km', 'y_km', 'z_km'); ORB = np.c_[ox, oy, oz]

def mars_delay(n):
    """Arrival at Mars Odyssey minus Konus-Wind T0 (s) for unit vectors n, and whether Mars hides the place"""
    n = np.atleast_2d(n); a = np.zeros(len(n)); od = np.zeros_like(n)
    for _ in range(5):
        od = np.array([np.interp(T0 + a, ot, ORB[:, k]) for k in range(3)]).T
        a = -((MARS + VMARS * a[:, None] + od - WIND) * n).sum(1) / C
    r = np.linalg.norm(od, axis=1)
    return a, np.degrees(np.arccos(np.clip(-(od * n).sum(1) / r, -1, 1))) > np.degrees(np.arcsin(3396 / r))

# Konus-Wind template: excess over a flat background, 80-350 keV
kt, k1, k2 = col('konus_curve.csv', 's_from_T0_bin_start', 'S2_20_80_keV_counts_per_s', 'S2_80_350_keV_counts_per_s')
on = (kt > 0) & (kt < 21.5); off = (kt < -4) | (kt > 27)
tpl = {n: np.where(on, np.clip(np.nan_to_num(k - np.nanmean(k[off])), 0, None), 0) for n, k in (('80-350 keV', k2), ('20-350 keV', k1 + np.nan_to_num(k2, nan=np.nanmean(k2[off]))))}
edge = np.append(kt, kt[-1] + 2.944)

def fit(x, y, lag, ex, width, half, deg):
    """Least squares: template moved by lag + smooth background. Counts per Konus count and its error for pure counting noise. x = bin starts from T0"""
    m = (x > lag + 12 - half) & (x < lag + 12 + half); t, d = x[m], y[m]; cum = np.append(0, np.cumsum(ex) * 2.944)
    s = np.interp(t - lag + width, edge, cum) - np.interp(t - lag, edge, cum); u = (t - lag - 12) / half
    if s.sum() < .9 * ex.sum() * 2.944 or len(t) < 1.2 * half / width: return np.nan, np.nan   # gap in the data
    A = np.c_[s, *[u ** p for p in range(deg + 1)]]; I = np.linalg.inv(A.T @ A); c = I @ (A.T @ d)
    return c[0], np.sqrt(I[0, 0] * d.mean())

if __name__ == '__main__':
    print('1. THE FADE')
    rows = [r for r in csv.DictReader(open('gaia_passes.csv')) if r['recorded'] == 'yes']
    sec = np.array([sum(float(a) * b for a, b in zip(r['utc_at_gaia'][11:].split(':'), (3600, 60, 1))) for r in rows])
    m = np.array([float(r['G_mag']) for r in rows]); e = np.array([float(r['G_error']) for r in rows]); h = (sec - T0 - 8) / 3600
    sl = np.diff(m) / 2.5 / np.diff(np.log10(h)); se = np.hypot(e[1:], e[:-1]) / 2.5 / np.diff(np.log10(h))
    print('   hours after the burst', h.round(2), ' power-law slopes', sl.round(2), '+-', se.round(2))
    def single(t0, floor):
        """One power law counted from t0 (s of day): chi2 for the three passes and slope"""
        s = np.hypot(e, floor); A = np.c_[np.ones(3), 2.5 * np.log10((sec - t0) / 3600)]; W = A / s[:, None] ** 2; c = np.linalg.solve(W.T @ A, W.T @ m); return (((m - A @ c) / s) ** 2).sum(), c[1]
    hm = lambda s: '%02d:%02d' % (s // 3600, s % 3600 // 60); grid = np.arange(0, sec[0] - 60, 30.)
    print('   one power law from the burst: chi2 %.1f for 1 degree of freedom, %.1f with 0.02 mag added to the errors' % (single(T0 + 8, 0)[0], single(T0 + 8, .02)[0]))
    for fl in (0, .02):
        X = np.array([single(t, fl)[0] for t in grid]); i = X.argmin(); ok = grid[X < X[i] + 3.84]; print('   start left free, %.2f mag added: %s UT, 95%% range %s to %s, slope %.2f' % (fl, hm(grid[i]), hm(ok.min()), hm(ok.max()), single(grid[i], fl)[1]))

    print('2. ARRIVAL AT MARS')
    pred, vis = mars_delay(S); pred = pred[0]; rng = np.linalg.norm(MARS - WIND) / C
    print('   demanded by the Gaia position: %.1f s after Konus-Wind; possible range +-%.0f s; visible from Odyssey: %s' % (pred, rng, bool(vis[0])))
    t, y = col('mars_odyssey_counts.csv', 'ut_s_of_day_bin_middle', 'counts'); x = t - T0 - .125
    lags = np.arange(-rng, rng, .5); best = {}
    for n, ex in tpl.items():
        q = np.array([fit(x, y, l, ex, .25, 80, 2) for l in lags]); z = q[:, 0] / q[:, 1]; far = abs(lags - pred) > 30; sd = np.nanstd(z[far]); z = np.nan_to_num(z / sd)
        i = z.argmax(); a, s = fit(x, y, pred, ex, .25, 80, 2); near = z > np.sqrt(z[i] ** 2 - 1); near &= abs(lags - lags[i]) < 8
        print('   %-10s at the demanded time %.1f sigma, %.3f +- %.3f Mars counts per Konus count (%.0f Konus counts); highest peak %.1f sigma at %.1f s (1 sigma %.1f to %.1f); highest elsewhere %.1f' % (n, a / s / sd, a, s * sd, ex.sum() * 2.944, z[i], lags[i], lags[near].min(), lags[near].max(), z[far].max()))
        print('   %10s scatter of the counts is %.2f of pure counting noise; in pure counting units the signal at the demanded time is %.1f sigma' % ('', sd, a / s))
        best[n] = (z, a, s * sd)
    print('   delays that cannot be tested because of a 60 s gap in the Mars Odyssey data: %.0f of %.0f s' % ((z == 0).sum() * .5, 2 * rng))

    for half, deg in ((80, 1), (52, 2), (52, 1), (40, 2), (40, 1)):   # does the choice of the background matter?
        q = np.array([fit(x, y, l, tpl['80-350 keV'], .25, half, deg) for l in lags]); z = q[:, 0] / q[:, 1]; far = abs(lags - pred) > 30; sd = np.nanstd(z[far]); a, s = fit(x, y, pred, tpl['80-350 keV'], .25, half, deg)
        print('   background of degree %d over %d s either side: at the demanded time %.1f sigma, highest within 8 s of it %.1f, highest elsewhere %.1f' % (deg, half, a / s / sd, np.nanmax(z[abs(lags - pred) < 8]) / sd, np.nanmax(z[far]) / sd))

    print('3. STRENGTH AT MARS: bursts of known position')
    r = [r for r in csv.DictReader(open('control_bursts.csv')) if r['visible_from_odyssey'] == 'yes']; a = np.array([float(q['mars_counts_per_konus_count']) for q in r]); w = np.array([float(q['error']) for q in r]) ** -2.
    mean = (a * w).sum() / w.sum(); print('   mean of %d: %.3f +- %.3f, chi2 %.1f for %d' % (len(a), mean, w.sum() ** -.5, (w * (a - mean) ** 2).sum(), len(a) - 1))

    print('   sigma of each: ' + ', '.join('%.1f' % (x * y ** .5) for x, y in zip(a, w)) + '; hidden behind Mars: ' + ', '.join('%.1f' % (float(q['mars_counts_per_konus_count']) / float(q['error'])) for q in csv.DictReader(open('control_bursts.csv')) if q['visible_from_odyssey'] == 'no'))
    c = [r for r in csv.DictReader(open('chance_pairs.csv')) if r['status'] == 'tested']; s = [float(r['sigma_at_demanded_delay']) for r in c]
    print('   other pairs of a Gaia flash and an earlier burst: %d pairs, %d flashes, %.1f to %.1f sigma at the demanded delay' % (len(c), len({r['gaia_source_id'] for r in c}), min(s), max(s)))

    print('4. INTEGRAL AND SWIFT')
    for n, f, k, width, half, deg, p in (('INTEGRAL', 'integral_counts.csv', ['counts_per_s'], 1, 80, 2, v('integral')), ('Swift 50-350 keV', 'swift_counts.csv', ['50_100_keV', '100_350_keV'], 1.6, 90, 2, v('swift')), ('Swift 15-50 keV', 'swift_counts.csv', ['15_25_keV', '25_50_keV'], 1.6, 90, 2, v('swift'))):
        xx, *c = col(f, 's_from_T0_bin_start', *k); yy = sum(c); d = -((p - WIND) @ S) / C; L = np.arange(xx[0] + 85, xx[-1] - 110, 1.); q = np.array([fit(xx, yy, l, tpl['80-350 keV'], width, half, deg) for l in L]); z = q[:, 0] / q[:, 1]; sd = np.nanstd(z[abs(L - d) > 35]); a, s = fit(xx, yy, d, tpl['80-350 keV'], width, half, deg)
        print('   %-17s demanded delay %.1f s: %.1f sigma there' % (n, d, a / s / sd))

    print('5. SKY')
    n = 400000; i = np.arange(n) + .5; zz = 1 - 2 * i / n; ph = np.pi * (1 + 5 ** .5) * i; V = np.c_[np.sqrt(1 - zz ** 2) * np.cos(ph), np.sqrt(1 - zz ** 2) * np.sin(ph), zz]
    def allowed(V):
        limb = lambda p, R: np.degrees(np.arccos(np.clip(-(V @ p) / np.linalg.norm(p), -1, 1))) - np.degrees(np.arcsin(R / np.linalg.norm(p)))
        pole = np.array([0, -np.sin(np.radians(23.4393)), np.cos(np.radians(23.4393))])
        return dict(fermi=limb(v('fermi'), 6400) < 0, swift=(limb(v('swift'), 6400) > 0) & (V @ unit(*G['swift_pointing_ra_dec']) < .5), konus=V @ pole > 0)
    q, qs = allowed(V), allowed(S[None]); print('   Gaia place: behind the Earth for Fermi %s, seen by Swift outside its field %s, on the side of Konus detector S2 %s; share of sky %.2f, %.2f, %.2f' % (*[bool(qs[k][0]) for k in qs], *[q[k].mean() for k in q]))
    a, vis = mars_delay(V); z, amp, err = best['80-350 keV']; fits = np.array([fit(x, y, l, tpl['80-350 keV'], .25, 80, 2) for l in lags]); sd = err / fit(x, y, pred, tpl['80-350 keV'], .25, 80, 2)[1]; A, s = np.nan_to_num(fits[:, 0]), np.nan_to_num(fits[:, 1] * sd, nan=1e9)   # no data: no information
    m0, s0 = .09, .035; lr = np.sqrt(s ** 2 / (s ** 2 + s0 ** 2)) * np.exp(.5 * A ** 2 / s ** 2 - .5 * (A - m0) ** 2 / (s ** 2 + s0 ** 2)); g = np.exp(-.5 * (np.arange(-8, 9) * .5) ** 2); lr = np.convolve(lr, g / g.sum(), 'same')   # strength as in the control bursts, 1 s timing error
    like = lambda a, vis, q: np.where(vis, np.interp(a, lags, lr), 1.) * np.where(q['fermi'], 1, .02) * np.where(q['swift'], 1, .05) * np.where(q['konus'], 1, .05)
    P = like(a, vis, q); p0 = like(*mars_delay(S), qs)[0]; share = (P >= p0).mean(); o = np.sort(P)[::-1]; cs = np.cumsum(o) / o.sum(); sq = 41252.96 / n
    print('   share of the sky that fits as well as the Gaia place: %.5f = %.0f sq deg; 50%% and 90%% areas %.0f and %.0f sq deg' % (share, share * 41252.96, np.searchsorted(cs, .5) * sq, np.searchsorted(cs, .9) * sq))
    for half, deg in ((80, 1), (52, 2), (40, 2)):
        f = np.array([fit(x, y, l, tpl['80-350 keV'], .25, half, deg) for l in lags]); z = f[:, 0] / f[:, 1]; A, s = np.nan_to_num(f[:, 0]), np.nan_to_num(f[:, 1] * np.nanstd(z[abs(lags - pred) > 30]), nan=1e9)
        lr = np.sqrt(s ** 2 / (s ** 2 + s0 ** 2)) * np.exp(.5 * A ** 2 / s ** 2 - .5 * (A - m0) ** 2 / (s ** 2 + s0 ** 2)); lr = np.convolve(lr, g / g.sum(), 'same')   # `like` reads the new lr
        print('   the same with a background of degree %d over %d s either side: %.5f' % (deg, half, (like(a, vis, q) >= like(*mars_delay(S), qs)[0]).mean()))
    rate = 162 / 120; gap = 4.23; p1 = 1 - np.exp(-rate * gap / 24)
    print('6. CHANCE\n   Konus events that are not solar flares, +-60 days: %.2f a day; one in the %.1f h between the last empty Gaia pass and the first detection: %.2f\n   times the sky share: 1 in %.0f for this pair, 1 in %.0f for the four fades checked' % (rate, gap, p1, 1 / (p1 * share), 1 / (4 * p1 * share)))
    for n, sh in (('first', .0005), ('critic', .00035)): print('   with the sky share of the %s calculation in README.md, %.5f: 1 in %.0f and 1 in %.0f' % (n, sh, 1 / (p1 * sh), 1 / (4 * p1 * sh)))

    print('7. ANOTHER FLARE? ATLAS difference images at the place')
    q = list(csv.DictReader(open('atlas_exposures.csv'))); mj, f, s, chi = (np.array([float(r[k]) for r in q]) for k in ('mjd', 'flux_uJy', 'error_uJy', 'chi2_per_pixel')); ok = (s > 0) & (chi < 3); night = np.floor(mj)
    print('   %d exposures, %d used (error given, chi2 per pixel below 3), %d nights, MJD %.0f to %.0f; none between MJD %.0f and %.0f' % (len(mj), ok.sum(), len(np.unique(night[ok])), mj.min(), mj.max(), night[night < 58519].max(), night[night > 58519].min()))
    for a, b in zip(mj[(night == 58474)], f[(night == 58474)]): print('   night of the one wild exposure: MJD %.6f, %6.0f microjansky' % (a, b))
    mj, f, s, night = mj[ok], f[ok], s[ok], night[ok]; un = np.unique(night); w = s ** -2.; F = np.array([(f * w)[night == k].sum() / w[night == k].sum() for k in un]); E = np.array([w[night == k].sum() ** -.5 for k in un]); z = F / E; sc = 1.4826 * np.median(abs(z - np.median(z))); lim = 23.9 - 2.5 * np.log10(5 * E * sc)
    print('   scatter of the nightly means is %.2f of the listed errors (used below); highest night %.1f sigma, lowest %.1f; nights with two exposures above 3 sigma: %d' % (sc, z.max() / sc, z.min() / sc, sum(((f / s / sc > 3) & (night == k)).sum() > 1 for k in un)))
    print('   5 sigma depth of a night: median %.1f, deeper than 19.0 on %d nights, than 19.5 on %d' % (np.median(lim), (lim > 19).sum(), (lim > 19.5).sum()))
    step = 1 / 30; seen = 0   # the same light again, seen only from 1.07 to 7.07 h after its start; AB = G + 0.11
    for k in un:
        c = night == k; st = np.arange(mj[c].min() * 24 - h[2], mj[c].max() * 24 - h[0] + step, step); age = mj[c] * 24 - st[:, None]
        mag = np.interp(np.log10(np.clip(age, .01, None)), np.log10(h), m) + .11; fx = np.where((age >= h[0]) & (age <= h[2]), 10 ** (-.4 * (mag - 23.9)), 0); seen += (np.sqrt(((fx / s[c] / sc) ** 2).sum(1)) > 5).sum() * step
    print('   the same light again would pass 5 sigma if it began in %.0f days out of %.0f' % (seen / 24, mj.max() - mj.min()))
