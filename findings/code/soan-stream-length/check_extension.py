# Tests the continuation of Soan beyond its published ends (|phi1| < 9 deg), from stars.csv.
# The "inside" orbit was fitted only to 14 stars INSIDE the ends; every count below is of stars OUTSIDE, which had no part in that fit.
# run: uv run --with numpy python check_extension.py
import csv, numpy as np
from math import exp, factorial
S = list(csv.DictReader(open('stars.csv'))); c = {k: np.array([float(r[k]) for r in S]) for k in ('ra_deg', 'dec_deg', 'phi1_deg', 'offset_deg', 'pmra_minus_orbit', 'pmdec_minus_orbit', 'velocity_minus_orbit')}
x, off, dv = c['phi1_deg'], c['offset_deg'], c['velocity_minus_orbit']; q = np.hypot(c['pmra_minus_orbit'], c['pmdec_minus_orbit']); survey = np.array([r['survey'] for r in S])
on = abs(off) < 2.5; motion = q < .5; vel = abs(dv) < 25; out = abs(x) > 9
# control: the same path moved sideways by 6, 10 and 15 deg to both sides; coverage.csv has the number of all stars with a good velocity and motion there, whatever their values
print('phi1 range    on the path   expected from the moved paths, scaled by coverage   chance'); west = [0, 0]
for r in csv.DictReader(open('coverage.csv')):
    lo, hi = float(r['phi1_from']), float(r['phi1_to']); k = (x >= lo) & (x < hi) & motion & vel; Q = (-15, -10, -6, 6, 10, 15)
    n = int((k & on).sum()); moved = [int((k & (abs(off-o) < 2.5)).sum()) for o in Q]; m = (sum(moved)+.5)*int(r['offset_0'])/sum(int(r[f'offset_{o}']) for o in Q); p = 1-sum(exp(-m)*m**i/factorial(i) for i in range(n)); west[0] += n*(hi < 0); west[1] += m*(hi < 0)
    print(f'{lo:4.0f} to {hi:4.0f}   {n:6d}        {m:6.2f}  (moved paths: {moved})   {p:.0e}')
print(f'west           {west[0]:6d}        {west[1]:6.1f}      (the claim; the two eastern stretches are not counted in the length)')
W = x < -9; k = on & W & motion & vel; mean = lambda a: f'{a.mean():.1f} +- {a.std(ddof=1)/len(a)**.5:.1f}'
print('western stars by survey:', {str(s): int((k & (survey == s)).sum()) for s in sorted(set(survey))})
print('western stars, mean velocity minus orbit:', mean(dv[k]), 'km/s; mean offset from the path:', mean(off[k]), 'deg (positive: north)')
print('western stars with a velocity window of 15, 20, 25, 30 km/s:', [int((on & W & motion & (abs(dv) < w)).sum()) for w in (15, 20, 25, 30)])
v = motion & vel & (x >= -46) & (x < -28); print('phi1 -46 to -28, stars by offset: within 2.5 deg', int((v & on).sum()), '; 2.5 to 6 deg north', int((v & (off >= 2.5) & (off < 6)).sum()), 'south', int((v & (off <= -2.5) & (off > -6)).sum()), '; 6 to 17.5 deg', int((v & (abs(off) >= 6)).sum()))
print('outside stars at the right velocity, per ring of motion around the orbit (stars per unit area):', [round(float((on & out & vel & (q >= a) & (q < a+.4)).sum()/((a+.4)**2-a**2)*.16), 1) for a in (0, .4, .8, 1.2, 1.6)])
print('outside stars with the right motion, per 50 km/s of velocity (middle: the orbit):', np.histogram(dv[on & out & motion], np.arange(-225, 226, 50))[0].tolist())
# the distance from the path rebuilt from the positions in orbit.csv, for both orbits. phi1 and phi2 run along and across the great circle through the published ends
unit = lambda r, d: np.array([np.cos(np.radians(d))*np.cos(np.radians(r)), np.cos(np.radians(d))*np.sin(np.radians(r)), np.sin(np.radians(d))])
a, b = unit(217.6, 7.6), unit(235.8, 7.98); mid = (a+b)/np.linalg.norm(a+b); pole = np.cross(a, b)/np.linalg.norm(np.cross(a, b)); phi = lambda r, d: (np.degrees(np.arctan2(np.cross(pole, mid) @ unit(r, d), mid @ unit(r, d))), np.degrees(np.arcsin(pole @ unit(r, d))))
T = list(csv.DictReader(open('orbit.csv'))); s1, s2 = phi(c['ra_deg'], c['dec_deg'])
for n in ('inside', 'refitted'):
    p1, p2 = phi(*[np.array([float(r[f'{n}_{u}_deg']) for r in T]) for u in ('ra', 'dec')]); print(f'western stars within 2.5 deg of the path of the {n} orbit in orbit.csv:', int((W & motion & vel & (abs(s2-np.interp(s1, p1, p2)) < 2.5)).sum()))
# stars chosen from Gaia motions and colours alone (gaia_only.csv): do those that happen to have a velocity move with the inside orbit?
V = [(float(r['velocity'])-float(r['velocity_inside_orbit'])) for r in csv.DictReader(open('gaia_only.csv')) if r['velocity']]; n = sum(1 for _ in csv.DictReader(open('gaia_only.csv')))
print(f'western stars chosen without velocities: {n}; with a velocity: {len(V)}; within 30 km/s of the inside orbit: {sum(abs(d) < 30 for d in V)}; without any velocity: {n-len(V)}')
