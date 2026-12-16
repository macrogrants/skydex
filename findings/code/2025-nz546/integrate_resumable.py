"""Long-term integration of orbit clones with the giant planets (WHFast).
Usage: integrate.py fitjson fitname nclones shard nshard tmax_yr dt_yr win_yr out.npz [--seed s]
Records per window: mean a, e, i; min/max/mean of phi = lambda - lambda_N (deg, wrapped 0-360);
whether phi circulated (covered all 360 in 10-deg bins) and a 'resonant angle' for given p:q option.
"""
import sys, json, os, time, numpy as np, rebound
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
os.environ.setdefault("RTP_DATA", "./data")
from tnolib import core
from tnolib.nbody import GM
fitjson, fitname, ncl, shard, nshard, tmax, dt_yr, win, out = sys.argv[1:10]
ncl, shard, nshard, tmax, dt_yr, win = int(ncl), int(shard), int(nshard), float(tmax), float(dt_yr), float(win)
sample = float(os.environ.get('SAMPLE_YR', '100'))
F = json.load(open(fitjson))[fitname]
x = np.array(F['state']); cov = np.array(F['cov']); jd0 = F['jd0']
rng = np.random.default_rng(int(os.environ.get('SEED', '11')))
C = np.vstack([x, rng.multivariate_normal(x, cov, ncl)])
ids = np.arange(len(C))[shard::nshard]; C = C[ids]
# ecliptic rotation (equatorial -> ecliptic J2000)
eps = np.radians(84381.448 / 3600)
Rx = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
YR = 365.25
k = core.kernel()
sim = rebound.Simulation(); sim.G = 1.0
# Sun + inner planets combined at the inner-system barycentre
inner = [10, 1, 2, 3, 4]
m_in = sum(GM[b] for b in inner)
pin = sum(GM[b] * k[0, b].compute_and_differentiate(jd0)[0] for b in inner) / m_in / core.AU_KM
vin = sum(GM[b] * k[0, b].compute_and_differentiate(jd0)[1] for b in inner) / m_in / core.AU_KM
def add(m, p, v):
    p = Rx @ p; v = Rx @ v * YR  # units: au, yr
    sim.add(m=m * YR ** 2, x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
add(m_in, pin, vin)
for b in (5, 6, 7, 8):
    p, v = k[0, b].compute_and_differentiate(jd0); add(GM[b], p / core.AU_KM, v / core.AU_KM)
for c in C:
    add(0.0, c[:3], c[3:])
sim.N_active = 5; sim.testparticle_type = 0
sim.integrator = "whfast"; sim.dt = dt_yr
sim.ri_whfast.safe_mode = 0; sim.ri_whfast.corrector = 11
sim.move_to_com()
mu = sim.particles[0].m
N = sim.N
def elems():
    buf = np.zeros((N, 3)); vb = np.zeros((N, 3))
    sim.serialize_particle_data(xyz=buf, vxvyvz=vb)
    r = buf - buf[0]; v = vb - vb[0]
    mus = mu + np.array([p.m for p in sim.particles])
    rn = np.linalg.norm(r, axis=1); v2 = np.sum(v * v, axis=1)
    a = 1 / (2 / np.maximum(rn, 1e-12) - v2 / mus)
    h = np.cross(r, v); hn = np.linalg.norm(h, axis=1)
    inc = np.degrees(np.arccos(np.clip(h[:, 2] / np.maximum(hn, 1e-30), -1, 1)))
    ev = np.cross(v, h) / mus[:, None] - r / np.maximum(rn, 1e-12)[:, None]
    e = np.linalg.norm(ev, axis=1)
    Om = np.arctan2(h[:, 0], -h[:, 1])
    # true longitude and mean longitude
    theta_long = np.arctan2(r[:, 1], r[:, 0])  # approx true longitude (in-plane for low i corrected below)
    # exact: lambda = Omega + omega + M ; compute via eccentric anomaly
    cosE = (1 - rn / a) / np.where(e > 1e-12, e, 1e-12)
    sinE = np.sum(r * v, axis=1) / np.sqrt(np.abs(mus * a)) / np.where(e > 1e-12, e, 1e-12)
    E = np.arctan2(sinE, cosE); M = E - e * np.sin(E)
    # varpi = Omega + omega; omega from node vector and e vector
    n = np.stack([-h[:, 1], h[:, 0], np.zeros(N)], axis=1); nn = np.linalg.norm(n, axis=1)
    cw = np.sum(n * ev, axis=1) / np.maximum(nn * e, 1e-30)
    w = np.arccos(np.clip(cw, -1, 1)); w = np.where(ev[:, 2] < 0, 2 * np.pi - w, w)
    lam = (Om + w + M) % (2 * np.pi)
    return a, e, inc, np.degrees(lam), np.degrees(Om) % 360, np.degrees(w) % 360
nw = int(round(tmax / win)); spw = int(round(win / sample))
rec = {k_: np.full((nw, len(C)), np.nan, np.float32) for k_ in ('a', 'e', 'i', 'phimin', 'phimax', 'phimean', 'amin', 'amax', 'qmin')}
circ = np.zeros((nw, len(C)), bool)
alive = np.ones(len(C), bool); t_esc = np.full(len(C), np.nan)
fine = None
if os.environ.get('FINE_YR'):
    fine_until = float(os.environ['FINE_YR']); nf = int(fine_until / sample)
    fine = {k_: np.zeros((nf, len(C)), np.float32) for k_ in ('a', 'e', 'i', 'phi', 'node', 'peri')}
t0w = time.time(); step = 0
ck = out + '.ckpt'; w_start = 0
if os.path.exists(ck + '.npz') and os.path.exists(ck + '.bin'):
    Z = np.load(ck + '.npz'); w_start = int(Z['w_next'])
    sim = rebound.Simulation(ck + '.bin'); sim.ri_whfast.safe_mode = 0; sim.ri_whfast.corrector = 11
    for k_ in rec: rec[k_][:w_start] = Z[k_][:w_start]
    circ[:w_start] = Z['circ'][:w_start]; alive = Z['alive'].copy(); t_esc = Z['t_esc'].copy()
    print(f'resumed at window {w_start}, t={sim.t/1e6:.2f} Myr', flush=True)
CKPT = int(os.environ.get('CKPT', '10'))
for w_ in range(w_start, nw):
    A = []; Ee = []; I = []; P = []
    for s in range(spw):
        sim.integrate((w_ * spw + s + 1) * sample, exact_finish_time=0)
        a, e, inc, lam, Om, om = elems()
        phi = (lam[5:] - lam[4]) % 360
        at = a[5:]
        bad = (~np.isfinite(at)) | (at < 0) | (at > 1000) | (e[5:] >= 1)
        newly = bad & alive
        t_esc[newly] = sim.t; alive &= ~bad
        A.append(at); Ee.append(e[5:]); I.append(inc[5:]); P.append(phi)
        if fine is not None and step < fine['a'].shape[0]:
            fine['a'][step] = at; fine['e'][step] = e[5:]; fine['i'][step] = inc[5:]; fine['phi'][step] = phi
            fine['node'][step] = Om[5:]; fine['peri'][step] = om[5:]
        step += 1
    A = np.array(A); P = np.array(P); Ee = np.array(Ee); I = np.array(I)
    rec['a'][w_] = A.mean(0); rec['e'][w_] = Ee.mean(0); rec['i'][w_] = I.mean(0)
    rec['amin'][w_] = A.min(0); rec['amax'][w_] = A.max(0); rec['qmin'][w_] = (A * (1 - Ee)).min(0)
    rec['phimin'][w_] = P.min(0); rec['phimax'][w_] = P.max(0)
    rec['phimean'][w_] = np.degrees(np.angle(np.mean(np.exp(1j * np.radians(P)), axis=0))) % 360
    occ = np.zeros((36, len(C)), bool)
    for j in range(len(C)): occ[(P[:, j] // 10).astype(int) % 36, j] = True
    circ[w_] = occ.all(0)
    for k_ in rec: rec[k_][w_, ~alive] = np.nan
    if (w_ + 1) % CKPT == 0:
        sim.save_to_file(ck + '.bin.tmp'); np.savez(ck + '.tmp.npz', w_next=w_ + 1, alive=alive, t_esc=t_esc, circ=circ, **rec)
        os.replace(ck + '.bin.tmp', ck + '.bin'); os.replace(ck + '.tmp.npz', ck + '.npz')
    if w_ % max(1, nw // 50) == 0:
        print(f't={sim.t/1e6:.2f} Myr alive {alive.sum()}/{len(C)} wall {time.time()-t0w:.0f}s', flush=True)
        np.savez(out, ids=ids, t_esc=t_esc, circ=circ[:w_ + 1], **{k_: v[:w_ + 1] for k_, v in rec.items()}, **({('fine_' + k_): v for k_, v in fine.items()} if fine else {}))
np.savez(out, ids=ids, t_esc=t_esc, circ=circ, **rec, **({('fine_' + k_): v for k_, v in fine.items()} if fine else {}))
print('done', time.time() - t0w)
