# How far does the western match depend on the Galaxy model and on the errors of the 14 stars? And does an orbit fitted only to the western stars lead back to Soan?
# Own orbit code (Runge-Kutta), independent of the one behind orbit.csv. run: uv run --with numpy,scipy python orbit_models.py   (about a minute)
import csv, numpy as np
from scipy.optimize import least_squares
K, G = 4.740470463533349, 4.300917e-6
def load(f): S = list(csv.DictReader(open(f))); return {k: np.array([float(r[k] or 'nan') for r in S]) for k in S[0] if k not in ('survey', 'gaia_dr4_source_id')}
def unit(r, d): r, d = np.radians(r), np.radians(d); return np.array([np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)])
# phi1, phi2: along and across the great circle through the published ends
a, b = unit(217.6, 7.6), unit(235.8, 7.98); m = (a+b)/np.linalg.norm(a+b); p = np.cross(a, b)/np.linalg.norm(np.cross(a, b)); F = np.array([m, np.cross(p, m), p])
def phi(r, d): y = F@unit(r, d); return np.degrees(np.arctan2(y[1], y[0])), np.degrees(np.arcsin(y[2]))
def sky(x, y): z = F.T@unit(x, y); return np.degrees(np.arctan2(z[1], z[0])) % 360, np.degrees(np.arcsin(z[2]))
A = np.array([[-.0548755604, -.8734370902, -.4838350155], [.4941094279, -.4448296300, .7469822445], [-.8676661490, -.1980763734, .4559837762]]); X0 = np.array([-8.2, 0, .02]); V0 = np.array([11.1, 246., 7.25])
def to6(r, d, D, x, y, v):
    u = unit(r, d); r, d = np.radians(r), np.radians(d); e = np.array([-np.sin(r), np.cos(r), 0]); n = np.array([-np.sin(d)*np.cos(r), -np.sin(d)*np.sin(r), np.cos(d)]); return A@(u*D)+X0, A@(u*v+K*D*(e*x+n*y))+V0
def observed(X, V):
    x, v = (X-X0)@A, (V-V0)@A; D = np.linalg.norm(x, axis=1); u = x/D[:, None]; r, d = np.arctan2(u[:, 1], u[:, 0]), np.arcsin(u[:, 2]); e = np.c_[-np.sin(r), np.cos(r), 0*r]; n = np.c_[-np.sin(d)*np.cos(r), -np.sin(d)*np.sin(r), np.cos(d)]
    return np.degrees(r) % 360, np.degrees(d), D, (v*e).sum(1)/K/D, (v*n).sum(1)/K/D, (v*u).sum(1)
def model(kind, scale, q=1., vc=233., disc=6e10, bulge=9e9):   # bulge + disc + halo; the halo mass is set by the circular speed vc at the Sun
    def base(x): r = np.sqrt((x**2).sum(-1, keepdims=True)); B = np.sqrt(x[..., 2]**2+.09); d = (x[..., 0]**2+x[..., 1]**2+(3.2+B)**2)**1.5; return -G*bulge*x/(r*(r+.5)**2)-G*disc*np.stack([x[..., 0], x[..., 1], x[..., 2]*(3.2+B)/B], -1)/d[..., None]
    def halo(x):
        f = np.array([1, 1, 1/q]); y = x*f; r2 = (y**2).sum(-1, keepdims=True); r = np.sqrt(r2); return -y*f/(r2+scale**2) if kind == 'log' else -y*f*(np.log1p(r/scale)-r/(r+scale))/r**3
    s = np.array([[8.2, 0, 0.]]); k = (vc**2+base(s)[0, 0]*8.2)/(-halo(s)[0, 0]*8.2); f = lambda x: base(x)+k*halo(x); return f, [round(float((-f(np.array([[R, 0, 0.]]))[0, 0]*R)**.5)) for R in (8.2, 20, 30)]
def track(P, f, T, n, lim=66):   # P: phi2 at phi1 = 0, distance, motion in RA and Dec, velocity
    x, v = to6(*sky(0., P[0]), *P[1:]); parts = []
    for s in (-1, 1):
        X, V, h = x[None], v[None], s*T/n; o = [(x, v)]
        for _ in range(n):
            k1, l1 = V, f(X); k2, l2 = V+h/2*l1, f(X+h/2*k1); k3, l3 = V+h/2*l2, f(X+h/2*k2); k4, l4 = V+h*l3, f(X+h*k3); X = X+h/6*(k1+2*k2+2*k3+k4); V = V+h/6*(l1+2*l2+2*l3+l4); o.append((X[0], V[0]))
        parts.append(o)
    q = parts[0][:0:-1]+parts[1]; o = np.array(observed(np.array([i[0] for i in q]), np.array([i[1] for i in q]))); x, y = phi(o[0], o[1]); s = np.sign(x[n+1]-x[n-1]); i = j = n
    while i < 2*n and (x[i+1]-x[i])*s > 0 and abs(x[i+1]) < lim: i += 1
    while j > 0 and (x[j]-x[j-1])*s > 0 and abs(x[j-1]) < lim: j -= 1
    k = np.arange(j, i+1); k = k[np.argsort(x[k])]; return x[k], y[k], o[:, k]
def fit(S, f, e, floor, start, prior, T, n):
    x, y = phi(S['ra_deg'], S['dec_deg'])
    def res(P): t, w, o = track(P, f, T, n); I = lambda q: np.interp(x, t, q); return np.r_[y-I(w), (S['pmra']-I(o[3]))/e[0], (S['pmdec']-I(o[4]))/e[1], (S['velocity']-I(o[5]))/np.hypot(S['velocity_error'], floor), [(P[1]-17.4)/1.5]*prior]
    g = least_squares(res, start, loss='soft_l1', x_scale=[.3, .5, .05, .05, 3], diff_step=1e-3); return g.x, np.linalg.inv(g.jac.T@g.jac)
I14, S = load('orbit_stars.csv'), load('stars.csv'); x, y = phi(S['ra_deg'], S['dec_deg'])
def west(P, f):   # western stars within 2.5 deg, 0.5 mas/yr and 25 km/s of the orbit
    t, w, o = track(P, f, .18, 90); I = lambda q: np.interp(x, t, q); return (x > -46) & (x < -9) & (abs(y-I(w)) < 2.5) & (np.hypot(S['pmra']-I(o[3]), S['pmdec']-I(o[4])) < .5) & (abs(S['velocity']-I(o[5])) < 25)
E14 = np.hypot(I14['pmra_error'], .1), np.hypot(I14['pmdec_error'], .1); N = []
for name, a in {'NFW, scale 18 kpc': ('nfw', 18), 'the same, circular speed 225': ('nfw', 18, 1., 225.), 'the same, circular speed 240': ('nfw', 18, 1., 240.), 'NFW, scale 12': ('nfw', 12), 'NFW, scale 25': ('nfw', 25), 'NFW, flattened 0.85': ('nfw', 16, .85), 'NFW, stretched 1.15': ('nfw', 16, 1.15), 'logarithmic halo, lighter disc': ('log', 3, 1., 233., 4.5e10), 'the same, flattened 0.9': ('log', 3, .9, 233., 4.5e10)}.items():
    f, vc = model(*a); P, C = fit(I14, f, E14, 10., [0, 17.4, 1.6, -1.64, 212], 1, .06, 24); N.append(int(west(P, f).sum())); print(f'{name:32s} circular speed at 8, 20, 30 kpc {vc}: orbit of the 14 inside stars finds {N[-1]} western stars; middle {P[1]:.1f} kpc, {P[4]:.0f} km/s')
print('nine models:', sorted(N)); f, vc = model('log', 12, .9); P, C = fit(I14, f, E14, 10., [0, 17.4, 1.6, -1.64, 212], 1, .06, 24); print(f'a much heavier halo, circular speed at 8, 20, 30 kpc {vc}: {west(P, f).sum()} western stars'); f, vc = model('nfw', 18); P, C = fit(I14, f, E14, 10., [0, 17.4, 1.6, -1.64, 212], 1, .06, 24); print('errors of the fit (phi2, kpc, mas/yr, mas/yr, km/s):', np.sqrt(np.diag(C)).round(2)); rng = np.random.default_rng(1); D = [int(west(q, f).sum()) for q in rng.multivariate_normal(P, C, 200)]; print('200 orbits drawn from those errors: western stars, 16th, 50th and 84th percentile', np.percentile(D, [16, 50, 84]))
W = (S['phi1_deg'] < -9) & (abs(S['offset_deg']) < 2.5) & (np.hypot(S['pmra_minus_orbit'], S['pmdec_minus_orbit']) < .5) & (abs(S['velocity_minus_orbit']) < 25); R = {k: v[W] for k, v in S.items()}; e = np.where(R['G'] < 18.5, .08, .15); P, C = fit(R, f, (e, e), 8., [0, 16., 1.5, -1.5, 200], 0, .17, 60); print(f'reverse: orbit of the {W.sum()} western stars alone, at the published middle:', 'offset %.1f +- %.1f deg, %.1f +- %.1f kpc, motion %.2f +- %.2f, %.2f +- %.2f mas/yr, %.0f +- %.0f km/s' % tuple(np.c_[P, np.sqrt(np.diag(C))].ravel()), '(published: 0, 17.4, 1.60, -1.64)')
