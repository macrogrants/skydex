"""Covariance clones of one object, full model, resonant angle and distance from the EMB.

usage: clones.py SBDB_JSON N SEED CHUNK NCHUNK DIRECTION JD_END OUTDIR [massless] [A2=<au/d^2>]
Model: Sun, Mercury, Venus, Earth, Moon, Mars, Jupiter..Neptune, Pluto (DE440s states and GMs), IAS15,
solar GR (REBOUNDx 'gr'), asteroid clones as test particles drawn from the JPL covariance
(e, q, tp, node, peri, i at the covariance epoch). Clone 0 is the nominal orbit.
Optional: Earth and Moon massless (control), constant along-track drift standing in for Yarkovsky A2.
"""
import sys, os, json, time, numpy as np, reboundx
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qslib import *

a = sys.argv
path, N, seed, chunk, nchunk, direction, jd_end, outdir = a[1], int(a[2]), int(a[3]), int(a[4]), int(a[5]), int(a[6]), float(a[7]), a[8]
massless = ('earth', 'moon') if 'massless' in a[9:] else ()
A2 = 0.0
for x in a[9:]:
    if x.startswith('A2='): A2 = float(x[3:])
d = json.load(open(path)); o = d['orbit']; cv = o['covariance']
labels = cv['labels']; C = np.array(cv['data'], float)
el = {e['name']: float(e['value']) for e in cv['elements']}
nom = np.array([el[{'node': 'om', 'peri': 'w'}.get(l, l)] for l in labels])
ep = float(cv['epoch'])
draws = np.vstack([nom, np.random.default_rng(seed).multivariate_normal(nom, C, size=N, method='eigh')])
idx = np.arange(len(draws))[chunk::nchunk]
draws = draws[idx]
L = {l: draws[:, k] for k, l in enumerate(labels)}
aa = L['q'] / (1 - L['e']); M = np.degrees(np.sqrt(K2 / aa ** 3) * (ep - L['tp']))
pos, vel = kep2cart(aa, L['e'], L['i'], L['node'], L['peri'], M)
ps, vs = body_state('sun', ep)

sim = make_sim(ep, FULL_BODIES, massless)
rx = reboundx.Extras(sim)
gr = rx.load_force('gr'); rx.add_force(gr); gr.params['c'] = 299792.458 * 86400 / AU_KM
sim.particles[0].params['gr_source'] = 1
if A2:
    mof = rx.load_force('modify_orbits_forces'); rx.add_force(mof)
    mof.params['coordinates'] = reboundx.coordinates['PARTICLE']; sim.particles[0].params['primary'] = 1
NB = len(FULL_BODIES)
for p, v in zip(pos, vel):
    sim.add(m=0, x=p[0] + ps[0], y=p[1] + ps[1], z=p[2] + ps[2], vx=v[0] + vs[0], vy=v[1] + vs[1], vz=v[2] + vs[2])
    if A2:  # da/dt = 2*A2/n for a transverse acceleration A2 at 1 au
        n_ = np.sqrt(GMS / aa.mean() ** 3)
        sim.particles[sim.N - 1].params['tau_a'] = aa.mean() * n_ / (2 * A2)  # REBOUNDx: da/dt = +a/tau_a (checked)
IE, IM = FULL_BODIES.index('earth'), FULL_BODIES.index('moon')
ge, gm = GM['earth'], GM['moon']
dt = 5.0
nst = int(abs(jd_end - ep) / dt) + 1
Np = len(draws)
T = np.empty(nst); PHI = np.empty((nst, Np), np.float32); A = np.empty((nst, Np), np.float32)
DIST = np.empty((nst, Np), np.float32); E = np.empty((nst, Np), np.float32)
xyz = np.zeros((sim.N, 3)); vxyz = np.zeros((sim.N, 3))
t0 = time.time()
for k in range(nst):
    sim.integrate(direction * k * dt, exact_finish_time=1)
    sim.serialize_particle_data(xyz=xyz, vxvyvz=vxyz)
    emb = (xyz[IE] * ge + xyz[IM] * gm) / (ge + gm); vemb = (vxyz[IE] * ge + vxyz[IM] * gm) / (ge + gm)
    le, _, _, _ = cart2mlon((emb - xyz[0])[None], (vemb - vxyz[0])[None], GMS + GMB)
    la, aa_, ea, _ = cart2mlon(xyz[NB:] - xyz[0], vxyz[NB:] - vxyz[0], GMS)
    T[k] = ep + sim.t; PHI[k] = wrap(la - le[0]); A[k] = aa_; E[k] = ea
    DIST[k] = np.linalg.norm(xyz[NB:] - emb, axis=1)
tag = f"{d['object']['des'].replace(' ', '')}_{'ml_' if massless else ''}{'A2%+.0e_' % A2 if A2 else ''}c{chunk}_{'f' if direction > 0 else 'b'}"
np.savez_compressed(os.path.join(outdir, f'cl_{tag}.npz'), T=T, PHI=PHI, A=A, E=E, DIST=DIST, idx=idx, draws=draws, labels=np.array(labels))
print(tag, Np, f'{time.time() - t0:.0f}s', file=sys.stderr)
