"""Shared helpers: DE440s planets, element/state conversions, barycentric elements."""
import os, numpy as np
from jplephem.spk import SPK

AU_KM = 149597870.7
DATA = os.environ.get('QS_DATA', os.path.join(os.getcwd(), 'data'))  # run from the working directory that holds data/
GM = {10: 2.9591220828559115e-04, 1: 4.9125001948893e-11, 2: 7.2434523326441e-10, 3: 8.9970113901999e-10,
      4: 9.5495486955508e-11, 5: 2.8253458408339e-07, 6: 8.4597060732450e-08, 7: 1.2920248257830e-08,
      8: 1.5243573478851e-08}  # au^3/d^2, DE440
GMSUN = GM[10]
EPS = np.radians(84381.448 / 3600)
RX = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]])  # ICRF -> ecliptic
JD0 = 2461200.5
_K = None


def kernel():
    global _K
    if _K is None:
        _K = SPK.open(os.path.join(DATA, 'de440s.bsp'))
    return _K


def body(b, jd):
    """Barycentric ecliptic J2000 state (au, au/d) of NAIF barycentre b (10 = Sun)."""
    p, v = kernel()[0, b].compute_and_differentiate(jd)
    return RX @ (p / AU_KM), RX @ (v / AU_KM)


def kep2state(a, e, i, om, w, M, mu):
    """Elements (deg) -> state; works for elliptic orbits."""
    i, om, w, M = map(np.radians, (i, om, w, M))
    E = M
    for _ in range(100):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x = a * (np.cos(E) - e); y = a * np.sqrt(1 - e * e) * np.sin(E)
    n = np.sqrt(mu / a ** 3); r = a * (1 - e * np.cos(E))
    vx = -n * a * a / r * np.sin(E)
    vy = n * a * a / r * np.sqrt(1 - e * e) * np.cos(E)
    cO, sO, ci, si, cw, sw = np.cos(om), np.sin(om), np.cos(i), np.sin(i), np.cos(w), np.sin(w)
    R = np.array([[cO * cw - sO * sw * ci, -cO * sw - sO * cw * ci],
                  [sO * cw + cO * sw * ci, -sO * sw + cO * cw * ci],
                  [sw * si, cw * si]])
    return R @ np.array([x, y]), R @ np.array([vx, vy])


def cometary2state(q, e, i, om, w, tp, epoch, mu):
    """Cometary elements -> state at epoch (elliptic only)."""
    a = q / (1 - e)
    n = np.degrees(np.sqrt(mu / a ** 3))
    M = (n * (epoch - tp)) % 360
    return kep2state(a, e, i, om, w, M, mu)


def elements(r, v, mu):
    """Vectorised osculating elements; r, v arrays (N,3). Returns a, e, inc, Om, w, M (rad)."""
    r = np.atleast_2d(r); v = np.atleast_2d(v)
    mu = np.broadcast_to(mu, (len(r),))
    rn = np.linalg.norm(r, axis=1); v2 = np.sum(v * v, axis=1)
    a = 1 / (2 / rn - v2 / mu)
    h = np.cross(r, v); hn = np.linalg.norm(h, axis=1)
    inc = np.arccos(np.clip(h[:, 2] / hn, -1, 1))
    ev = np.cross(v, h) / mu[:, None] - r / rn[:, None]
    e = np.linalg.norm(ev, axis=1)
    Om = np.arctan2(h[:, 0], -h[:, 1])
    ee = np.maximum(e, 1e-12)
    cosE = (1 - rn / a) / ee
    sinE = np.sum(r * v, axis=1) / np.sqrt(np.abs(mu * a)) / ee
    E = np.arctan2(sinE, cosE); M = E - e * np.sin(E)
    n = np.stack([-h[:, 1], h[:, 0], np.zeros(len(r))], axis=1); nn = np.maximum(np.linalg.norm(n, axis=1), 1e-30)
    w = np.arccos(np.clip(np.sum(n * ev, axis=1) / (nn * ee), -1, 1)); w = np.where(ev[:, 2] < 0, 2 * np.pi - w, w)
    return a, e, inc, Om % (2 * np.pi), w % (2 * np.pi), M % (2 * np.pi)


def propagate(states, t_from, t_to):
    """IAS15 propagation of test particles (bary ecliptic au, au/d) with Sun + 8 planet barycentres from DE440s.
    states: (N,6); t_from: (N,) epochs; returns (N,6) at t_to."""
    import rebound
    out = np.zeros_like(states)
    for k, (s, t0) in enumerate(zip(states, t_from)):
        if abs(t0 - t_to) < 1e-9:
            out[k] = s; continue
        sim = rebound.Simulation(); sim.G = 1.0; sim.integrator = 'ias15'
        for b in (10, 1, 2, 3, 4, 5, 6, 7, 8):
            p, v = body(b, t0); sim.add(m=GM[b], x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
        sim.add(m=0.0, x=s[0], y=s[1], z=s[2], vx=s[3], vy=s[4], vz=s[5])
        sim.N_active = 9; sim.testparticle_type = 0
        sim.integrate(t_to - t0, exact_finish_time=1)
        p = sim.particles[9]
        out[k] = (p.x, p.y, p.z, p.vx, p.vy, p.vz)
    return out
