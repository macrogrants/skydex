"""Full N-body least-squares orbit fit for distant objects.
Model: REBOUND IAS15, Sun + 8 planet-system barycentres (DE440s), test particle; light-time iterated;
observer barycentric from DE440s + MPC parallax constants. Parameters: barycentric ICRF state at t0 (TDB JD).
"""
import os, sys, json
os.environ.setdefault("RTP_DATA", "./data")
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import rebound
from astropy.time import Time
from tnolib import core
from tnolib.nbody import GM

ARC = core.ARCSEC

def bodies(jd):
    k = core.kernel(); out = []
    for b in (10, 1, 2, 3, 4, 5, 6, 7, 8):
        p, v = k[0, b].compute_and_differentiate(jd)
        out.append((GM[b], p / core.AU_KM, v / core.AU_KM))
    return out

def make_sim(jd0, states):
    sim = rebound.Simulation(); sim.G = 1.0; sim.integrator = "ias15"
    for gm, p, v in bodies(jd0):
        sim.add(m=gm, x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
    for s in states:
        sim.add(m=0.0, x=s[0], y=s[1], z=s[2], vx=s[3], vy=s[4], vz=s[5])
    sim.N_active = 9; sim.testparticle_type = 0
    return sim

def positions(states, jd0, times):
    """states (K,6) at jd0; returns (K, len(times), 3) barycentric positions at TDB JD times."""
    states = np.atleast_2d(states); times = np.asarray(times, float)
    out = np.empty((len(states), len(times), 3))
    for sign in (-1, 1):
        sel = np.where((times - jd0) * sign >= 0)[0]
        if not len(sel): continue
        sim = make_sim(jd0, states); sim.t = 0.0; sim.dt = sign * 1.0
        order = sel[np.argsort((times[sel] - jd0) * sign)]
        for i in order:
            sim.integrate(times[i] - jd0, exact_finish_time=1)
            for k in range(len(states)):
                p = sim.particles[9 + k]; out[k, i] = (p.x, p.y, p.z)
    return out

class Obs:
    def __init__(self, rows):
        """rows: list of dict(t=ISO UTC, ra, dec (deg), sra, sdec (arcsec), stn, src)"""
        self.rows = rows
        t = Time([r["t"].replace("Z", "") for r in rows], format="isot", scale="utc")
        self.jd_utc = t.jd; self.jd_tdb = t.tdb.jd
        self.ra = np.radians([r["ra"] for r in rows]); self.dec = np.radians([r["dec"] for r in rows])
        self.sra = np.array([r["sra"] for r in rows]); self.sdec = np.array([r["sdec"] for r in rows])
        self.stn = [r["stn"] for r in rows]
        R = np.empty((len(rows), 3))
        for s in set(self.stn):
            m = np.array([x == s for x in self.stn])
            R[m] = core.observer_bary(s, self.jd_utc[m], self.jd_tdb[m])[0]
        self.R = R

def predict(states, jd0, obs_jd_tdb, R, niter=2):
    states = np.atleast_2d(states)
    tau = np.zeros((len(states), len(obs_jd_tdb)))
    # light time: use common tau per obs from first state for integration times, then refine linearly
    t = obs_jd_tdb.copy()
    for _ in range(niter):
        P = positions(states[:1], jd0, t)[0]
        d = np.linalg.norm(P - R, axis=1); t = obs_jd_tdb - d / core.C_AUD
    P = positions(states, jd0, t)
    # first-order correction for per-state light-time differences via velocity is negligible here
    v = P - R[None]
    ra = np.arctan2(v[..., 1], v[..., 0]) % (2 * np.pi)
    dec = np.arcsin(v[..., 2] / np.linalg.norm(v, axis=-1))
    return ra, dec, np.linalg.norm(v, axis=-1)

def resid(state, jd0, obs):
    ra, dec, _ = predict(state, jd0, obs.jd_tdb, obs.R)
    dra = ((obs.ra - ra[0] + np.pi) % (2 * np.pi) - np.pi) * np.cos(obs.dec) / ARC
    dde = (obs.dec - dec[0]) / ARC
    return dra, dde

def fit(state0, jd0, obs, use=None, niter=8, verbose=True):
    x = np.array(state0, float); n = len(obs.ra)
    use = np.ones(n, bool) if use is None else use
    w = np.concatenate([1 / obs.sra, 1 / obs.sdec]); m2 = np.concatenate([use, use])
    steps = np.array([1e-6, 1e-6, 1e-6, 1e-9, 1e-9, 1e-9]) * max(1, np.linalg.norm(x[:3]) / 30)
    for it in range(niter):
        # predict nominal + 6 perturbed states at once
        S = np.vstack([x] + [x + np.eye(6)[j] * steps[j] for j in range(6)])
        ra, dec, _ = predict(S, jd0, obs.jd_tdb, obs.R)
        def res(k):
            dra = ((obs.ra - ra[k] + np.pi) % (2 * np.pi) - np.pi) * np.cos(obs.dec) / ARC
            return np.concatenate([dra, (obs.dec - dec[k]) / ARC])
        r0 = res(0)
        J = np.stack([(r0 - res(j + 1)) / steps[j] for j in range(6)], axis=1)  # d(model)/dx
        A = (J * w[:, None])[m2]; b = (r0 * w)[m2]
        # scale columns for conditioning
        cs = np.linalg.norm(A, axis=0); As = A / cs
        dx, *_ = np.linalg.lstsq(As, b, rcond=None); dx /= cs
        x = x + dx
        chi2 = np.sum(b ** 2)
        if verbose: print(f"  it {it} chi2 {chi2:.3f} |dx| {np.linalg.norm(dx[:3]):.2e} au")
        if np.linalg.norm(dx[:3]) < 1e-9: break
    N = A.T @ A; cov = np.linalg.inv(N)
    dra, dde = resid(x, jd0, obs)
    chi2 = np.sum(((dra / obs.sra) ** 2 + (dde / obs.sdec) ** 2)[use])
    return x, cov, dra, dde, chi2

def bary_elements(state, jd):
    """Barycentric osculating elements (ecliptic J2000) with mu = GM_sun*(1+planets)."""
    eps = np.radians(84381.448 / 3600)
    Rx = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    r = Rx @ state[:3]; v = Rx @ state[3:]
    sim = rebound.Simulation(); sim.G = 1.0
    sim.add(m=core.MU_BARY); sim.add(x=r[0], y=r[1], z=r[2], vx=v[0], vy=v[1], vz=v[2])
    o = sim.particles[1].orbit(primary=sim.particles[0])
    return dict(a=o.a, e=o.e, i=np.degrees(o.inc), node=np.degrees(o.Omega) % 360,
                peri=np.degrees(o.omega) % 360, M=np.degrees(o.M) % 360, q=o.a * (1 - o.e))
