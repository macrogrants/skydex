"""N-body correction to the two-body model (prereg v1 section 5.4).

The search and the fits use two-body barycentric motion (mu = GM_sun (1 + planet masses)), which agrees
with JPL Horizons to ~0.2" over 2014-2021 for TNOs. For final orbits through decade-long arcs with
precovery positions good to < 0.1", the planetary perturbations matter. We integrate the orbit with
REBOUND (IAS15; Sun + the 8 planetary-system barycentres from DE440, GM values from DE440) and use the
difference between the N-body and two-body predicted sky positions as a correction to the observations;
the two-body fit is then repeated on corrected positions, and the correction recomputed (iterate).
(The prereg named ASSIST; REBOUND with the DE440 planets is used instead: for objects beyond 20 au,
asteroid perturbers and relativistic terms are far below 0.01".)
"""
import numpy as np

from . import core

GM = {10: 2.9591220828559115e-04, 1: 4.9125001948893e-11, 2: 7.2434523326441e-10, 3: 8.9970113901999e-10,
      4: 9.5495486955508e-11, 5: 2.8253458408339e-07, 6: 8.4597060732450e-08, 7: 1.2920248257830e-08,
      8: 1.5243573478851e-08}


def _bodies(jd_tdb):
    k = core.kernel()
    out = []
    for b in (10, 1, 2, 3, 4, 5, 6, 7, 8):
        p, v = k[0, b].compute_and_differentiate(jd_tdb)
        out.append((GM[b], p / core.AU_KM, v / core.AU_KM))
    return out


def _integrate(r0, v0, t0, times):
    """Barycentric test-particle positions (au) at `times` (TDB JD) by N-body from (r0, v0) at t0."""
    import rebound
    times = np.asarray(times, float)
    out = np.empty((len(times), 3))
    for sign in (-1, 1):
        sel = np.where((times - t0) * sign >= 0)[0]
        if not len(sel):
            continue
        sim = rebound.Simulation()
        sim.G = 1.0
        sim.integrator = "ias15"
        for gm, p, v in _bodies(t0):
            sim.add(m=gm, x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
        sim.add(m=0.0, x=r0[0], y=r0[1], z=r0[2], vx=v0[0], vy=v0[1], vz=v0[2])
        sim.N_active = 9
        sim.testparticle_type = 0
        sim.t = 0.0
        sim.dt = sign * 1.0
        order = sel[np.argsort((times[sel] - t0) * sign)]
        for i in order:
            sim.integrate(times[i] - t0, exact_finish_time=1)
            p = sim.particles[9]
            out[i] = (p.x, p.y, p.z)
    return out


def sky_offsets(r0, v0, t0, t_obs, R_obs):
    """N-body minus two-body predicted (dra*cos(dec), ddec) in radians, for one orbit."""
    r0 = np.asarray(r0, float).reshape(3); v0 = np.asarray(v0, float).reshape(3)
    n = len(t_obs)
    ra2, de2, d2, _ = core.predict_radec(np.repeat(r0[None], n, 0), np.repeat(v0[None], n, 0), t0, t_obs, R_obs,
                                         return_dist=True)
    tau = d2 / core.C_AUD
    rn = _integrate(r0, v0, t0, t_obs - tau)
    ran, den = core.radec_from_vec(rn - R_obs)
    dra = ((ran - ra2 + np.pi) % (2 * np.pi) - np.pi) * np.cos(de2)
    return dra, den - de2
