"""Do the DESI velocities follow the orbits predicted from the timing?  python check_velocities.py
velocity = own constant per star + s x (speed predicted by orbits.csv) + k x (brightness change) + k2 x (the same a quarter beat earlier); s should be 1."""
import csv, numpy as np
ORB = {r['name']: r for r in csv.DictReader(open('orbits.csv'))}
V = list(csv.DictReader(open('desi_velocities.csv'))); N = list(dict.fromkeys(r['name'] for r in V)); FLOOR = 2.3   # km/s, added to each error so that chi-square is about 1 per free point

def speed(r, shift=0.):
    o = ORB[r['name']]; t = float(r['bjd_tdb'])-2459500; w = 2*np.pi/float(o['orbit_d']); x = w*t+shift
    return 299792.458/86400*(w*(float(o['sin_s'])*np.cos(x)-float(o['cos_s'])*np.sin(x))+2e-6*float(o['drift_used'] or 0)*t)

def fit(rows, shift=None, orbit=True):
    names = [n for n in N if any(r['name'] == n for r in rows)]; y = np.array([float(r['velocity_km_s']) for r in rows]); e = np.hypot([float(r['error_km_s']) for r in rows], FLOOR)
    A = [[r['name'] == n for n in names]+[float(r['light_mag']), float(r['light_quarter_before_mag'])]+([speed(r, shift[r['name']] if shift else 0.)] if orbit else []) for r in rows]
    A = np.array(A, float)/e[:, None]; c = np.linalg.lstsq(A, y/e, rcond=None)[0]; E = np.sqrt(np.diag(np.linalg.pinv(A.T@A))); return c, E, ((y/e-A@c)**2).sum(), len(names)

def show(label, rows):
    c, E, x, n = fit(rows); x0 = fit(rows, orbit=False)[2]
    print(f'{label}: {len(rows)} exposures; s {c[-1]:.1f} +- {E[-1]:.1f}; pulsation {c[n]:.0f} +- {E[n]:.0f} km/s per mag; chi-square {x:.1f}, without orbits {x0:.1f}'); return x0-x

real = show('all four stars', V); J = 'ZTF J161109.33+554051.9'
show(J, [r for r in V if r['name'] == J]); show('the other three', [r for r in V if r['name'] != J])
rng = np.random.default_rng(1); x0 = fit(V, orbit=False)[2]; hit = 0
for _ in range(2000):
    c, E, x, n = fit(V, {n: rng.uniform(0, 2*np.pi) for n in N}); hit += (x0-x >= real)
print(f'orbits with random phases do as well in {hit/20:.0f}% of 2,000 tries')
