"""Independent check with JPL Horizons: phi = lambda - lambda_EMB from Horizons heliocentric ecliptic
osculating elements of the object and of the Earth-Moon barycentre (both 1950-2400, 20-d steps).
usage: horizons_check.py EL_OBJECT.txt EL_EMB.txt"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qslib import wrap, qs_librations
def load(p):
    rows = open(p).read().split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
    out = []
    for l in rows:
        f = [x.strip() for x in l.split(',')]
        jd = float(f[0]); e, q, i, om, w, tp, n, ma, ta, a = map(float, f[2:12])
        out.append((jd, om, w, ma, a))
    return np.array(out)
X, E = load(sys.argv[1]), load(sys.argv[2])
assert np.allclose(X[:, 0], E[:, 0])
lam = lambda R: np.radians(R[:, 1] + R[:, 2] + R[:, 3])
phi = wrap(lam(X) - lam(E))
T = X[:, 0]
eps, tps, us = qs_librations(T, phi)
yr = lambda jd: 2000 + (jd - 2451545.0) / 365.25
print('turning points (year, deg):', [(round(yr(t), 1), round(float(np.degrees(wrap(np.array(u)))), 1)) for t, u, s in tps])
print('QS libration episodes:', [(round(yr(e['t_start']), 1), round(yr(e['t_end']), 1), e['n_half'], round(e['amp'], 1)) for e in eps])
for y in (2020, 2025.9, 2026.95, 2050, 2100, 2150, 2182, 2200, 2250, 2300):
    k = np.argmin(abs(yr(T) - y)); print(f'{y}: phi {np.degrees(wrap(us[k])):+.1f}  a {X[k, 4]:.5f}')
