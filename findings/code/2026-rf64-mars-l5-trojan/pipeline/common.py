"""Shared helpers: build a REBOUND simulation (G=1, masses = GM in au^3/d^2, time in days,
barycentric ecliptic J2000) from Horizons vectors, and vectorised heliocentric elements."""
import json
import numpy as np
import rebound

D2R = np.pi / 180.0
GM_SUN = 2.9591220828411951e-04

def make_sim(planets_json, mass_factor=None, integrator='whfast', dt=2.0):
    """mass_factor: dict like {'Mars': 0.0} to rescale planet masses (control runs)."""
    P = json.load(open(planets_json))
    sim = rebound.Simulation()
    sim.G = 1.0
    sim.t = P['jd']
    for b in P['bodies']:
        m = b['GM'] * (mass_factor.get(b['name'], 1.0) if mass_factor else 1.0)
        sim.add(m=m, x=b['xyz'][0], y=b['xyz'][1], z=b['xyz'][2], vx=b['v'][0], vy=b['v'][1], vz=b['v'][2])
    sim.N_active = sim.N
    sim.testparticle_type = 0
    sim.integrator = integrator
    if integrator == 'whfast':
        sim.dt = dt
        sim.integrator.safe_mode = 0
        sim.integrator.corrector = 11
    return sim

def add_helio_elements(sim, a, e, inc, Om, w, M):
    """Angles in degrees; heliocentric osculating elements with mu = GM_sun (test particle)."""
    sun = sim.particles[0]
    sim.add(primary=sun, m=0.0, a=a, e=e, inc=inc * D2R, Omega=Om * D2R, omega=w * D2R, M=M * D2R)

def helio_elements(xyz, vxyz, mu=GM_SUN):
    """Vectorised heliocentric elements. xyz, vxyz: (N,3) relative to Sun. Returns dict of arrays
    (a, e, inc, Omega, omega, M, lam) with angles in degrees (0..360)."""
    r = np.linalg.norm(xyz, axis=1)
    v2 = np.sum(vxyz ** 2, axis=1)
    h = np.cross(xyz, vxyz)
    hn = np.linalg.norm(h, axis=1)
    a = 1.0 / (2.0 / r - v2 / mu)
    ev = np.cross(vxyz, h) / mu - xyz / r[:, None]
    e = np.linalg.norm(ev, axis=1)
    inc = np.arccos(np.clip(h[:, 2] / hn, -1, 1))
    Om = np.arctan2(h[:, 0], -h[:, 1])
    # longitude of pericentre and true longitude (robust at low i)
    varpi = np.arctan2(ev[:, 1], ev[:, 0])
    # true longitude: angle of r measured in orbital plane from x-axis via node (for small i, ~ atan2(y,x))
    nx = np.stack([np.cos(Om), np.sin(Om), np.zeros_like(Om)], 1)
    # argument of latitude u
    cosu = np.sum(nx * xyz, 1) / r
    hz = h / hn[:, None]
    sinu = np.sum(np.cross(nx, xyz) * hz, 1) / r
    u = np.arctan2(sinu, cosu)
    cosw = np.sum(nx * ev, 1) / np.maximum(e, 1e-12)
    sinw = np.sum(np.cross(nx, ev) * hz, 1) / np.maximum(e, 1e-12)
    w = np.arctan2(sinw, cosw)
    f = u - w
    E = 2 * np.arctan2(np.sqrt(np.maximum(1 - e, 0)) * np.sin(f / 2), np.sqrt(1 + e) * np.cos(f / 2))
    M = E - e * np.sin(E)
    lam = Om + w + M
    deg = lambda x: np.mod(x / D2R, 360.0)
    return dict(a=a, e=e, inc=inc / D2R, Omega=deg(Om), omega=deg(w), M=deg(M), lam=deg(lam))

def particle_arrays(sim, start=0):
    N = sim.N
    xyz = np.zeros((N, 3)); v = np.zeros((N, 3))
    sim.serialize_particle_data(xyz=xyz, vxvyvz=v)
    return xyz[start:], v[start:], xyz[0], v[0]

def load_sbdb(path):
    """JPL SBDB query result as {'fields': [...], 'data': [[...], ...]}, from the API's JSON or the CSV copy."""
    if path.endswith('.csv'):
        import csv
        with open(path, newline='') as f:
            rows = list(csv.reader(f))
        return {'fields': rows[0], 'data': rows[1:]}
    return json.load(open(path))
