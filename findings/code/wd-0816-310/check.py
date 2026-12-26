"""Rebuilds the numbers of the page from the tables in this folder. Run: uv run --with numpy python check.py   (about a minute)
Phase 0 is always the faintest point of one sine wave fitted to Gaia G. All times are MJD, TDB, solar-system barycentre."""
import csv
import numpy as np

rng = np.random.default_rng(816)
rows = lambda f: list(csv.DictReader(open(f)))
num = lambda R, c: np.array([float(r[c]) if r[c] else np.nan for r in R])
mad = lambda v: 1.4826*np.median(np.abs(v - np.median(v)))
S0 = 57907.  # reference day


def design(t, P, h=1):
    a = 2*np.pi*(np.asarray(t) - S0)/P
    return np.stack([np.ones_like(a)] + [f(i*a) for i in range(1, h + 1) for f in (np.cos, np.sin)], 1)


def fit(t, y, e, P, h=1):
    A = design(t, P, h)/e[:, None]; c = np.linalg.lstsq(A, y/e, rcond=None)[0]
    return ((y/e - A@c)**2).sum(), c


height = lambda c: np.hypot(c[1], c[2])
top = lambda c: np.arctan2(c[2], c[1])/2/np.pi % 1       # phase of the largest value, counted from S0


def band(name):                                            # Gaia magnitudes relative to the median, 5-sigma clip
    R = rows('gaia.csv'); t, f = num(R, 'mjd_tdb'), num(R, name + '_flux'); k = np.isfinite(f); t, y = t[k], -2.5*np.log10(f[k]/np.median(f[k])); k = np.abs(y - np.median(y)) < 5*mad(y)
    return t[k], y[k]


G = band('g'); one = lambda y: np.ones(len(y))
near = np.arange(8.880, 8.926, 1e-4)


def best(t, y, h, w):                                      # best period near 8.9 d, each measurement counted w times
    A = np.stack([design(t, p, h) for p in near]); out = []
    for q in np.atleast_2d(w):
        b = np.einsum('pti,t->pi', A, q*y); c = np.linalg.solve(np.einsum('pti,t,ptj->pij', A, q, A), b[..., None])[..., 0]; out.append(near[(b*c).sum(1).argmax()])
    return np.array(out)


def power(t, Y, f):                                        # share of the variance taken by one sine, for many columns of Y at once
    Y = Y - Y.mean(0); a = 2*np.pi*np.outer(f, t - S0); c, s = np.cos(a), np.sin(a); c -= c.mean(1)[:, None]; s -= s.mean(1)[:, None]
    cc, ss, cs = (c*c).sum(1)[:, None], (s*s).sum(1)[:, None], (c*s).sum(1)[:, None]; u, v = c@Y, s@Y
    return (ss*u**2 + cc*v**2 - 2*cs*u*v)/(cc*ss - cs**2)/(Y**2).sum(0)


def spectra():
    R = rows('published_field.csv'); return [num(R, c) for c in ('mjd_tdb', 'field_kG', 'field_error', 'iron_lines_A', 'iron_lines_error')]


T, B, eB, W, eW = spectra()


def scan(t, y, e, P):                                      # chi-square of one sine for an array of periods
    a = 2*np.pi*np.outer(1/P, t - S0); q, _ = np.linalg.qr(np.stack([np.ones_like(a), np.cos(a), np.sin(a)], 2)/e[:, None]); z = y/e
    return (z@z) - (np.einsum('pti,t->pi', q, z)**2).sum(1)


many = lambda P: np.array([scan(T, B, eB, P), scan(T, W, eW, P)])   # field and lines


def capped(P, cap):                                        # chi-square of the field if its wave may not pass +-cap kG (grid of mean, half-height, phase)
    c = np.cos(2*np.pi*((T - S0)/P)[:, None] - 2*np.pi*np.arange(0, 1, 1/360)); low = np.inf
    for a in np.arange(-cap, cap + .1, .5): low = min(low, ((((B[:, None] - a - np.arange(0, cap - abs(a) + .01, .5)[:, None, None]*c))/eB[:, None])**2).sum(1).min())
    return low


def asas():                                                # ASAS-SN g: a curve of second order is taken out for each camera and season, together with the wave
    R = rows('asassn_g.csv'); t, g = num(R, 'mjd_tdb'), num(R, 'season').astype(int); f = num(R, 'flux_mJy'); y = -1.086*(f/np.median(f) - 1); B = []
    for q in np.unique(g): k = g == q; x = np.where(k, (t - t[k].mean())/100, 0.); B += [k*1., x, x**2]
    B = np.stack(B, 1); k = np.ones(len(t), bool); w = np.ones(len(t))
    for _ in range(10): r = y - B@np.linalg.lstsq(B[k]*w[k, None], y[k]*w[k], rcond=None)[0]; w = 1/np.array([mad(r[(g == q) & k]) for q in range(g.max() + 1)])[g]; k = np.abs(r*w) < 4
    t, y, w, g, B = t[k], y[k], w[k], g[k], B[k]; Q = np.linalg.qr(B*w[:, None])[0]; z = y*w; return t, y, w, Q, z - Q@(Q.T@z), g


def main():
    t, y = G; visit = np.cumsum(np.r_[0, np.diff(t) > .5]); n = visit.max() + 1
    print('== 1. Gaia G, blind search 1 to 400 days'); print(len(t), 'transits in', n, 'visits, scatter %.4f mag' % y.std())
    f = np.arange(1/400, 1, 1/(1900*25)); vm = np.array([y[visit == v].mean() for v in range(n)]); rest = y - vm[visit]
    Y = np.stack([y] + [vm[rng.permutation(n)][visit] + rest for _ in range(200)], 1); p = power(t, Y, f); i = p[:, 0].argmax(); far = np.abs(f - f[i]) > .002; j = np.where(far)[0][p[far, 0].argmax()]
    print('best period %.3f d, share of variance explained %.2f; next best %.3f d, %.2f; highest of 200 shuffles of whole visits %.2f' % (1/f[i], p[i, 0], 1/f[j], p[j, 0], p[:, 1:].max()))
    for nm, k in (('first half', slice(0, len(t)//2)), ('second half', slice(len(t)//2, None))):
        q = power(t[k], y[k][:, None], f)[:, 0]; print('  %s alone: %.3f d (%.2f)' % (nm, 1/f[q.argmax()], q.max()))
    P = {}; 
    for h in (1, 2):
        b = best(t, y, h, np.array([np.bincount(rng.integers(0, n, n), minlength=n)[visit] for _ in range(200)])); P[h] = best(t, y, h, one(y))[0]; print('period, %d wave(s): %.4f +- %.4f d' % (h, P[h], np.std(b)))
    P0 = P[2]; c = fit(t, y, one(y), P0)[1]; zero = top(c); Tmin = S0 + zero*P0; print('light minimum (one wave): MJD %.2f' % Tmin)
    ph = lambda c: (top(c) - zero) % 1
    m = design(np.linspace(Tmin, Tmin + P0, 2000), P0, 2)@fit(t, y, one(y), P0, 2)[1]; print('  two-wave curve: from %.4f mag brighter to %.4f mag fainter than the median, full range %.3f; scatter around one wave %.4f mag' % (-m.min(), m.max(), np.ptp(m), (y - design(t, P0)@c).std()))
    for nm in ('g', 'bp', 'rp'):
        a, b = band(nm); x, c = fit(a, b, one(b), P0); s = np.sqrt(x/(len(a) - 3)); print('  %-2s half-height %.4f +- %.4f mag, faintest at phase %.2f' % (nm.upper(), height(c), s*np.sqrt(2/len(a)), ph(c)))

    print('\n== 2. Published field and iron lines (7 spectra) on that period, published errors')
    print('phases', (((T - Tmin)/P0) % 1).round(2))
    for q in (P0, 8.9022): m = many(np.array([q]))[:, 0]; print('  at %.4f d: field %.1f, lines %.1f (4 degrees of freedom each)' % (q, *m))
    print('  constant: field %.0f, lines %.0f (6 each)' % tuple((((v - np.average(v, weights=1/e**2))/e)**2).sum() for v, e in ((B, eB), (W, eW))))
    for nm, v, e in (('field', B, eB), ('lines', W, eW)):
        c = fit(T, v, e, P0)[1]; print('  %s: mean %.1f, half-height %.1f, largest at phase %.2f' % (nm, c[0], height(c), ph(c)))
    x0 = [many(np.array([q])).sum() for q in (P0, 8.9022)]
    g = 1/np.arange(1/20, 1/2, 4e-7); s = np.concatenate([many(z).sum(0) for z in np.array_split(g, 150)]); k = g < 16
    for nm, q in (('period', g**2), ('frequency', g**0)): print('  trial periods 2 to 16 d taken evenly in %s: %.3f to %.3f percent fit as well' % (nm, *sorted(100*(q*k*(s <= x)).sum()/(q*k).sum() for x in x0)))
    for nm, lim in (('that fit as well', max(x0)), ('that fit at the 95 percent limit (chi-square 15.5 for 8)', 15.5)): ok = np.where(s <= lim)[0]; w = np.split(ok, np.where(np.diff(ok) > 1)[0] + 1); print('  windows between 2 and 20 d %s: %d:' % (nm, len(w)), ', '.join('%.2f' % g[k].mean() for k in w), 'd')
    print('  best of all: %.2f d, chi-square %.1f' % (g[s.argmin()], s.min()))
    B2, e2 = np.r_[-20.8, 19., B[2:]], np.r_[2., 5., eB[2:]]; x, c = fit(T, B2, e2, P0); print('  field with the 2019 paper\'s values for the first two spectra: chi-square %.1f; its 19 +- 5 kG of 2019-04-19 lies %.1f sigma from the curve' % (x, abs(19 - (design(T, P0)@c)[1])/5))
    print('  period of the 2024 paper, 10.89426 d: field %.1f, lines %.1f' % tuple(many(np.array([10.89426]))[:, 0]), '; share of Gaia variance there %.2f' % power(t, y[:, None], np.array([1/10.89426]))[0, 0])

    print('\n== 3. Half and twice the period')
    for nm, k, l in (('half, 4.45 d', .5, .5), ('twice, 17.8 d, lines strongest once per turn (metals at one pole)', 2, 2), ('twice, 17.8 d, lines strongest twice per turn (metals at both poles)', 2, 1)):
        z = np.linspace(P0 - 3*.0006, P0 + 3*.0006, 121); f, w = scan(T, B, eB, k*z), scan(T, W, eW, l*z); i = (f + w).argmin(); c = fit(T, B, eB, k*z[i])[1]
        print('  %s: %.4f d, field %.1f, lines %.1f (4 each); field from %+.0f to %+.0f kG' % (nm, k*z[i], f[i], w[i], c[0] - height(c), c[0] + height(c)))
    for cap in (36, 45, 50, 55, 60): print('    the last one with the field held within +-%d kG: field and lines together %.0f; the same at 8.90 d: %.0f' % (cap, *[min(capped(k*z, cap) + scan(T, W, eW, np.array([z]))[0] for z in np.linspace(P0 - 3*.0006, P0 + 3*.0006, 25)) for k in (2, 1)]))
    A = np.c_[design(t, P0, 2), design(t, 2*P0)[:, 1:], design(t, 2*P0/3)[:, 1:]]; cyc = np.floor((t - Tmin)/P0 + .5).astype(int); off = (t - Tmin)/P0 - cyc
    def uneven(k): c = np.linalg.lstsq(A[k], y[k], rcond=None)[0]; z = lambda s: np.r_[design([s], P0, 2)[0], design([s], 2*P0)[0, 1:], design([s], 2*P0/3)[0, 1:]]@c; return 1e3*(z(Tmin) - z(Tmin + P0))
    b = [uneven(np.concatenate([np.where(visit == v)[0] for v in rng.integers(0, n, n)])) for _ in range(500)]; print('  light minima of even and odd cycles differ by %.1f +- %.1f mmag (%d and %d transits within 0.15 of minimum)' % (uneven(np.arange(len(t))), np.std(b), ((np.abs(off) < .15) & (cyc % 2 == 0)).sum(), ((np.abs(off) < .15) & (cyc % 2 == 1)).sum()))
    print('  spectra near light minimum fall in cycles', ((T[np.array([1, 2, 3, 4])] - Tmin)/P0).round(2))

    print('\n== 4. Gaia spectra of each visit, summed in bands, one sine at %.4f d' % P0)
    print('  tied: each spectrum scaled to the BP or RP photometry of the same pass (used on the page); raw: as they come')
    R = rows('gaia_spectra_bands.csv'); out = []
    for key in dict.fromkeys((r['instrument'], r['from_nm'], r['to_nm']) for r in R):
        r = [x for x in R if (x['instrument'], x['from_nm'], x['to_nm']) == key and x['outlier_visit'] == '0']; raw = -2.5*np.log10(num(r, 'relative_flux')); k = np.abs(raw - np.median(raw)) < 5*mad(raw); x, c = fit(num(r, 'mjd_tdb')[k], raw[k], one(raw[k]), P0); old = (height(c), np.sqrt(x/(k.sum() - 3)*2/k.sum()))
        r = [q for q in r if q['tied_flux']]; a, v = num(r, 'mjd_tdb'), -2.5*np.log10(num(r, 'tied_flux')); k = np.abs(v - np.median(v)) < 5*mad(v); a, v = a[k], v[k]
        x, c = fit(a, v, one(v), P0); s = np.sqrt(x/(len(a) - 3)*2/len(a)); sh = [height(fit(a, rng.permutation(v), one(v), P0)[1]) for _ in range(500)]; out.append((float(key[1]), float(key[2]), height(c), s)); print('  %4s to %4s nm: tied %.3f +- %.3f mag, faintest at phase %.2f; 95 percent of shuffles below %.3f; raw %.3f +- %.3f' % (key[1], key[2], height(c), s, ph(c), np.quantile(sh, .95), *old))

    print('\n== 5. SkyMapper single images, star minus neighbour 15 arcsec away, one sine at %.4f d' % P0)
    R = [r for r in rows('skymapper.csv') if int(r['flags']) < 4 and int(r['neighbour_flags']) < 4]; sky = {}
    for fl in 'uvgriz':
        r = [x for x in R if x['filter'] == fl]; a = num(r, 'mjd_tdb'); m, e, mn, en = (num(r, c) for c in ('mag', 'error', 'neighbour_mag', 'neighbour_error')); night = np.floor(a); N = np.unique(night)
        def bins(v, e): e = np.hypot(e, .01); return np.array([(np.average(v[night == q], weights=1/e[night == q]**2), (1/e[night == q]**2).sum()**-.5) for q in N]).T
        tn = np.array([a[night == q].mean() for q in N]); d, ed = bins(m - mn, np.hypot(e, en)); flat = lambda v, e: (((v - np.average(v, weights=1/e**2))/e)**2).sum(); x, c = fit(tn, d, ed, P0); C = np.linalg.inv((design(tn, P0)/ed[:, None]).T@(design(tn, P0)/ed[:, None])); u = np.r_[0, c[1:]/height(c)]
        s, es = bins(m, e); v, ev = bins(mn, en); sky[fl] = (height(c), np.sqrt(u@C@u)); F = 1/np.arange(1/14, 1/2, 2e-5); sh = np.mean(scan(tn, d, ed, F) <= x)
        print('  %s: %d images, %d nights; chi2 flat %.1f, wave %.1f; half-height %.3f +- %.3f, faintest at phase %.2f; nightly range star %.2f, neighbour %.2f (chi2 flat %.1f)%s' % (fl, len(a), len(N), flat(d, ed), x, *sky[fl], ph(c), np.ptp(s), np.ptp(v), flat(v, ev), '; other periods as good %.1f percent' % (100*sh) if fl in 'uv' else ''))
        if fl == 'u': print('      nights at phase', (((tn - Tmin)/P0) % 1).round(2), 'star', s.round(2), 'neighbour', v.round(2))
    print('\n== 6. ASAS-SN g, 2018 to 2026 (blended with its neighbours, which dilutes the wave)')
    A = asas(); t2, y2, w, Q, z, g = A; proj = lambda D: D - Q@(Q.T@D); dsg = lambda p, h=1: proj(design(t2, p, h)[:, 1:]*w[:, None])
    def wave(p, h=1): D = dsg(p, h); C = np.linalg.inv(D.T@D); c = C@(D.T@z); return c, C, c@(D.T@z)
    print('%d camera-nights, %d groups of one camera and season, chi-square %.0f for %d' % (len(t2), len(set(g)), z@z, len(t2) - Q.shape[1])); infl = np.sqrt((z@z)/(len(t2) - Q.shape[1]))
    f = np.arange(1/40, 1/2, 1/(3000*8)); r = z/w; Z = np.stack([z] + [np.concatenate([rng.permutation(r[g == q]) for q in np.unique(g)])*w for _ in range(100)], 1); Z -= Q@(Q.T@Z); gain = []
    for q in np.array_split(f, 200):
        a = 2*np.pi*np.outer(t2 - S0, q); c, s = proj(np.cos(a)*w[:, None]), proj(np.sin(a)*w[:, None]); cc, ss, cs = (c*c).sum(0)[:, None], (s*s).sum(0)[:, None], (c*s).sum(0)[:, None]; u, v = c.T@Z, s.T@Z; gain.append((ss*u**2 + cc*v**2 - 2*cs*u*v)/(cc*ss - cs**2))
    gain = np.concatenate(gain); i = gain[:, 0].argmax(); far = np.abs(f - f[i]) > 6e-4; j = np.where(far)[0][gain[far, 0].argmax()]
    print('blind search 2 to 40 days: best %.3f d, chi-square gain %.0f; next %.3f d, %.0f; highest of 100 shuffles of the nights %.0f' % (1/f[i], gain[i, 0], 1/f[j], gain[j, 0], gain[:, 1:].max()))
    c, C, x = wave(P0); print('at %.4f d: half-height %.1f +- %.1f mmag, faintest at phase %.2f +- %.2f of the Gaia clock' % (P0, 1e3*height(np.r_[0, c]), 1e3*infl*np.sqrt(np.trace(C)/2), ph(np.r_[0, c]), infl*np.sqrt(np.trace(C)/2)/height(np.r_[0, c])/2/np.pi))
    night = np.unique(np.floor(t2), return_inverse=True)[1]; grid = np.arange(8.88, 8.93, 2e-4); D = [dsg(p) for p in grid]
    def peak(n): return grid[np.argmax([(lambda b: b@np.linalg.solve((d*n[:, None]).T@d, b))(d.T@(n*z)) for d in D])]
    b = [peak(np.bincount(rng.integers(0, night.max() + 1, night.max() + 1), minlength=night.max() + 1)[night]) for _ in range(100)]; print('period from ASAS-SN alone, 1 wave: %.4f +- %.4f d' % (peak(np.ones(len(t2))), np.std(b)))
    for q, l in ((2*P0, '17.8 d'), (P0/2, '4.45 d')): c, C, x = wave(q); print('  wave at %s: %.1f +- %.1f mmag' % (l, 1e3*height(np.r_[0, c]), 1e3*infl*np.sqrt(np.trace(C)/2)))
    D = proj(np.c_[design(t2, P0, 2)[:, 1:], design(t2, 2*P0)[:, 1:], design(t2, 2*P0/3)[:, 1:]]*w[:, None]); C = np.linalg.inv(D.T@D); c = C@(D.T@z); at = lambda s: np.r_[design([s], P0, 2)[0, 1:], design([s], 2*P0)[0, 1:], design([s], 2*P0/3)[0, 1:]]; v = at(Tmin) - at(Tmin + P0); print('  light minima of even and odd cycles differ by %.1f +- %.1f mmag' % (1e3*v@c, 1e3*infl*np.sqrt(v@C@v)))
    R = rows('asassn_comparison.csv')[1:]; print('  %d comparison stars 50 to 230 arcsec away: dimming at the Gaia phase from %.1f to %.1f mmag; largest half-height at any phase %.1f, largest chi-square gain %.0f' % (len(R), num(R, 'dimming_at_gaia_phase_mmag').min(), num(R, 'dimming_at_gaia_phase_mmag').max(), num(R, 'half_height_any_phase_mmag').max(), num(R, 'chi2_gain').max()))
    return P0, Tmin, out, sky, A


if __name__ == '__main__': main()
