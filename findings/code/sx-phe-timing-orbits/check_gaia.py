"""Do Gaia's own visit times show the delays found with ZTF?

usage: python check_gaia.py            Gaia's delay at the ZTF orbit of each star, along and across the ZTF direction
       python check_gaia.py blind      Gaia alone: which delay period of 60 to 1,200 d fits best? (no ZTF orbit used)
Reads gaia_visits.csv and orbits.csv; writes gaia_check.csv. Two beats drift steadily (drift_used in orbits.csv): the ZTF drift is carried back to Gaia's years."""
import sys, os, csv
from timing import *

here = os.path.dirname(os.path.abspath(__file__)); O = list(csv.DictReader(open(os.path.join(here, 'orbits.csv')))); J16 = 'ZTF J161109.33+554051.9'


def beats(o, f, n):
    b = [[f, (1, 2) if n < 100 else (1, 2, 3), 'star']]
    if o['name'] == J16: b.append([2*3.7900588, (1, 2), 'z binary'])      # its close binary has to be in the model
    return b


def drift(X, o): X.drift[0] = float(o['drift_used']); return X          # group 0 is the pulsating star


def start(D, o, z, half):
    """Gaia has few visits: try pulse frequencies close to the ZTF value and keep the best"""
    best = None; n = len(D[0]); f = 86400/float(o['pulse_s'])
    for df in np.arange(-half, half*1.001, 5e-6):
        X = drift(Star(D, beats(o, f+df, n), floor=.01), o); X.orbit = float(o['orbit_d']); X.delay = np.array(([z, -z] if len(X.beats) > 1 else [z]))
        A = X.design(); c = np.linalg.lstsq(A/X.e[:, None], X.m/X.e, rcond=None)[0]; s = np.minimum(((X.m-A@c)/X.e)**2, 16).sum()
        if best is None or s < best[0]: best = (s, df)
    X = drift(Star(D, beats(o, f+best[1], n), floor=.003), o); X.orbit = float(o['orbit_d']); X.delay = np.array([z, -z] if len(X.beats) > 1 else [z]); return X


def main():
    out = []
    for o in O:
        D = load(os.path.join(here, 'gaia_visits.csv'), o['name']); z = np.array([float(o['cos_s']), float(o['sin_s'])]); X = start(D, o, z, 2e-4)
        for _ in range(4): X.tune(3); X.take(X.fit(X.orbit, X.delay, free_orbit=False))
        X.solve(3); q = X.fit(X.orbit, X.delay, free_orbit=False); a = q['delay'][0]; k = len(X.beats); C = q['cov'][k:k+2, k:k+2]; u = z/np.hypot(*z); v = np.array([-u[1], u[0]])
        out.append(dict(name=o['name'], orbit_d=o['orbit_d'], ztf_s=o['delay_s'], e_ztf_s=o['e_delay_s'], gaia_along_s=round(a@u, 1), e_along_s=round(np.sqrt(u@C@u), 1), gaia_across_s=round(a@v, 1), e_across_s=round(np.sqrt(v@C@v), 1), visits=int(X.ok.sum()), above_3_sigma='yes' if a@u > 3*np.sqrt(u@C@u) else 'no'))
        print(f"{o['name']:32s} {float(o['orbit_d']):6.1f} d   ZTF {float(o['delay_s']):5.0f} +- {float(o['e_delay_s']):3.0f} s   Gaia {a@u:5.0f} +- {np.sqrt(u@C@u):3.0f} s, across {a@v:5.0f} +- {np.sqrt(v@C@v):3.0f} s   {int(X.ok.sum())} visits", flush=True)
    with open(os.path.join(here, 'gaia_check.csv'), 'w') as f: w = csv.DictWriter(f, out[0]); w.writeheader(); w.writerows(out)
    for label, rows in (('all 40', out), ('39 without J1611', [r for r in out if r['name'] != J16]), ('rule stars', [r for r, o in zip(out, O) if o['by_frozen_rule'] == 'yes' and r['name'] != J16]), ('near one year', [r for r, o in zip(out, O) if o['by_frozen_rule'] != 'yes'])):
        late = np.array([2*np.pi*float(o['e_orbit_d'])/float(o['orbit_d'])**2*1530 for r in rows for o in O if o['name'] == r['name']])     # the ZTF period's own error, carried over the 1,530 days between the middles of the two data sets
        Z, E, G, e, A, ea = (np.array([float(r[k]) for r in rows]) for k in ('ztf_s', 'e_ztf_s', 'gaia_along_s', 'e_along_s', 'gaia_across_s', 'e_across_s')); w = 1/(E**2+e**2)
        print(f"{label}: Gaia/ZTF size {(w*G*Z).sum()/(w*Z*Z).sum():.3f} +- {(w*Z*Z).sum()**-.5:.3f}; chi-square for equal {(((G-Z)**2)*w).sum():.0f}, for no delay {((G/e)**2).sum():.0f}; across {((A**2)/(ea**2+E**2)).sum():.0f}, or {((A**2)/(ea**2+E**2+(late*Z)**2)).sum():.0f} with the error of the ZTF period; {len(rows)} stars, {(G/e > 3).sum()} above 3 sigma, {(abs(G-Z)*w**.5 > 3).sum()} differ by over 3 sigma")


def blind():
    F = np.arange(1/1200, 1/60, 1/12000); hit = 0; rng = np.random.default_rng(1)
    for o in O:
        D = load(os.path.join(here, 'gaia_visits.csv'), o['name']); X = start(D, o, np.zeros(2), 6e-5); X.orbit = None; X.delay = 0*X.delay; X.tune(5); Z = X.scan(F, 'star')
        f0 = 1/float(o['orbit_d']); same = abs(F[Z.argmax()]-f0) < 4e-4; hit += same; print(f"{o['name']:32s} ZTF {float(o['orbit_d']):4.0f} d, Gaia alone {1/F[Z.argmax()]:5.0f} d (drop {Z.max():.0f}) {'same' if same else ''}", flush=True)
    print(f"same period on top: {hit} of {len(O)}; by chance about {len(O)*8e-4/(F[-1]-F[0]):.1f}")


if __name__ == '__main__': blind() if 'blind' in sys.argv else main()
