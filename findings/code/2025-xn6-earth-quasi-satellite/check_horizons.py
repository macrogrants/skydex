"""Compare the nominal orbit (clone 0) in this model with JPL Horizons barycentric ecliptic vectors.
usage: check_horizons.py SBDB_JSON HORIZONS_VEC_TXT"""
import sys, os, json, numpy as np, reboundx
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qslib import *
d = json.load(open(sys.argv[1])); cv = d['orbit']['covariance']
el = {e['name']: float(e['value']) for e in cv['elements']}; ep = float(cv['epoch'])
txt = open(sys.argv[2]).read().split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
hz = [(float(l.split(',')[0]), np.array([float(x) for x in l.split(',')[2:5]])) for l in txt]
a = el['q'] / (1 - el['e']); M = np.degrees(np.sqrt(K2 / a ** 3) * (ep - el['tp']))
p, v = kep2cart(a, el['e'], el['i'], el['om'], el['w'], M); ps, vs = body_state('sun', ep)
for model in ('full', 'screen'):
    sim = make_sim(ep, FULL_BODIES if model == 'full' else SCREEN_BODIES)
    if model == 'full':
        rx = reboundx.Extras(sim); gr = rx.load_force('gr'); rx.add_force(gr); gr.params['c'] = 299792.458 * 86400 / AU_KM
        sim.particles[0].params['gr_source'] = 1
    sim.add(m=0, x=p[0][0] + ps[0], y=p[0][1] + ps[1], z=p[0][2] + ps[2], vx=v[0][0] + vs[0], vy=v[0][1] + vs[1], vz=v[0][2] + vs[2])
    for jd, x in hz:
        sim.integrate(jd - ep, exact_finish_time=1)
        q = np.array(sim.particles[sim.N - 1].xyz)
        print(model, jd, f'{np.linalg.norm(q - x):.2e} au')
