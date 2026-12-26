"""eclipse.py: is the white dwarf eclipsed once per orbit? Reads tess.csv (sector 23, 2-minute light curve; sector 50, 10-minute images, 5x5 pixel sum).
A smooth curve (cubic spline, knots every 60 or 90 minutes) and a box-shaped dip are fitted together, at the phase when the K dwarf is nearest to us, at 30 other
phases, and with dips of 300 and 500 ppm planted in the raw light.   uv run --with numpy,scipy python eclipse.py   (a few minutes)"""
import csv, os
import numpy as np, scipy.sparse as sp
from scipy.interpolate import BSpline
from scipy.sparse.linalg import splu
H = os.path.dirname(os.path.abspath(__file__)) + '/'
P = .6616053; NODE = 936.875 - .00023 - .3008      # fastest recession, BTJD (from orbit.py; J2017.5 = JD 2457936.875, TCB)
R = [(int(r['sector']), float(r['btjd']), float(r['flux'])) for r in csv.DictReader(open(H + 'tess.csv'))]; D = {s: np.array([r[1:] for r in R if r[0] == s]).T for s in (23, 50)}
def box(t, c, minutes, exposure):                   # share of each exposure spent in eclipse
    x = ((t - NODE)/P - c + .5) % 1 - .5; o = np.linspace(-exposure/2, exposure/2, 9)/1440/P if exposure > 5 else [0.]
    return np.mean([abs(x + a) < minutes/1440/P/2 for a in o], 0)
def dip(t, f, c, minutes, exposure, knots):
    k = np.arange(t.min() - 4*knots, t.max() + 5*knots, knots); M = BSpline.design_matrix(t, k, 3).tocsc(); M = M[:, np.asarray(M.sum(0)).ravel() > .3]; b = box(t, c, minutes, exposure); g = np.ones(len(t), bool)
    for _ in range(4):
        lu = splu((M[g].T@M[g] + 1e-9*sp.eye(M.shape[1])).tocsc()); r0 = f - M@lu.solve(M[g].T@f[g]); rb = b - M@lu.solve(M[g].T@b[g]); d = (rb[g]@r0[g])/(rb[g]@rb[g]); r = r0 - d*rb; s = 1.4826*np.median(abs(r[g])); g = (r < 3.5*s) & (r > -5*s)
    return d, (rb[g]@rb[g])/r[g].var()
def both(c, minutes, knots, plant=0.):
    z = []
    for s, ex in ((23, 2), (50, 10)): t, f = D[s]; z.append(dip(t, f*(1 - plant*box(t, c, minutes, ex)), c, minutes, ex, knots/1440))
    z = np.array(z); return 1e6*(z[:, 0]*z[:, 1]).sum()/z[:, 1].sum()
for minutes in (23, 34, 45):
    for knots in (60, 90):
        ph = [.75 + .08 + .84*k/29 for k in range(30)]; ctl = np.array([both(c, minutes, knots) for c in ph]); lim = np.quantile(ctl, .05)
        print('eclipse of %d min, knots %d min: %+.0f ppm at the expected phase; other phases %+.0f, scatter %.0f ppm;' % (minutes, knots, both(.75, minutes, knots), np.median(ctl), ctl.std()), 'planted dips deeper than 95% of the empty phases: ' + ', '.join('%d ppm %.0f%%' % (d, 100*np.mean([both(c, minutes, knots, d*1e-6) < lim for c in ph[::2]])) for d in (300, 500)), flush=True)
