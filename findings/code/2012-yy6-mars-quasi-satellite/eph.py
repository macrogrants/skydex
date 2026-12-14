"""Planet states from DE440s and helpers for the co-orbital search.
Units: au, yr, G=1 (masses are GM in au^3/yr^2). Frame: ecliptic J2000, barycentric.
"""
import os, numpy as np
from jplephem.spk import SPK

AU_KM = 149597870.7
YR = 365.25
EPH = os.environ.get("DE440S", os.path.join(os.path.dirname(os.path.abspath(__file__)), "de440s.bsp"))
# GM in au^3/day^2 (DE440 values; same as NZ546 code)
GM = {10: 2.9591220828559115e-04, 1: 4.9125001948893e-11, 2: 7.2434523326441e-10, 3: 8.9970113901999e-10,
      4: 9.5495486955508e-11, 5: 2.8253458408339e-07, 6: 8.4597060732450e-08, 7: 1.2920248257830e-08,
      8: 1.5243573478851e-08}
GM_MOON = 1.0931894624024351e-11  # DE440, au^3/day^2
GM_EARTH = GM[3] - GM_MOON
NAMES = {10: "Sun", 1: "Mercury", 2: "Venus", 3: "EMB", 4: "Mars", 5: "Jupiter", 6: "Saturn", 7: "Uranus", 8: "Neptune",
         399: "Earth", 301: "Moon"}
eps = np.radians(84381.448 / 3600)
RX = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
_K = None


def kernel():
    global _K
    if _K is None:
        _K = SPK.open(EPH)
    return _K


def state(body, jd):
    """Barycentric ecliptic state (au, au/yr) of body (NAIF id 10,1-8, 399, 301) at TDB JD."""
    k = kernel()
    if body in (399, 301):
        p1, v1 = k[0, 3].compute_and_differentiate(jd)
        p2, v2 = k[3, body].compute_and_differentiate(jd)
        p, v = p1 + p2, v1 + v2
    else:
        p, v = k[0, body].compute_and_differentiate(jd)
    return RX @ (p / AU_KM), RX @ (v / AU_KM) * YR


def add_planets(sim, jd, moon=False):
    """Add Sun, planets (EMB or Earth+Moon) to a G=1 au/yr simulation. Returns dict name->index."""
    idx = {}
    bodies = [10, 1, 2] + ([399, 301] if moon else [3]) + [4, 5, 6, 7, 8]
    for b in bodies:
        m = GM_EARTH if b == 399 else GM_MOON if b == 301 else GM[b]
        p, v = state(b, jd)
        sim.add(m=m * YR ** 2, x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
        idx[NAMES[b]] = sim.N - 1
    return idx


def elements(r, v, mu):
    """Vectorised heliocentric osculating elements. r, v (N,3) au, au/yr; mu scalar or (N,).
    Returns a, e, inc, Omega, varpi, lambda (radians for angles)."""
    rn = np.linalg.norm(r, axis=1); v2 = np.sum(v * v, axis=1)
    a = 1.0 / (2.0 / rn - v2 / mu)
    h = np.cross(r, v); hn = np.linalg.norm(h, axis=1)
    inc = np.arccos(np.clip(h[:, 2] / hn, -1, 1))
    Om = np.arctan2(h[:, 0], -h[:, 1])
    mu = np.broadcast_to(np.asarray(mu, float), rn.shape)
    ev = np.cross(v, h) / mu[:, None] - r / rn[:, None]
    e = np.linalg.norm(ev, axis=1)
    # longitude of perihelion: Omega + omega, measured in the usual 'dogleg' way
    n_vec = np.stack([np.cos(Om), np.sin(Om), np.zeros_like(Om)], 1)
    hhat = h / hn[:, None]
    m_vec = np.cross(hhat, n_vec)
    om = np.arctan2(np.sum(ev * m_vec, 1), np.sum(ev * n_vec, 1))
    varpi = Om + om
    # eccentric anomaly -> mean anomaly (elliptic only)
    with np.errstate(invalid="ignore", divide="ignore"):
        cosE = (1 - rn / a) / e
        sinE = np.sum(r * v, axis=1) / np.sqrt(mu * a) / e
        E = np.arctan2(sinE, cosE)
        M = E - e * np.sin(E)
    lam = np.mod(varpi + M, 2 * np.pi)
    bad = (a <= 0) | (e >= 1)
    lam = np.where(bad, np.nan, lam)
    return a, e, inc, Om, varpi, lam
