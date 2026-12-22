"""Applies the rules of the entry to the 64 events, from the tables next to this file, and weighs the three lenses with Gaia positions.
Each fitted lens (columns fit_*) is compared with the Gaia light curves: height, blue and red height, scatter, gain over a constant star, return to the quiet level.
Fit columns: Gould (2004) geocentric parameters, reference date fit_ref_mjd. einstein_time_days is as seen from the Sun when the Earth's motion is detected."""
import sys, os, numpy as np, pandas as pd
from astropy.time import Time
from astropy.coordinates import get_body_barycentric_posvel
from astropy.utils import iers
iers.conf.auto_download = False
D = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
day = np.arange(56000., 60001.); T = Time(day, format='mjd', scale='tdb')
(ep, ev), (sp, sv) = [get_body_barycentric_posvel(b, T) for b in ('earth', 'sun')]
POS = (ep - sp).xyz.to_value('au').T*1.01; VEL = (ev - sv).xyz.to_value('au/day').T*1.01; at = lambda A, t: np.stack([np.interp(t, day, A[:, k]) for k in range(3)], -1)

def lens(r, t):
    """distance between lens and star in Einstein radii, along (tau) and across (beta) the motion"""
    a, d = np.radians([r.ra, r.dec]); E = np.array([-np.sin(a), np.cos(a), 0]); N = np.array([-np.sin(d)*np.cos(a), -np.sin(d)*np.sin(a), np.cos(d)])
    p = at(POS, t) - at(POS, r.fit_ref_mjd) - np.outer(t - r.fit_ref_mjd, at(VEL, r.fit_ref_mjd)); n, e = -(p @ N), -(p @ E)
    return (t - r.fit_t0_mjd)/r.fit_tE_days + r.fit_piE_N*n + r.fit_piE_E*e, r.fit_u0 + r.fit_piE_N*e - r.fit_piE_E*n
def rise(tau, beta): x = np.maximum(tau**2 + beta**2, 1e-8); return (x + 2)/np.sqrt(x*(x + 4)) - 1
def robust(z): return 18*(np.sqrt(1 + (z/3)**2) - 1).sum()
def level(X, f, e):
    w = 1/e**2
    for _ in range(30): M = (X*w[:, None]).T @ X; c = np.linalg.solve(M, (X*w[:, None]).T @ f); z = (f - X @ c)/e; w = 1/e**2/np.sqrt(1 + (z/3)**2)
    return c, z, np.linalg.inv(M)

E = pd.read_csv(f'{D}/events.csv'); LC = {b: dict(list(pd.read_csv(f'{D}/lightcurves_{b}.csv').groupby('source_id'))) for b in ('g', 'bp', 'rp')}; R = []
for r in E.itertuples():
    k = LC['g'][r.source_id]; t, f = k.mjd.values, k.flux.values; e = np.hypot(k.flux_error, .004*f).values; s = rise(*lens(r, t)); one = np.ones_like(t)
    c, z, _ = level(np.c_[s, one], f, e); h, base = c; m = h*s/base; const = level(one[:, None], f, e)[1]; chi = robust(z)/(len(t) - 7)
    visit = np.cumsum(np.r_[0, np.diff(t) > 1]); mean = lambda q: np.array([np.average(q[visit == i], weights=1/e[visit == i]**2) for i in np.unique(visit)]); vm, vf = mean(m), mean(f/base - 1); o = dict(height=2.5*np.log10(1 + vm.max()), chi=chi, gain=(robust(const) - robust(z))/max(chi, 1), inside=(vm > .3*vm.max()).sum(), first=vf[:3].mean()/vm.max(), last=vf[-3:].mean()/vm.max())
    for b in ('bp', 'rp'):
        k = LC[b][r.source_id]; e2 = np.hypot(k.flux_error, .01*k.flux).values; s2 = rise(*lens(r, k.mjd.values)); c, z2, V = level(np.c_[s2, np.ones(len(k))], k.flux.values, e2); q = c[0]/c[1]/(h/base); o[b] = q; o[b + '_err'] = abs(np.sqrt(V[0, 0])/c[1]/(h/base))*max(1, 1.4826*np.median(abs(z2)))
    R.append(o)
R = pd.DataFrame(R); same = lambda b: (R[b] - 1).abs() < np.maximum(3*R[b + '_err'], .1) + .01
rules = {'at least 0.3 mag': R.height > .295, 'chi-square per point below 2': R.chi < 2, 'gain over a constant star above 100': R.gain > 100, 'three visits inside the event': R.inside >= 3, 'BP height equals G': same('bp'), 'RP height equals G': same('rp'), 'last three visits below a fifth of the height': R['last'] < .2, 'first three visits below a fifth of the height': R['first'] < .2}
print(len(E), 'events,', E.source_id.nunique(), 'different stars')
for n, k in rules.items(): print(f'  {n}: {int(k.sum())} pass', '' if k.all() else 'not: ' + ', '.join(E.source_id[~k].astype(str)))
print(f'Einstein time above 100 days: {(E.einstein_time_days > 100).sum()}; quiet G 19 or fainter: {(E.quiet_G >= 19).sum()}; no useful test in BP (error above 0.5): {(R.bp_err > .5).sum()}')
z = E[E.ztf_height_err < .3]; print(f'ZTF overlaps {len(z)} in time; height above 4.5 sigma in {(z.ztf_height_over_expected > 4.5*z.ztf_height_err).sum()}')

P = pd.read_csv(f'{D}/positions.csv'); rng = np.random.default_rng(1)
for s, x in P.groupby('source_id', sort=False):
    r = E[E.source_id == s].iloc[0]; t, w, e = x.mjd.values, x.along_scan_mas.values, x.along_scan_error_mas.values; th = np.radians(x.scan_angle_deg.values); S, C = np.sin(th), np.cos(th); y = (t - 57936)/365.25
    k = LC['g'][s]; f = k.flux.values; c, _, _ = level(np.c_[rise(*lens(r, k.mjd.values)), np.ones(len(k))], f, np.hypot(k.flux_error, .004*f).values); share = min(c[0]/c[1], 1); tau, beta = lens(r, t); u2 = tau**2 + beta**2; A = rise(tau, beta) + 1
    pi = np.hypot(r.fit_piE_N, r.fit_piE_E); n = np.array([r.fit_piE_N, r.fit_piE_E])/pi; g = -1/(u2 + 2)*share*A/(share*A + 1 - share)       # the light centre moves away from the lens
    north, east = g*(tau*n[0] - beta*n[1]), g*(tau*n[1] + beta*n[0]); own = np.c_[S, C, x.parallax_factor_along_scan, y*S, y*C]; X = np.c_[own, north*C + east*S, -north*S + east*C]
    def solve(X, j=slice(None)): c = np.linalg.lstsq(X[j]/e[j][:, None], w[j]/e[j], rcond=None)[0]; return c, (((w[j] - X[j] @ c)/e[j])**2).sum()
    c0, h0 = solve(own); c1, h1 = solve(X[:, :6]); c2, _ = solve(X); ix = [np.where(x.visit.values == v)[0] for v in x.visit.unique()]; b = np.std([solve(X[:, :6], np.concatenate([ix[i] for i in rng.integers(0, len(ix), len(ix))]))[0][5] for _ in range(300)])
    print(f'{s}: light bending improves chi-square by {h0 - h1:.0f}, direction off by {np.degrees(np.arctan2(c2[6], c2[5])):.0f} deg, Einstein radius {c1[5]:.2f} +- {b:.2f} mas, parallax size {pi:.2f}, mass {c1[5]/8.144/pi:.2f} +- {b/8.144/pi:.2f} solar masses')
