"""decam_check.py: a second, separately written measurement of the faint light at the star's place on 2013-02-20 (DECam i).
Differs from measure.py: only the 72 x 72 pixels around the place are fitted, other weights, other test places, and an aperture sum as a cross-check.
Run: uv run --with numpy,pandas,scipy python decam_check.py"""
import numpy as np, pandas as pd
from scipy.optimize import least_squares
im = np.loadtxt('decam_2013-02-20_i.csv', delimiter=','); yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]
s = pd.read_csv('decam_2013_stars.csv'); tx, ty = s.x[0], s.y[0]; s = s[1:]; s = s[s.x.between(3, im.shape[1]-4) & s.y.between(3, im.shape[0]-4)]; X, Y, M = s.x.values, s.y.values, s.i_2016.values
mask = np.hypot(xx-31, yy-57) < 18                                    # saturated neighbour, left out
psf = lambda a, b, w, q: (q-1)/(np.pi*w*w)*(1+((xx-a)**2+(yy-b)**2)/w**2)**-q; mad = lambda v: 1.4826*np.median(abs(v-np.median(v)))
def solve(p, at, win):                                              # stars, the place asked for and a tilted sky, all at once
    w, q, ox, oy = p; k = ((abs(xx-at[0]) < win) & (abs(yy-at[1]) < win) & ~mask).ravel(); near = np.flatnonzero((abs(X-at[0]) < win+12) & (abs(Y-at[1]) < win+12))
    A = np.array([psf(X[j]+ox, Y[j]+oy, w, q).ravel()[k] for j in near]+[psf(*at, w, q).ravel()[k], np.ones(k.sum()), (xx.ravel()[k]-at[0])/30, (yy.ravel()[k]-at[1])/30]).T
    d = im.ravel()[k]; e = np.sqrt(d/4+(.03*np.maximum(d-1100, 0))**2); c = np.linalg.lstsq(A/e[:, None], d/e, rcond=None)[0]; return c, (d-A@c)/e, near
p = least_squares(lambda p: np.clip(solve(p, (tx+p[2], ty+p[3]), 36)[1], -6, 6), [3.2, 3, 0, 0], diff_step=.02).x; at = (tx+p[2], ty+p[3]); c, r, near = solve(p, at, 36); F = c[len(near)]
m = M[near]; k = (m > 17) & (m < 20.5) & (c[:len(near)] > 0); z = m[k]+2.5*np.log10(c[:len(near)][k]); Z = np.median(z); mag = lambda f: Z-2.5*np.log10(f)
rng = np.random.default_rng(11); free = lambda a, b, h: np.hypot(X-a, Y-b).min() >= 5 and np.hypot(a-31, b-57) >= h and np.hypot(a-tx, b-ty) >= 6
E = []
while len(E) < 200:
    a, b = rng.uniform(14, im.shape[1]-15), rng.uniform(14, im.shape[0]-15)
    if free(a, b, 26): E.append(solve(p, (a, b), 16)[0][-4])
E = np.array(E); print(f'fit: i {mag(F):.2f}, scale from {k.sum()} stars with scatter {mad(z):.2f}; {100*np.mean(E >= F):.1f} percent of 200 empty places as bright; light plus three times their scatter: i {mag(F+3*mad(E)):.2f}')
res = im-sum(c[i]*psf(X[j]+p[2], Y[j]+p[3], p[0], p[1]) for i, j in enumerate(near))
def ap(a, b, R=4.): d = np.hypot(xx-a, yy-b); return (res[d < R]-np.median(res[(d > 9) & (d < 16) & ~mask])).sum()/(1-(1+R*R/p[0]**2)**(1-p[1]))
A = []
while len(A) < 200:
    a, b = rng.uniform(tx-34, tx+34), rng.uniform(ty-34, ty+34)
    if free(a, b, 24): A.append(ap(a, b))
A = np.array(A); f = ap(*at); print(f'aperture: i {mag(f):.2f}; {100*np.mean(A >= f):.1f} percent as bright; light plus three times the scatter: i {mag(f+3*mad(A)):.2f}')
i14 = 14.860; print(f'rise to i {i14}: {mag(F)-i14:.2f} (fit), at least {min(mag(F+3*mad(E)), mag(f+3*mad(A)))-i14:.2f}')
