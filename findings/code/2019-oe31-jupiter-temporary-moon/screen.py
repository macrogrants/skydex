"""Coarse screen for Jupiter close approaches (WHFast, all 8 planets, test particles).

usage: screen.py stage DATA OUT        -> stage all SBDB orbits to T0, save OUT/t0.npz
       screen.py run OUT fwd|bwd TEND  -> integrate from T0 to TEND, log Jupiter approaches

Logged at every output (every 3rd step): particles with Jovicentric distance < 1.5 R_H,
with Jovicentric two-body energy. Planet states from JPL Horizons (DE441) barycentric
ecliptic J2000; masses are planet-system GMs.
"""
import json, sys, os, time, numpy as np, rebound
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hz

T0 = 2461400.5
GM_SUN = 1.32712440041279419e11
GM = {'1': 22031.868551, '2': 324858.592, '3': 403503.235625, '4': 42828.375816,
      '5': 126712764.1, '6': 37940584.8418, '7': 5794556.4, '8': 6836527.10058}
RH = 5.2026 * (GM['5'] / GM_SUN / 3) ** (1 / 3)   # 0.3548 au
RLOG = 1.5 * RH
DT = 4.0
NOUT = 3


def planets(jd):
    sim = rebound.Simulation()
    sim.units = ('day', 'AU', 'Msun')
    x = hz.vec('10', jd); sim.add(m=1.0, x=x[0], y=x[1], z=x[2], vx=x[3], vy=x[4], vz=x[5])
    for pid in '12345678':
        x = hz.vec(pid, jd)
        sim.add(m=GM[pid] / GM_SUN, x=x[0], y=x[1], z=x[2], vx=x[3], vy=x[4], vz=x[5])
    sim.N_active = 9
    sim.testparticle_type = 0
    sim.t = jd
    return sim


def setup(sim, dt):
    sim.integrator = 'whfast'
    sim.dt = dt


class Logger:
    def __init__(self, path):
        self.f = open(path, 'w')
        self.muJ = None

    def log(self, sim, ids):
        N = sim.N
        xyz = np.zeros((N, 3)); v = np.zeros((N, 3))
        sim.serialize_particle_data(xyz=xyz, vxvyvz=v)
        dx = xyz[9:] - xyz[5]; dv = v[9:] - v[5]
        r = np.sqrt((dx * dx).sum(1))
        k = np.nonzero(r < RLOG)[0]
        if len(k):
            mu = sim.G * sim.particles[5].m
            E = 0.5 * (dv[k] ** 2).sum(1) - mu / r[k]
            for j, rr, ee in zip(k, r[k], E):
                self.f.write(f'{ids[j]} {sim.t:.2f} {rr:.5f} {ee:.4e}\n')


def elems_to_add(sim, rec, t):
    e = float(rec['e']); q = float(rec['q'])
    a = q / (1 - e)
    n = np.sqrt(sim.G / a ** 3)
    M = n * (t - float(rec['tp']))
    sim.add(primary=sim.particles[0], m=0., a=a, e=e, inc=np.radians(float(rec['i'])),
            Omega=np.radians(float(rec['om'])), omega=np.radians(float(rec['w'])), M=M)


def stage(DATA, OUT):
    rows = []
    for k in 'ac':
        d = json.load(open(f'{DATA}/sbdb_{k}.json'))
        for r in d['data']:
            rec = dict(zip(d['fields'], r)); rec['kind'] = k
            if float(rec['epoch']) < 2433282.5 or float(rec['e']) >= 1:
                continue
            rows.append(rec)
    rows.sort(key=lambda r: float(r['epoch']))
    t_start = float(rows[0]['epoch'])
    sim = planets(t_start)
    setup(sim, DT)
    ids = []
    lg = Logger(f'{OUT}/stage_log.txt')
    i = 0; t = t_start; step = DT * NOUT; t0w = time.time()
    while i < len(rows):
        # add everything with epoch within half an output interval of t, at exact 2-body phase
        while i < len(rows) and float(rows[i]['epoch']) <= t + step / 2:
            elems_to_add(sim, rows[i], t); ids.append(i); i += 1
        if i >= len(rows):
            break
        t += step
        sim.integrate(t, exact_finish_time=0); t = sim.t
        lg.log(sim, ids)
    sim.integrate(T0, exact_finish_time=1)
    N = sim.N
    xyz = np.zeros((N, 3)); v = np.zeros((N, 3))
    sim.serialize_particle_data(xyz=xyz, vxvyvz=v)
    np.savez(f'{OUT}/t0.npz', xyz=xyz, v=v, m=np.array([p.m for p in sim.particles]), t=sim.t)
    json.dump([{k: rows[j][k] for k in ('full_name', 'pdes', 'kind', 'epoch', 'condition_code', 'n_obs_used', 'data_arc', 'a', 'e', 'i', 'moid_jup', 't_jup', 'A1', 'A2')} for j in ids],
              open(f'{OUT}/t0_names.json', 'w'))
    print('staged', N - 9, 'in', time.time() - t0w, 's; t =', sim.t)


def run(OUT, direction, tend):
    d = np.load(f'{OUT}/t0.npz')
    sim = rebound.Simulation(); sim.units = ('day', 'AU', 'Msun')
    for k in range(len(d['m'])):
        x = d['xyz'][k]; v = d['v'][k]
        sim.add(m=float(d['m'][k]), x=x[0], y=x[1], z=x[2], vx=v[0], vy=v[1], vz=v[2])
    sim.N_active = 9; sim.testparticle_type = 0; sim.t = float(d['t'])
    sgn = 1 if direction == 'fwd' else -1
    setup(sim, sgn * DT)
    ids = list(range(sim.N - 9))
    lg = Logger(f'{OUT}/{direction}_log.txt')
    step = sgn * DT * NOUT; t0w = time.time(); nxt = 0
    while sgn * (sim.t - tend) < 0:
        sim.integrate(sim.t + step, exact_finish_time=0)
        lg.log(sim, ids)
        yr = 2000 + (sim.t - 2451545) / 365.25
        if time.time() - t0w > nxt:
            print(f'{direction} {yr:.1f} {time.time()-t0w:.0f}s', flush=True); nxt += 60
    lg.f.close()
    print('done', direction, time.time() - t0w)


if __name__ == '__main__':
    if sys.argv[1] == 'stage':
        stage(sys.argv[2], sys.argv[3])
    else:
        run(sys.argv[2], sys.argv[3], float(sys.argv[4]))
