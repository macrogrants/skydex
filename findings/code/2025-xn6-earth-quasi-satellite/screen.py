"""Screen catalogued asteroids for Earth quasi-satellite episodes (nominal orbits).

usage: screen.py SBDB_JSON CHUNK NCHUNK DIRECTION YEARS OUTDIR [massless]
Model: Sun, Mercury, Venus, Earth-Moon barycentre, Mars, Jupiter..Neptune (DE440s), IAS15,
asteroids as test particles. Samples every 10 d the resonant angle lambda - lambda_EMB
(heliocentric ecliptic mean longitudes), a, and distance to the EMB.
"""
import sys, os, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qslib import *

path, chunk, nchunk, direction, years, outdir = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
massless = ('emb',) if (len(sys.argv) > 7 and sys.argv[7] == 'massless') else ()
d = json.load(open(path)); F = d['fields']
rows = [dict(zip(F, r)) for r in d['data']]
rows = rows[chunk::nchunk]
IE = SCREEN_BODIES.index('emb')


def state_at_jd0(r):
    a, e, i, om, w, ma = (float(r[k]) for k in ('a', 'e', 'i', 'om', 'w', 'ma'))
    ep = float(r['epoch'])
    p, v = kep2cart(a, e, i, om, w, ma)
    ps, vs = body_state('sun', ep)
    p, v = p[0] + ps, v[0] + vs
    if abs(ep - JD0) < 1e-6:
        return p, v
    sim = make_sim(ep, SCREEN_BODIES, massless)
    sim.add(m=0, x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
    sim.integrate(JD0 - ep, exact_finish_time=1)
    q = sim.particles[sim.N - 1]
    return np.array(q.xyz), np.array(q.vxyz)

t0 = time.time()
states = [state_at_jd0(r) for r in rows]
sim = make_sim(JD0, SCREEN_BODIES, massless)
for p, v in states:
    sim.add(m=0, x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
NB = len(SCREEN_BODIES); N = len(rows)
dt = 10.0
nst = int(years * 365.25 / dt) + 1
T = np.empty(nst); PHI = np.empty((nst, N), np.float32); A = np.empty((nst, N), np.float32)
DIST = np.empty((nst, N), np.float32); E = np.empty((nst, N), np.float32)
xyz = np.zeros((sim.N, 3)); vxyz = np.zeros((sim.N, 3))
mu_e = GMS + GMB
for k in range(nst):
    sim.integrate(direction * k * dt, exact_finish_time=1)
    sim.serialize_particle_data(xyz=xyz, vxvyvz=vxyz)
    ps, vs = xyz[0], vxyz[0]
    le, ae, _, _ = cart2mlon((xyz[IE] - ps)[None], (vxyz[IE] - vs)[None], mu_e)
    la, aa, ea, _ = cart2mlon(xyz[NB:] - ps, vxyz[NB:] - vs, GMS)
    T[k] = JD0 + sim.t
    PHI[k] = wrap(la - le[0]); A[k] = aa; E[k] = ea
    DIST[k] = np.linalg.norm(xyz[NB:] - xyz[IE], axis=1)
tag = f"{'ml_' if massless else ''}c{chunk:02d}_{'f' if direction > 0 else 'b'}"
np.savez_compressed(os.path.join(outdir, f'scr_{tag}.npz'), T=T, PHI=PHI, A=A, E=E, DIST=DIST,
                    des=np.array([r['pdes'] for r in rows]))
print(tag, N, 'objects', f'{time.time() - t0:.0f}s', file=sys.stderr)
