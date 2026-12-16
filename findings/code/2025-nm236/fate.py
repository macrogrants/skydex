"""Long-term fate of clones of 2025 NM236.
Sun(+inner planets) + J S U N + test particles, REBOUND TRACE, ecliptic J2000, units au, yr, G=1 (masses scaled).
Removes particles beyond 1000 au of the barycentre (ejection/Oort cloud) or within 0.1 au of the Sun. Saves a, e, inc, q every S years,
plus removal time and reason. Checkpoints with a simulation archive so it can resume.
Usage: fate.py clones.npz first last T_yr S_yr dt_yr out.npz
"""
import sys, os, numpy as np, rebound
os.environ.setdefault("RTP_DATA", "./data")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tnolib import core
from tnolib.nbody import GM
inp, i0, i1, T, S, dt, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), sys.argv[7]
D = np.load(inp, allow_pickle=True); X = D['states'][i0:i1]; jd0 = float(D['jd0']); names = D['names'][i0:i1]
K = len(X)
ckpt = out + ".ckpt.npz"
eps = np.radians(84381.448 / 3600)
Rx = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
YR = 365.25
sign = 1.0 if T > 0 else -1.0
def build():
    k = core.kernel()
    sim = rebound.Simulation(); sim.G = 1.0
    inner = [10, 1, 2, 3, 4]
    m_in = sum(GM[b] for b in inner)
    pin = sum(GM[b] * k[0, b].compute_and_differentiate(jd0)[0] for b in inner) / m_in / core.AU_KM
    vin = sum(GM[b] * k[0, b].compute_and_differentiate(jd0)[1] for b in inner) / m_in / core.AU_KM
    def add(m, p, v, h):
        p = Rx @ p; v = Rx @ v * YR
        sim.add(m=m * YR ** 2, x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2], hash=h)
    add(m_in, pin, vin, 1)
    for b in (5, 6, 7, 8):
        p, v = k[0, b].compute_and_differentiate(jd0); add(GM[b], p / core.AU_KM, v / core.AU_KM, 1 + b)
    for j, c in enumerate(X):
        add(0.0, c[:3], c[3:], 100 + j)
    sim.N_active = 5; sim.testparticle_type = 0
    sim.move_to_com()
    return sim
def setup(sim):
    sim.integrator = os.environ.get("INTEG", "trace"); sim.dt = sign * dt
    sim.exit_max_distance = 1000.0
ns = int(round(abs(T) / S))
A = np.full((4, ns, K), np.nan, np.float32)   # a, e, inc, q (heliocentric)
rem_t = np.full(K, np.nan); rem_why = np.zeros(K, int)  # 1 = beyond 1000 au, 2 = within 0.1 au of Sun
s0 = 0
if os.path.exists(ckpt) and os.path.exists(ckpt + ".bin"):
    C = np.load(ckpt); A = C['A']; rem_t = C['rem_t']; rem_why = C['rem_why']; s0 = int(C['s'])
    sim = rebound.Simulation(ckpt + ".bin")
    print("resumed at", s0, sim.t, flush=True)
else:
    sim = build()
setup(sim)
def idx_of(h):
    return h - 100
def state():
    N = sim.N; xyz = np.zeros((N, 3)); v = np.zeros((N, 3)); h = np.zeros(N, dtype="uint32")
    sim.serialize_particle_data(xyz=xyz, vxvyvz=v, hash=h)
    return xyz, v, h
def remove_mask(mask, h, why):
    for n in sorted(np.where(mask)[0], reverse=True):
        if n < 5: continue
        j = int(h[n]) - 100; rem_t[j] = sim.t; rem_why[j] = why
        sim.remove(index=int(n))
def helio(xyz, v):
    mu = sim.particles[0].m
    r = xyz - xyz[0]; u = v - v[0]
    rn = np.linalg.norm(r, axis=1); v2 = np.sum(u * u, axis=1)
    a = 1 / (2 / np.maximum(rn, 1e-12) - v2 / mu)
    hv = np.cross(r, u); hn = np.linalg.norm(hv, axis=1)
    inc = np.arccos(np.clip(hv[:, 2] / np.maximum(hn, 1e-30), -1, 1))
    ev = np.cross(u, hv) / mu - r / np.maximum(rn, 1e-12)[:, None]
    e = np.linalg.norm(ev, axis=1)
    q = hn ** 2 / mu / (1 + e)
    return rn, a, e, inc, q
import time; t0 = time.time()
for s in range(s0, ns):
    tgt = sign * (s + 1) * S
    while True:
        try:
            sim.integrate(tgt, exact_finish_time=0); break
        except rebound.Escape:
            xyz, v, h = state(); ro = np.linalg.norm(xyz, axis=1)   # REBOUND measures exit distance from the origin
            remove_mask(ro >= 0.999 * sim.exit_max_distance, h, 1)
    xyz, v, h = state(); rn = np.linalg.norm(xyz - xyz[0], axis=1)
    if (rn[5:] < 0.1).any():
        remove_mask(rn < 0.1, h, 2); xyz, v, h = state()
    if sim.N <= 5:
        break
    rn, a, e, inc, q = helio(xyz, v)
    j = h[5:].astype(int) - 100
    A[0, s, j] = a[5:]; A[1, s, j] = e[5:]; A[2, s, j] = inc[5:]; A[3, s, j] = q[5:]
    if (s + 1) % 1000 == 0 or s == ns - 1:
        np.savez(ckpt, A=A, rem_t=rem_t, rem_why=rem_why, s=s + 1)
        sim.save_to_file(ckpt + ".bin", delete_file=True)
        print(f"{sim.t/1e6:.2f} Myr alive {sim.N-5}/{K} wall {time.time()-t0:.0f}s", flush=True)
np.savez_compressed(out, t=sign * S * (np.arange(ns) + 1), names=names, a=A[0], e=A[1], inc=A[2], q=A[3], rem_t=rem_t, rem_why=rem_why)
print("done", flush=True)
