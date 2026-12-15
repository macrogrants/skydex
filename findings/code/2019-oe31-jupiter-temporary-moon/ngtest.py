"""Non-gravitational sensitivity for the nominal 2019 OE31 orbit: Marsden-type A1/A2
with the g(r) law JPL fits to the active quasi-Hilda 129P (R0 = 5 au), scaled by FAC.
Integrates nominal (covariance-epoch) orbit to 2112, reports Jovicentric bound interval."""
import sys, os, json, numpy as np, rebound
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hz, tccount
GM_SUN = 1.32712440041279419e11
GM = {'1': 22031.868551, '2': 324858.592, '3': 403503.235625, '4': 42828.375816,
      '5': 126712764.1, '6': 37940584.8418, '7': 5794556.4, '8': 6836527.10058}
d = json.load(open(sys.argv[1])); cov = d['orbit']['covariance']
el = {k: float(e['value']) for k, e in zip(cov['labels'], cov['elements'])}
ep = float(cov['epoch'])
P = [hz.vec('10', ep)] + [hz.vec(p, ep) for p in '12345678']
A1, A2 = 1.216e-9, -2.584e-10
ALN, R0, NM, NN, NK = 0.0408373333128795, 5.0, 2.0, 3.0, 2.6
g = lambda r: ALN * (r / R0) ** -NM * (1 + (r / R0) ** NN) ** -NK


def run(f1, f2):
    sim = rebound.Simulation(); sim.units = ('day', 'AU', 'Msun')
    for j, x in enumerate(P):
        sim.add(m=1.0 if j == 0 else GM[str(j)] / GM_SUN, x=x[0], y=x[1], z=x[2], vx=x[3], vy=x[4], vz=x[5])
    sim.N_active = 9; sim.testparticle_type = 0; sim.t = ep
    a = el['q'] / (1 - el['e'])
    sim.add(primary=sim.particles[0], m=0., a=a, e=el['e'], inc=np.radians(el['i']), Omega=np.radians(el['node']),
            omega=np.radians(el['peri']), M=np.sqrt(sim.G / a ** 3) * (ep - el['tp']))
    sim.integrator = 'ias15'

    def ng(simp):
        s = simp.contents; ps = s.particles; p = ps[9]; S = ps[0]
        r = np.array([p.x - S.x, p.y - S.y, p.z - S.z]); v = np.array([p.vx - S.vx, p.vy - S.vy, p.vz - S.vz])
        rn = np.linalg.norm(r); rh = r / rn; h = np.cross(r, v); th = np.cross(h, r); th /= np.linalg.norm(th)
        acc = g(rn) * (f1 * A1 * rh + f2 * A2 * th)
        p.ax += acc[0]; p.ay += acc[1]; p.az += acc[2]
    if f1 or f2:
        sim.additional_forces = ng
        sim.force_is_velocity_dependent = 1
    t0 = 2451545 + 90 * 365.25; t1 = 2451545 + 112 * 365.25
    sim.integrate(t0)
    T, X, V = [], [], []
    t = t0
    while t < t1:
        t += 2.0; sim.integrate(t, exact_finish_time=1)
        p = sim.particles[9]; J = sim.particles[5]
        T.append(t); X.append([p.x - J.x, p.y - J.y, p.z - J.z]); V.append([p.vx - J.vx, p.vy - J.vy, p.vz - J.vz])
    T = np.array(T); X = np.array(X); V = np.array(V)
    r = np.linalg.norm(X, axis=1); E = 0.5 * (V ** 2).sum(1) - tccount.MUJ / r
    yr = 2000 + (T - 2451545) / 365.25
    b = np.nonzero(E < 0)[0]
    eps = tccount.episodes(T, X, V)
    best = max(eps, key=lambda e: e['nper']) if eps else None
    return (yr[b[0]], yr[b[-1]]) if len(b) else None, best


for f in [(0, 0), (1, 1), (-1, -1), (10, 10), (-10, -10), (10, -10), (-10, 10)]:
    bnd, best = run(*f)
    print(f, 'bound', None if bnd is None else (round(bnd[0], 2), round(bnd[1], 2)),
          'TC', None if best is None else (round(best['yr0'], 2), round(best['yr1'], 2), best['nper'], round(best['rmin'], 3)), flush=True)
