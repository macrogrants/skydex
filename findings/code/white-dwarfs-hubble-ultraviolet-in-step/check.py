"""Rebuilds every number of the entry from the CSV files. Usage: uv run --with numpy python check.py   (under a minute)
1. Optical clock: one frequency for all bands, from the sum of n*log(chi-square); each band has its own level, size and phase; the clock's maximum is their weighted mean.
2. Hubble: level(s) times (1 + A cos + B sin) at that fixed clock. Errors are scaled up where chi-square exceeds the degrees of freedom.
3. Shape: the same fits with a second wave at twice the spin rate; place and depth of the minimum, errors from 4,000 random draws.
4. One spot, cooler or hotter than the rest of a hydrogen atmosphere, against the sizes found (Koester models, log g 8.25; no darkening towards the star's edge)."""
import csv, json, sys
import numpy as np
TAU = 2*np.pi; N = {}

def table(path):
    return list(csv.DictReader(open(path)))

def lsq(y, e, X):
    A = X/e[:, None]; q = np.linalg.lstsq(A, y/e, rcond=None)[0]; return q, np.linalg.inv(A.T@A), (((y-X@q)/e)**2).sum()

def wave(q, C):
    """size and phase of c*cos + s*sin with their errors, from the full covariance"""
    c, s = q[-2:]; V = C[-2:, -2:]; a = np.hypot(c, s); u = np.array([c, s])/a; v = np.array([-s, c])/a
    return a, np.sqrt(u@V@u), np.arctan2(s, c)/TAU, np.sqrt(v@V@v)/a/TAU

def optical(path, period, tref):
    D = {}
    for r in table(path): D.setdefault(r['band'], []).append([float(r[k]) for k in ('mjd_tdb', 'mag_minus_median', 'error')])
    for b in D:
        t, m, e = np.array(D[b]).T; k = abs(m) < max(.12, 4*1.48*np.median(abs(m))); D[b] = t[k]-tref, 10**(-.4*m[k]), np.hypot(e[k], .005)*10**(-.4*m[k])/1.0857
    def one(f, b):
        t, y, e = D[b]; p = TAU*((f*t) % 1); return lsq(y, e, np.column_stack([np.ones(len(t)), np.cos(p), np.sin(p)]))
    score = lambda f: sum(len(D[b][0])*np.log(one(f, b)[2]) for b in D)
    F = 86400/period+np.arange(-3e-4, 3e-4, 1e-6); L = np.array([score(f) for f in F]); f = F[L.argmin()]; F = f+np.arange(-1.5e-5, 1.5e-5, 1e-7); L = np.array([score(x) for x in F]); f = F[L.argmin()]; ef = np.ptp(F[L < L.min()+1])/2
    out, z, w, tm = {}, 0, 0, 0
    for b in D:
        q, C, c = one(f, b); a, er, ph, s = wave(q, C*max(1, c/(len(D[b][0])-3)))
        out[b] = dict(points=len(D[b][0]), percent=100*a/q[0], error=100*er/q[0], phase=ph % 1, phase_error=s); z += np.exp(1j*TAU*ph)/s**2; w += 1/s**2; tm += D[b][0].mean()/s**2
    return dict(f=f, ef=ef, phase=np.angle(z)/TAU % 1, ephase=w**-.5, tmean=tm/w, tref=tref, bands=out)

def clock_text(name, c, t_hst):
    err = np.hypot(c['ephase'], c['ef']*abs(t_hst-c['tref']-c['tmean'])); print(f"{name}: optical period {86400/c['f']:.4f} +- {86400/c['f']**2*c['ef']:.4f} s; maximum at MJD(TDB) {c['tref']+c['phase']/c['f']:.5f}; clock error at the Hubble date {err:.3f} cycle")
    for b, v in c['bands'].items(): print(f"   {b:3s} {v['points']:4d} points, semi-amplitude {v['percent']:.2f} +- {v['error']:.2f} %, maximum {((v['phase']-c['phase']+.5) % 1)-.5:+.3f} +- {v['phase_error']:.3f}")
    return err

def fit(t, y, e, group, c, f=None, drift=None, fixed=None, slopes=False):
    """group: which steps share one level. fixed: phase of maximum held at this value (size may only be positive). slopes: a straight drift of its own for each group"""
    m = np.zeros(len(y))
    for g in set(group): m[group == g] = y[group == g].mean()
    p = TAU*(((c['f'] if f is None else f)*(t-c['tref'])-c['phase']) % 1); B = [(group == g)*m for g in sorted(set(group))]
    if drift is not None: B += [m*(drift-drift.mean()), m*(drift-drift.mean())**2]
    if slopes: B += [(group == g)*m*(t-t[group == g].mean())*30 for g in sorted(set(group))]
    if fixed is not None:
        w = m*np.cos(p-TAU*fixed); q, C, x = lsq(y, e, np.column_stack(B+[w])); return (x if q[-1] > 0 else lsq(y, e, np.column_stack(B))[2]), 100*q[-1]
    q, C, x = lsq(y, e, np.column_stack(B+[m*np.cos(p), m*np.sin(p)])); n = len(y)-len(q); a, er, ph, ep = wave(q, C*max(1, x/n))
    return dict(percent=100*a, error=100*er, offset=ph, offset_error=ep, chi2=x, dof=n)

def shape(label, t, y, e, group, c):
    """wave plus a second wave at twice the spin rate. Phases count from the visible maximum of the clock"""
    m = np.zeros(len(y)); u = np.arange(0, 1, .001); W = np.array([np.cos(TAU*u), np.sin(TAU*u), np.cos(2*TAU*u), np.sin(2*TAU*u)])
    for g in set(group): m[group == g] = y[group == g].mean()
    p = TAU*((c['f']*(t-c['tref'])-c['phase']) % 1); B = [(group == g)*m for g in sorted(set(group))]; one = lsq(y, e, np.column_stack(B+[m*np.cos(p), m*np.sin(p)]))[2]
    q, C, x = lsq(y, e, np.column_stack(B+[m*np.cos(p), m*np.sin(p), m*np.cos(2*p), m*np.sin(2*p)])); n = len(y)-len(q); V = C[-4:, -4:]*max(1, x/n); a = q[-4:]/q[:-4].mean(); z = a@W; Z = np.random.default_rng(1).multivariate_normal(a, V, 4000)@W
    d = (u[Z.argmin(1)]-u[z.argmin()]+.5) % 1-.5; r = dict(coefficients=list(100*a), errors=list(100*np.sqrt(np.diag(V))), minimum=100*z.min(), minimum_error=100*Z.min(1).std(), minimum_phase=u[z.argmin()], minimum_phase_error=d.std(), maximum=100*z.max(), maximum_error=100*Z.max(1).std(), chi2_one_wave=one, chi2=x, dof=n)
    print(f"   shape, {label:27s} from {r['minimum']:+.1f} +- {r['minimum_error']:.1f} % at phase {r['minimum_phase']:.3f} +- {r['minimum_phase_error']:.3f} to {r['maximum']:+.1f} +- {r['maximum_error']:.1f} %; second wave (cos) {100*a[2]:+.2f} +- {r['errors'][2]:.2f} %; chi2 {one:.0f} with one wave, {x:.0f}/{n} with two"); return r

def visible(path, band):
    t, m, e = np.array([[float(r[k]) for k in ('mjd_tdb', 'mag_minus_median', 'error')] for r in table(path) if r['band'] == band]).T; k = abs(m) < max(.12, 4*1.48*np.median(abs(m))); return t[k], 10**(-.4*m[k]), np.hypot(e[k], .005)*10**(-.4*m[k])/1.0857, np.array(['all']*k.sum())

def region(y, e, d, temps, star, side):
    """best spot of one temperature whose visible share of the disc goes from nothing to 2a (at most the whole disc); d = spot / rest - 1"""
    a = np.arange(.0025, .5001, .0025)[:, None, None]; k = temps < star if side == 'cooler' else temps > star; m = 100*a*abs(d[k])/(1+a*d[k]); x = (((y-m)/e)**2).sum(2); i, j = np.unravel_index(x.argmin(), x.shape); ok = temps[k][(x < x.min()+1).any(0)]
    print(f"   star of {star:.0f} K, one {side} region: chi2 {x.min():.1f} for {len(y)-2}, {temps[k][j]:.0f} K ({ok.min():.0f} to {ok.max():.0f}), share of the disc 0 to {200*a[i, 0, 0]:.0f} %; model", ' '.join(f'{v:.2f}' for v in m[i, j])); return dict(chi2=x.min(), temperature=temps[k][j], low=ok.min(), high=ok.max(), largest_share_percent=200*a[i, 0, 0], model=list(m[i, j]))

def show(label, r):
    print(f"   {label:46s} {r['percent']:5.2f} +- {r['error']:.2f} %, maximum {r['offset']:+.3f} +- {r['offset_error']:.3f} cycle from the optical one, chi2 {r['chi2']:.0f}/{r['dof']}"); return r

def hubble(path, band):
    R = [r for r in table(path) if r['angstrom'] == band]; g = np.array([r['exposure'] for r in R]); v = lambda k: np.array([float(r[k]) for r in R])
    return g, v('mjd_tdb'), v('star_per_s'), v('error'), v('background_per_s'), v('seconds')

def wrong(t, y, e, group, c, frange):
    base = lsq(y, e, np.column_stack([(group == g)*1. for g in sorted(set(group))]))[2]; F = np.linspace(*frange, 3000); x = np.array([fit(t, y, e, group, c, f=f)['chi2'] for f in F]); k = abs(F/c['f']-1) > .12
    own = fit(t, y, e, group, c)['chi2']; print(f"   chi2 without a wave {base:.0f}, at the optical period {own:.0f}, best at any period more than 12% away {x[k].min():.0f} ({24/F[k][x[k].argmin()]:.2f} h), median {np.median(x[k]):.0f}"); return base, own, x[k].min()

def background(t, bg, y, scale, dt, group, c):
    r = fit(t, bg, np.sqrt(bg*scale/dt), group, c); k = 100*(bg.mean()/y.mean()); print(f"   background strip, same fold: {r['percent']*k/100:.2f} +- {r['error']*k/100:.2f} % of the star's light"); return r['percent']*k/100

def opposite(label, t, y, e, group, c, drift=None, slopes=False):
    a, b = fit(t, y, e, group, c, drift=drift, fixed=0., slopes=slopes)[0], fit(t, y, e, group, c, drift=drift, fixed=.5, slopes=slopes)[0]; print(f'   {label}: chi2 {a:.0f} if the maxima coincide, {b:.0f} if they are half a cycle apart (the size then goes to zero: no better than a star that does not vary)'); return a, b

def stis(name, optical_file, hubble_file, period, tref):
    c = optical(optical_file, period, tref); g, t, y, e, bg, dt = hubble(hubble_file, '1750-3100'); err = clock_text(name, c, t.mean()); visit = np.array([x[:6] if name == 'GD 356' else 'all' for x in g]); torb = (t-np.array([t[g == x].min() for x in g]))*1440/95.4; W = {}
    for x in sorted(set(g)): p = c['f']*(t[g == x]-c['tref'])-c['phase']; h = c['f']*dt[g == x][0]/172800; print('  ', x, f"covers optical phase {(p[0]-h) % 1:.2f} to {(p[0]-h) % 1+p[-1]-p[0]+2*h:.2f}, mean {y[g == x].mean():.1f} counts/s")
    print(' Hubble, 1,750 to 3,100 angstroms')
    W['main'] = show('one level per visit', fit(t, y, e, visit, c)); W['drift'] = show('the same, with a drift common to every orbit', fit(t, y, e, visit, c, drift=torb)); W['orbit'] = show('each orbit has its own level', fit(t, y, e, g, c)); W['orbit_drift'] = show('own level for each orbit, and a common drift', fit(t, y, e, g, c, drift=torb)); W['orbit_slope'] = show('own level and own slope for each orbit', fit(t, y, e, g, c, slopes=True))
    W['background'] = background(t, bg, y, 31/100, dt, visit, c); W['wrong'] = wrong(t, y, e, visit, c, (3., 30.)); W['opposite'] = opposite('one level per visit', t, y, e, visit, c); W['opposite_cautious'] = opposite('own levels and drift', t, y, e, g, c, torb); W['opposite_slope'] = opposite('own levels and slopes', t, y, e, g, c, slopes=True); W['bands'] = {}
    if name != 'GD 356': W['shape'] = {'ultraviolet': shape('ultraviolet', t, y, e, visit, c), 'zg': shape('visible, ZTF g', *visible(optical_file, 'zg'), c)}
    for b in ('1750-2000', '2000-2300', '2300-2600', '2600-2900', '2900-3100'): q = hubble(hubble_file, b); W['bands'][b] = show(b+' angstroms', fit(q[1], q[2], q[3], visit, c))
    N[name] = dict(clock=c, clock_error=err, hubble=W); return c, t, W

if __name__ == '__main__':
    c, t, W = stis('WDJ0412+7549', 'optical_wdj0412.csv', 'hubble_wdj0412.csv', 8240.8, 58500.)
    tess = ((c['f']*(59368.75658+np.round((t.mean()-59368.75658)/.095379756)*.095379756-c['tref'])-c['phase']+.5) % 1)-.5; print(f'   published TESS clock (Elms et al. 2023) minus ours at the Hubble date: {tess:+.3f} cycle')
    r = W['orbit_drift']; print(f"   the fit with own levels and a common drift puts the ultraviolet maximum {r['offset']:+.3f} +- {np.hypot(r['offset_error'], N['WDJ0412+7549']['clock_error']):.3f} cycle after the visible one, clock error included")
    # one region of another temperature, on a star of 8,546 K (Elms et al. 2023: 8,546 +- 87 K); also 1 and 2 sigma hotter
    M = np.genfromtxt('model_bands.csv', delimiter=',', names=True); names = M.dtype.names[1:]; T = M['temperature_k']; L = {n: np.log(M[n]) for n in names}; temps = np.arange(6000., 9001, 10); S = {}
    y, e = (np.array([v[k] for v in W['bands'].values()]+[c['bands'][b][k] for b in ('zg', 'zr')]) for k in ('percent', 'error')); print('   measured sizes', ' '.join(f'{v:.2f}' for v in y), '+-', ' '.join(f'{v:.2f}' for v in e))
    for star in (8546., 8633., 8720.): d = np.array([np.exp(np.interp(temps, T, L[n])-np.interp(star, T, L[n]))-1 for n in names]).T; S[f'{star:.0f}'] = {side: region(y, e, d, temps, star, side) for side in ('cooler', 'hotter')}
    N['WDJ0412+7549']['region'] = S
    # was the star fully in the slit? The archive's own fluxes against a hydrogen model of 8,546 K scaled to ZTF g = 15.91 (AB)
    A = np.genfromtxt('archive_fluxes.csv', delimiter=','); F = A[1:, 1:]; g0 = 10**(-.4*(15.912+48.6))*2.998e18/4746**2; mod = np.array([np.exp(np.interp(8546, T, L[n])-np.interp(8546, T, L['g'])) for n in names[:5]])*g0
    print('   archive flux / model, bands from short to long, by exposure:', '; '.join(' '.join(f'{v:.2f}' for v in row/mod) for row in F), '| mean', ' '.join(f'{v:.2f}' for v in F.mean(0)/mod)); N['WDJ0412+7549']['archive_over_model'] = list(F.mean(0)/mod)
    print(); c = optical('optical_j1529.csv', 2288.7943, 57950.); g, t, y, e, bg, dt = hubble('hubble_j1529.csv', 'stripe B'); err = clock_text('SDSS J1529+2928', c, t.mean()); W = {}
    print(' Hubble, about 2,455 to 2,899 angstroms, 2017-07-13'); W['main'] = show('each exposure has its own level', fit(t, y, e, g, c)); W['background'] = background(t, bg, y, 13/34, dt, g, c); W['wrong'] = wrong(t, y, e, g, c, (5., 110.)); W['opposite'] = opposite('each exposure has its own level', t, y, e, g, c)
    for b in ('G', 'zg'): r = W['main']['percent']/c['bands'][b]['percent']; er = r*np.hypot(W['main']['error']/W['main']['percent'], c['bands'][b]['error']/c['bands'][b]['percent']); W['ratio_'+b] = [r, er]; print(f"   ultraviolet size / {b} size: {r:.2f} +- {er:.2f}")
    W['shape'] = {'ultraviolet': shape('ultraviolet', t, y, e, g, c), 'G': shape('visible, Gaia G', *visible('optical_j1529.csv', 'G'), c), 'zg': shape('visible, ZTF g', *visible('optical_j1529.csv', 'zg'), c)}
    for b in ('G', 'zg'): v, w = W['shape']['ultraviolet'], W['shape'][b]; print(f"   ultraviolet minimum minus {b} minimum: {v['minimum_phase']-w['minimum_phase']:+.3f} +- {np.hypot(v['minimum_phase_error'], w['minimum_phase_error']):.3f} cycle, clock error {err:.3f} on top")
    N['SDSS J1529+2928'] = dict(clock=c, clock_error=err, hubble=W)
    print(); print('Check star. Its Hubble curves are in a thesis we could not read, so nothing here is compared with published values'); stis('GD 356', 'optical_gd356.csv', 'hubble_gd356.csv', 6937.8, 58500.)
    print(); print("Hubble's pointing record, WDJ0412+7549: distance of the star from its commanded place"); P = table('pointing_wdj0412.csv'); N['WDJ0412+7549']['pointing_largest_mas'] = {}
    for x in sorted({z['exposure'] for z in P}): d = np.array([np.hypot(float(z['v2_mas']), float(z['v3_mas'])) for z in P if z['exposure'] == x]); N['WDJ0412+7549']['pointing_largest_mas'][x] = d.max(); print(f'   {x}: {len(d)} samples, largest {d.max():.1f} milliarcseconds, typical {np.median(d):.1f}')
    json.dump(N, open('numbers.json', 'w'), indent=1, default=lambda v: round(float(v), 7))
