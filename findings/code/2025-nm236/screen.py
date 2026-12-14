"""Screen orbits for 1:1 resonance with Jupiter, Saturn, Uranus, Neptune.
Input: CSV with name, state (bary ICRF au, au/d) at jd0 = 2461200.5 TDB, or generated from MPCORB lines.
Integrates Sun(+inner) + J S U N + test particles (WHFast, dt 0.25 yr) for T years, sampling every S yr.
Saves per-particle sampled a, e, inc, lambda, Omega, omega and planet lambdas.
Usage: screen.py states.npz out.npz T_yr sample_yr [dt_yr]
"""
import sys, os, numpy as np, rebound
os.environ.setdefault("RTP_DATA", "./data")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tnolib import core
from tnolib.nbody import GM

inp, out, T, S = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
dt = float(sys.argv[5]) if len(sys.argv) > 5 else 0.25
D = np.load(inp, allow_pickle=True)
X = D['states']; jd0 = float(D['jd0'])
eps = np.radians(84381.448 / 3600)
Rx = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
YR = 365.25
k = core.kernel()
sim = rebound.Simulation(); sim.G = 1.0
inner = [10, 1, 2, 3, 4]
m_in = sum(GM[b] for b in inner)
pin = sum(GM[b] * k[0, b].compute_and_differentiate(jd0)[0] for b in inner) / m_in / core.AU_KM
vin = sum(GM[b] * k[0, b].compute_and_differentiate(jd0)[1] for b in inner) / m_in / core.AU_KM
def add(m, p, v):
    p = Rx @ p; v = Rx @ v * YR
    sim.add(m=m * YR ** 2, x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
add(m_in, pin, vin)
for b in (5, 6, 7, 8):
    p, v = k[0, b].compute_and_differentiate(jd0); add(GM[b], p / core.AU_KM, v / core.AU_KM)
for c in X:
    add(0.0, c[:3], c[3:])
sim.N_active = 5; sim.testparticle_type = 0
INTEG = os.environ.get('INTEG', 'whfast')
sim.integrator = INTEG; sim.dt = dt
if INTEG == 'whfast':
    sim.ri_whfast.safe_mode = 0; sim.ri_whfast.corrector = 11
sim.move_to_com()
mu = sim.particles[0].m
N = sim.N
sign = 1.0 if T > 0 else -1.0
if sign < 0:
    sim.dt = -dt
def elems():
    buf = np.zeros((N, 3)); vb = np.zeros((N, 3))
    sim.serialize_particle_data(xyz=buf, vxvyvz=vb)
    r = buf - buf[0]; v = vb - vb[0]
    mus = mu + np.array([p.m for p in sim.particles])
    rn = np.linalg.norm(r, axis=1); v2 = np.sum(v * v, axis=1)
    a = 1 / (2 / np.maximum(rn, 1e-12) - v2 / mus)
    h = np.cross(r, v); hn = np.linalg.norm(h, axis=1)
    inc = np.arccos(np.clip(h[:, 2] / np.maximum(hn, 1e-30), -1, 1))
    ev = np.cross(v, h) / mus[:, None] - r / np.maximum(rn, 1e-12)[:, None]
    e = np.linalg.norm(ev, axis=1)
    Om = np.arctan2(h[:, 0], -h[:, 1])
    ee = np.where(e > 1e-12, e, 1e-12)
    cosE = (1 - rn / a) / ee
    sinE = np.sum(r * v, axis=1) / np.sqrt(np.abs(mus * a)) / ee
    E = np.arctan2(sinE, cosE); M = E - e * np.sin(E)
    n = np.stack([-h[:, 1], h[:, 0], np.zeros(N)], axis=1); nn = np.linalg.norm(n, axis=1)
    cw = np.sum(n * ev, axis=1) / np.maximum(nn * ee, 1e-30)
    w = np.arccos(np.clip(cw, -1, 1)); w = np.where(ev[:, 2] < 0, 2 * np.pi - w, w)
    return a, e, inc, M % (2 * np.pi), Om % (2 * np.pi), w % (2 * np.pi), rn
ns = int(round(abs(T) / S))
R = {q: np.zeros((ns, N), np.float32) for q in ('a', 'e', 'inc', 'M', 'Om', 'w', 'r')}
for s in range(ns):
    sim.integrate(sign * (s + 1) * S, exact_finish_time=0)
    for q, v in zip(('a', 'e', 'inc', 'M', 'Om', 'w', 'r'), elems()):
        R[q][s] = v
    if s % max(1, ns // 20) == 0:
        print(f"{sim.t:.0f} yr", flush=True)
np.savez_compressed(out, t=sign * S * (np.arange(ns) + 1), names=D['names'], **R)
print('done')
