"""Covariance clones of one object, IAS15 (Sun + 8 planet-system barycentres from JPL
Horizons at the covariance epoch), integrated to TEND; Jovicentric r, r-dot, E logged every
2 days inside [W0, W1] and classified with the tccount criteria.

usage: clones.py SBDB_JSON OUT_NPZ NCLONE TEND_JD W0_JD W1_JD [jupiter0]
   jupiter0: control run with Jupiter's mass set to zero (planet still moves on its orbit)
"""
import sys, os, json, numpy as np, rebound
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hz
GM_SUN = 1.32712440041279419e11
GM = {'1': 22031.868551, '2': 324858.592, '3': 403503.235625, '4': 42828.375816,
      '5': 126712764.1, '6': 37940584.8418, '7': 5794556.4, '8': 6836527.10058}
MUJ = 2.9591220828559115e-4 * GM['5'] / GM_SUN
RH = 0.35483

src, out, nclone, tend, w0, w1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
jup0 = len(sys.argv) > 7 and sys.argv[7] == 'jupiter0'
jup0at = float(sys.argv[7].split(':')[1]) if len(sys.argv) > 7 and sys.argv[7].startswith('jupiter0at:') else None
d = json.load(open(src))
cov = d['orbit']['covariance']
lab = cov['labels']
mean = np.array([float(e['value']) for e in cov['elements']])
C = np.array(cov['data'], dtype=float)
ep = float(cov['epoch'])
rng = np.random.default_rng(20261215)
X = np.vstack([mean, rng.multivariate_normal(mean, C, size=nclone)])

sim = rebound.Simulation(); sim.units = ('day', 'AU', 'Msun')
x = hz.vec('10', ep); sim.add(m=1.0, x=x[0], y=x[1], z=x[2], vx=x[3], vy=x[4], vz=x[5])
for pid in '12345678':
    x = hz.vec(pid, ep)
    m = GM[pid] / GM_SUN
    if jup0 and pid == '5':
        m = 0.0
    sim.add(m=m, x=x[0], y=x[1], z=x[2], vx=x[3], vy=x[4], vz=x[5])
sim.N_active = 9; sim.testparticle_type = 0; sim.t = ep
sun = sim.particles[0]
for row in X:
    el = dict(zip(lab, row))
    e, q = el['e'], el['q']; a = q / (1 - e)
    M = np.sqrt(sim.G / a ** 3) * (ep - el['tp'])
    sim.add(primary=sim.particles[0], m=0., a=a, e=e, inc=np.radians(el['i']), Omega=np.radians(el['node']),
            omega=np.radians(el['peri']), M=M)
sim.integrator = 'ias15'
sim.dt = 2.0 if tend > ep else -2.0
sgn = 1 if tend > ep else -1
N = sim.N
ts, R, RD, E = [], [], [], []
step = 2.0
lo, hi = min(w0, w1), max(w0, w1)
# integrate to window start fast (sparser outputs), then 2-day outputs in window
start = w0 if sgn > 0 else w1
if sgn * (start - sim.t) < 0:
    start = sim.t
else:
    if jup0at is not None:
        sim.integrate(jup0at, exact_finish_time=1); sim.particles[5].m = 0.0
        print('Jupiter mass set to 0 at', sim.t)
    sim.integrate(start, exact_finish_time=1)
t = start
end = hi if sgn > 0 else lo
while sgn * (end - t) > 0:
    t += sgn * step
    sim.integrate(t, exact_finish_time=1)
    xyz = np.zeros((N, 3)); v = np.zeros((N, 3))
    sim.serialize_particle_data(xyz=xyz, vxvyvz=v)
    dx = xyz[9:] - xyz[5]; dv = v[9:] - v[5]
    r = np.sqrt((dx * dx).sum(1))
    ts.append(t); R.append(r.astype(np.float32)); RD.append(((dx * dv).sum(1) / r).astype(np.float32))
    E.append((0.5 * (dv * dv).sum(1) - MUJ / r).astype(np.float32))
Jp = sim.particles[5]
chk = np.array([((p.x-Jp.x)**2+(p.y-Jp.y)**2+(p.z-Jp.z)**2)**.5 for p in sim.particles[9:]])
print('serialize-vs-attr max diff', np.abs(chk - R[-1]).max(), chk[:12].round(4), R[-1][:12].round(4))
ts = np.array(ts); R = np.array(R); RD = np.array(RD); E = np.array(E)
o = np.argsort(ts); ts, R, RD, E = ts[o], R[o], RD[o], E[o]
np.savez_compressed(out, t=ts, r=R, rdot=RD, E=E, X=X, labels=lab, epoch=ep)
print('done', out, R.shape)
