"""Stage-1 screen: integrate every object (test particles) +/- T years with WHFast (dt = 4 d),
Sun + 8 planet systems from Horizons, and record phi = lambda - lambda_Mars and a every 10 yr.
usage: python3 screen.py states.npz out_prefix T_yr [mars_factor] [output_step_yr]"""
import sys, numpy as np, time
from multiprocessing import Pool
sys.path.insert(0, '.')
from common import make_sim, helio_elements, particle_arrays

PL = '../data/planets_2461200.5.json'
S = dict(np.load(sys.argv[1])); OUT = sys.argv[2]; T = float(sys.argv[3])
MF = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
N = len(S['pdes']); NCH = 4
chunks = np.array_split(np.arange(N), NCH)
STEP_YR = float(sys.argv[5]) if len(sys.argv) > 5 else 10.0

def job(arg):
    direction, ch = arg
    idx = chunks[ch]
    sim = make_sim(PL, mass_factor={'Mars': MF}, integrator='whfast', dt=4.0 * direction)
    sun = sim.particles[0]
    s0 = np.array([sun.x, sun.y, sun.z]); sv0 = np.array([sun.vx, sun.vy, sun.vz])  # copy: references go stale on realloc
    for k in idx:
        x = S['xyz'][k] + s0; v = S['v'][k] + sv0
        sim.add(m=0, x=x[0], y=x[1], z=x[2], vx=v[0], vy=v[1], vz=v[2])
    nout = int(T / STEP_YR) + 1
    phi = np.zeros((nout, len(idx)), np.float32); a = np.zeros_like(phi); e = np.zeros_like(phi); inc = np.zeros_like(phi)
    t0 = sim.t; tt = np.zeros(nout)
    for j in range(nout):
        sim.integrate(t0 + direction * j * STEP_YR * 365.25, exact_finish_time=0)
        xyz, vv, s0, sv = particle_arrays(sim)
        with np.errstate(all='ignore'):
            el = helio_elements(xyz[4:] - s0, vv[4:] - sv)
        phi[j] = (el['lam'][5:] - el['lam'][0]) % 360
        a[j] = el['a'][5:]; e[j] = el['e'][5:]; inc[j] = el['inc'][5:]
        tt[j] = (sim.t - t0) / 365.25
    return direction, ch, tt, phi, a, e, inc

if __name__ == '__main__':
    t0 = time.time()
    jobs = [(d, c) for d in (1, -1) for c in range(NCH)]
    with Pool(4) as p:
        res = p.map(job, jobs, chunksize=1)
    for d in (1, -1):
        rr = sorted([r for r in res if r[0] == d], key=lambda r: r[1])
        np.savez_compressed('%s_%s.npz' % (OUT, 'fwd' if d > 0 else 'bwd'), pdes=S['pdes'], t=rr[0][2],
                            phi=np.concatenate([r[3] for r in rr], 1), a=np.concatenate([r[4] for r in rr], 1),
                            e=np.concatenate([r[5] for r in rr], 1), inc=np.concatenate([r[6] for r in rr], 1))
    print('done', time.time() - t0)
