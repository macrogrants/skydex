"""Integrate test particles with Sun(+inner planets) + Jupiter, Saturn, Uranus, Neptune from DE440s.
Usage: screen.py states.npz out.npz T_yr sample_yr [dt_yr]
States: barycentric ecliptic J2000 (au, au/d) at jd0. Integrator TRACE (INTEG env to change).
MSCALE env, e.g. MSCALE=8:1e-6, scales a planet's mass (7 Uranus, 8 Neptune, 5 Jupiter) for control runs.
SEL env: comma-separated indices of particles to integrate.
Saves barycentric osculating a, e, inc, Om, w, M (mu = total mass) of particles and planets at each sample."""
import sys, os, numpy as np, rebound
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qslib as Q

inp, out, T, S = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
dt = float(sys.argv[5]) if len(sys.argv) > 5 else 0.1
D = np.load(inp, allow_pickle=True)
X = D['states']; jd0 = float(D['jd0']); names = D['names']
if os.environ.get('SEL'):
    idx = [int(s) for s in os.environ['SEL'].split(',')]; X = X[idx]; names = names[idx]
if os.environ.get('CHUNK'):  # CHUNK=k/n
    kc, nc = map(int, os.environ['CHUNK'].split('/'))
    idx = np.array_split(np.arange(len(X)), nc)[kc]; X = X[idx]; names = names[idx]
SLIM = bool(os.environ.get('SLIM'))
YR = 365.25
MS = {int(kv.split(':')[0]): float(kv.split(':')[1]) for kv in os.environ.get('MSCALE', '').split(',') if kv}
sim = rebound.Simulation(); sim.G = 1.0
inner = [10, 1, 2, 3, 4]
m_in = sum(Q.GM[b] for b in inner)
pin = sum(Q.GM[b] * Q.body(b, jd0)[0] for b in inner) / m_in
vin = sum(Q.GM[b] * Q.body(b, jd0)[1] for b in inner) / m_in
def add(m, p, v):
    sim.add(m=m * YR ** 2, x=p[0], y=p[1], z=p[2], vx=v[0] * YR, vy=v[1] * YR, vz=v[2] * YR)
add(m_in, pin, vin)
for b in (5, 6, 7, 8):
    p, v = Q.body(b, jd0); add(Q.GM[b] * MS.get(b, 1.0), p, v)
for c in X:
    add(0.0, c[:3], c[3:])
sim.N_active = 5; sim.testparticle_type = 0
# Centre-of-mass frame of the massive bodies (needed for control runs: a massless planet leaves the rest with net
# momentum). Done by hand so that a non-finite test-particle state cannot contaminate it.
ps_ = sim.particles; mt = sum(ps_[k].m for k in range(5))
cx = [sum(ps_[k].m * getattr(ps_[k], c) for k in range(5)) / mt for c in ('x', 'y', 'z', 'vx', 'vy', 'vz')]
for k in range(sim.N):
    for c, v0 in zip(('x', 'y', 'z', 'vx', 'vy', 'vz'), cx):
        setattr(ps_[k], c, getattr(ps_[k], c) - v0)
INTEG = os.environ.get('INTEG', 'trace')
sim.integrator = INTEG; sim.dt = dt if T > 0 else -dt
if INTEG == 'trace':
    sim.integrator.peri_mode = os.environ.get('PERI', 'PARTIAL_BS')
if INTEG == 'whfast':
    sim.integrator.safe_mode = 0; sim.integrator.corrector = 11
N = sim.N
mu_tot = sum(sim.particles[k].m for k in range(5))  # masses actually in the model
ns = int(round(abs(T) / S)); sign = 1.0 if T > 0 else -1.0
QQ = ('a', 'e', 'inc', 'lam') if SLIM else ('a', 'e', 'inc', 'Om', 'w', 'M')
R = {q: np.zeros((ns + 1, N), np.float32) for q in QQ}
buf = np.zeros((N, 3)); vb = np.zeros((N, 3))
def snap(s):
    sim.serialize_particle_data(xyz=buf, vxvyvz=vb)
    el = Q.elements(buf.copy(), vb.copy(), np.full(N, mu_tot))
    if SLIM:
        a, e, inc, Om, w, M = el
        R['a'][s] = a; R['e'][s] = e; R['inc'][s] = inc; R['lam'][s] = (Om + w + M) % (2 * np.pi)
    else:
        for q, v in zip(('a', 'e', 'inc', 'Om', 'w', 'M'), el):
            R[q][s] = v
snap(0)
for s in range(ns):
    sim.integrate(sign * (s + 1) * S, exact_finish_time=0)
    snap(s + 1)
    if s % max(1, ns // 10) == 0:
        print(f"{sim.t:.0f} yr", flush=True)
np.savez_compressed(out, t=sign * S * np.arange(ns + 1), names=names, mscale=str(MS), **R)
print('done')
