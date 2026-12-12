"""Check the two Gaia solutions against the archived velocities and mass summaries."""
import json
from math import atan2, cos, radians, sin, sqrt, tau
from pathlib import Path


def predict(orbit, time):
    e, w = orbit['e'], radians(orbit['omega'])
    mean = tau * ((time - orbit['T0']) / orbit['P'] % 1)
    E = mean
    for _ in range(10):
        E -= (E - e*sin(E) - mean) / (1 - e*cos(E))
    nu = atan2(sqrt(1-e*e)*sin(E), cos(E)-e)
    return orbit['gamma'] + orbit['K'] * (cos(nu+w) + e*cos(w))


def companion(primary, f):
    lo, hi = 0., 10.
    for _ in range(80):
        m = (lo+hi)/2
        if m**3 < f*(m+primary)**2:
            lo = m
        else:
            hi = m
    return (lo+hi)/2


def check(name, value, expected, digits):
    if round(value, digits) != round(expected, digits):
        raise ValueError(f'{name}: {value} differs from {expected}')
    print(f'{name}  {value:.{digits}f}')


def main():
    data = json.loads(Path(__file__).with_name('results.json').read_text())
    v = data['velocity']
    check('Astrometric period', data['astrometry_period'], 317.6, 1)
    check('Velocity period', v['P'], 318.50, 2)
    check('Gaia epochs', len(data['gaia']), 55, 0)
    chi = sum(((rv-predict(v,t))/err)**2 for t,rv,err in data['gaia'])
    check('Gaia chi squared', chi, v['chi2'], 7)
    check('Ground epochs', len(data['ground']), 4, 0)
    for row, delta in zip(data['ground'], [1., 1.5, -2.2, -0.6]):
        survey, date, _, t, rv, _, fit, predicted = row
        calc = predict(data[fit], t)
        check(survey+' '+date, calc, predicted, 8)
        check('Observed minus predicted', rv-calc, delta, 1)
    check('APOGEE velocity-only prediction', predict(v,t), -56.41, 2)
    f = 1.0361e-7 * v['K']**3 * v['P'] * (1-v['e']**2)**1.5
    check('Mass function', f, v['f_spec'], 12)
    i = radians(data['inclination_deg'][0])
    check('Dynamical mass', companion(1.04, f/sin(i)**3), 1.63, 2)
    a = data['angular']
    f0 = (a['a0_mas']/a['parallax_corrected'])**3 / (a['period']/365.25)**2
    check('Angular estimate', companion(a['m1_esa'], f0), 2.33, 2)
    # These are supplied distribution summaries, not newly sampled draws.
    q = data['companion_by_primary']
    for p, x, target in zip([2.5,50,97.5], q['1.04'][::2], [1.45,1.63,1.90]):
        check(f'Percentile {p}', x, target, 2)
    for host, target in [('0.8',1.46),('2.0',2.21)]:
        check('Median at primary '+host, q[host][2], target, 2)
    print('PASS — zero drift at reported precision')


if __name__ == '__main__':
    main()
