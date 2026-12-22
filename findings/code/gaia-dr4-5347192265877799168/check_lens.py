"""Weighs the lens in front of Gaia DR4 5347192265877799168 from the three tables next to this file.
1. brightness.csv (Gaia G, BP, RP): one lens in front of one star, seen from the moving Earth.
2. positions.csv (Gaia, every CCD): the star's own motion plus the light-bending shift the light curve predicts; only its size is free.
3. asassn.csv: tests the date and shape of the brightening in a second survey."""
import sys, os, numpy as np, pandas as pd
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
from astropy.utils import iers
iers.conf.auto_download = False
D = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
RA, DEC, T0, KAPPA, ZP = 166.584754, -54.737522, 58316.0, 8.144, 0.035        # deg, deg, MJD, mas per solar mass, parallax zero-point in mas
a, d = np.radians([RA, DEC])

def parallax_path(mjd):
    """displacement (east, north) of a star with a parallax of 1, seen from Gaia (1.01 times the Earth's distance)"""
    t = Time(np.atleast_1d(mjd), format='mjd', scale='tdb'); e, s = [get_body_barycentric(b, t).xyz.to_value('au').T for b in ('earth', 'sun')]
    r = s + 1.01*(e - s)
    return np.array([r @ [np.sin(a), -np.cos(a), 0], r @ [np.cos(a)*np.sin(d), np.sin(a)*np.sin(d), -np.cos(d)]])

def lens_minus_star(q, t, p):
    """in Einstein radii; q = time and distance of closest approach, log Einstein time (seen from the Sun), parallax size, direction of motion"""
    t0, u0, lt, pi, ph = q; along, across = np.array([np.sin(ph), np.cos(ph)]), np.array([np.cos(ph), -np.sin(ph)])
    return along[:, None]*(t - T0 - t0)/np.exp(lt) + across[:, None]*u0 + pi*p

def brightening(L): x = (L**2).sum(0); return (x + 2)/np.sqrt(x*(x + 4))

def flux_fit(A, f, e, dark_share=None, robust=False):
    """star and extra light for one band; dark_share fixes the share of extra light"""
    X = np.c_[A, np.ones_like(A)] if dark_share is None else ((1 - dark_share)*A + dark_share)[:, None]; w = 1/e
    for _ in range(12 if robust else 1):
        c = np.linalg.lstsq(X*w[:, None], f*w, rcond=None)[0]; z = (f - X @ c)/e; w = 1/e/(1 + (z/3)**2)**.5 if robust else w
    return c, z

g = pd.read_csv(f'{D}/brightness.csv'); B = []
for b, floor in (('G', .004), ('BP', .01), ('RP', .01)):
    x = g[g.band == b]; t, f, e = x.mjd_barycentric_tcb.values, x.flux.values, x.flux_error.values; B.append([t, f, np.hypot(e, floor*f), parallax_path(t)])

def residuals(q, dark=None, robust=False):
    return np.concatenate([flux_fit(brightening(lens_minus_star(q, t, p)), f, e, dark if i == 0 else None, robust)[1] for i, (t, f, e, p) in enumerate(B)])
best = None
for u0 in (.1, -.1, .4, -.4):
    for ph in np.arange(0, 2*np.pi, np.pi/4):
        z = least_squares(residuals, [0, u0, np.log(150), .25, ph], kwargs=dict(robust=True), loss='soft_l1', f_scale=3, x_scale=[10, .1, .2, .05, .3], max_nfev=60)
        if z.x[3] > 0 and (best is None or z.cost < best.cost): best = z
q = best.x; n0 = sum(len(b[0]) for b in B); note = []
for i, (t, f, e, p) in enumerate(B):                     # drop measurements far off the fit, then widen errors that are too small
    z = flux_fit(brightening(lens_minus_star(q, t, p)), f, e, robust=True)[1]; s = max(1, 1.4826*np.median(abs(z))); ok = abs(z) < 5*s; B[i] = [t[ok], f[ok], e[ok]*s, p[:, ok]]; note.append(f'{(~ok).sum()} dropped, errors x {s:.2f}')
fit = least_squares(residuals, q, x_scale=[10, .1, .2, .05, .3]); q = fit.x; cov = np.linalg.inv(fit.jac.T @ fit.jac); chi = 2*fit.cost
print('G, BP, RP:', '; '.join(note)); print(f'light curve: chi-square {chi:.0f} for {len(fit.fun)} of {n0} measurements')
print(f'Einstein time {np.exp(q[2]):.0f} days seen from the Sun; parallax {q[3]:.3f} +- {cov[3, 3]**.5:.3f}')
c = [flux_fit(brightening(lens_minus_star(q, t, p)), f, e)[0] for t, f, e, p in B]; share = [k[0]/k.sum() for k in c]; tt = np.arange(T0 - 60, T0 + 60, .5); A = brightening(lens_minus_star(q, tt, parallax_path(tt)))
print(f'share of light from the star behind, G BP RP: {share[0]:.3f} {share[1]:.3f} {share[2]:.3f}; height in BP and RP against G: {share[1]/share[0]:.2f} {share[2]/share[0]:.2f}')
print(f'peak of the fit {Time(tt[A.argmax()], format="mjd").iso[:10]}, {2.5*np.log10(1 + share[0]*(A.max() - 1)):.2f} mag; largest height measured by Gaia {2.5*np.log10(B[0][1].max()/c[0].sum()):.2f} mag')
still = min((least_squares(lambda r: residuals([r[0], r[1], r[2], 0, 0]), [t0, u0, lt], x_scale=[10, .1, .2]) for t0 in (0, 40) for u0 in (.05, .3, 3) for lt in (3., 5.)), key=lambda z: z.cost)
print(f"without the Earth's motion, even with free extra light: chi-square worse by {2*still.cost - chi:.0f}")
print('extra light in G and rise in chi-square:', ', '.join(f'{100*s:.0f}% {2*least_squares(residuals, q, kwargs=dict(dark=s), x_scale=[10, .1, .2, .05, .3]).cost - chi:.1f}' for s in (0, .05, .1, .15, .2, .3, .4)))

x = pd.read_csv(f'{D}/positions.csv'); t, w, e = x.mjd_barycentric_tcb.values, x.along_scan_mas.values, x.along_scan_error_mas.values; th = np.radians(x.scan_angle_deg.values); S, Cc = np.sin(th), np.cos(th)
p = parallax_path(t); y = (t - 57936)/365.25; own = np.c_[S, Cc, x.parallax_factor_along_scan, y*S, y*Cc]          # position, parallax, motion
def shift(q): L = lens_minus_star(q, t, p); A = brightening(L); return -L/((L**2).sum(0) + 2)*share[0]*A/(share[0]*A + 1 - share[0])   # light centre, in Einstein radii
def solve(X, k=slice(None), w=w): c = np.linalg.lstsq(X[k]/e[k][:, None], w[k]/e[k], rcond=None)[0]; return c, (((w[k] - X[k] @ c)/e[k])**2).sum()
s = shift(q); al = s[0]*S + s[1]*Cc; ac = s[0]*Cc - s[1]*S; X = np.c_[own, al]; c0, h0 = solve(own); c1, h1 = solve(X); c2, h2 = solve(np.c_[X, ac])
v = x.transit_id.values; V = np.unique(v); ix = {k: np.where(v == k)[0] for k in V}; rng = np.random.default_rng(1); r = np.array([solve(X, np.concatenate([ix[k] for k in rng.choice(V, len(V))]))[0][5] for _ in range(1000)])
print(f'positions: {len(t)} in {len(V)} visits; the lens shift improves chi-square by {h0 - h1:.0f}; measured direction {abs(np.degrees(np.arctan2(c2[6], c2[5]))):.0f} degrees from the predicted one')
far = [];  left = w - al*c1[5]
for dt in np.arange(-1500, -450, 50): z = q.copy(); z[0] += dt; k = shift(z); far.append(solve(own, w=left)[1] - solve(np.c_[own, k[0]*S + k[1]*Cc], w=left)[1])
A = brightening(lens_minus_star(q, t, p)); pull = 1 - 1/(share[0]*A + 1 - share[0])
print(f'same model at {len(far)} dates without an event: gain at most {max(far):.0f}; a faint neighbour instead of a lens: gain {h0 - solve(np.c_[own, pull*S, pull*Cc])[1]:.0f}')
pi = rng.normal(q[3], cov[3, 3]**.5, 1000); m = r/KAPPA/pi; rel = c1[5]*q[3]
print(f'Einstein radius {c1[5]:.2f} mas (95%: {np.percentile(r, 2.5):.2f} to {np.percentile(r, 97.5):.2f}); LENS MASS {c1[5]/KAPPA/q[3]:.2f} solar masses ({np.percentile(m, 2.5):.2f} to {np.percentile(m, 97.5):.2f}); lens about {1/(rel + c1[2] + ZP):.1f} kpc away')

z = pd.read_csv(f'{D}/asassn.csv'); z['m'] = brightening(lens_minus_star(q, z.mjd_barycentric.values, parallax_path(z.mjd_barycentric.values))) - 1
for b, k in z.groupby('band'):
    X = np.c_[pd.get_dummies(k.camera).values.astype(float), k.m.values]/k.flux_error_mjy.values[:, None]; f = k.flux_mjy.values/k.flux_error_mjy.values; c = np.linalg.lstsq(X, f, rcond=None)[0]; s = max(1, np.sqrt(((f - X @ c)**2).mean()))
    print(f'ASAS-SN {b}: {len(k)} measurements, event at the Gaia dates and shape seen at {c[-1]/np.linalg.pinv(X.T @ X)[-1, -1]**.5/s:.0f} sigma')
