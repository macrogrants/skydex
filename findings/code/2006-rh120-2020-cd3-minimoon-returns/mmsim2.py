"""Version 2: per-object start epochs, Earth J2, solar GR, radial non-grav (A1)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmsim import *

R_EARTH_AU = 6378.137 / AU_KM
J2_EARTH = 1.08263e-3
C_AUD = 299792.458 * 86400 / AU_KM


def load_covel(path):
    out = {}
    for line in open(path):
        f = line.rstrip('\n').split('|')
        out[f[0]] = dict(epoch=float(f[1]), el=[float(x) for x in f[2:8]], labels=f[8].split(','))
    return out


def base_sim(jd0):
    sim = rebound.Simulation(); sim.G = 1.0; sim.t = 0.0
    for nm in ORDER:
        p, v = body_state(nm, jd0)
        sim.add(m=GM[nm], x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
    sim.N_active = NB; sim.testparticle_type = 0; sim.integrator = 'ias15'
    rx = reboundx.Extras(sim)
    gr = rx.load_force('gr'); rx.add_force(gr); gr.params['c'] = C_AUD
    sim.particles[0].params['gr_source'] = 1
    gh = rx.load_force('gravitational_harmonics'); rx.add_force(gh)
    sim.particles[IE].params['J2'] = J2_EARTH; sim.particles[IE].params['R_eq'] = R_EARTH_AU
    rf = rx.load_force('radiation_forces'); rx.add_force(rf); rf.params['c'] = C_AUD
    sim.particles[0].params['radiation_source'] = 1
    mof = rx.load_force('modify_orbits_forces'); rx.add_force(mof)
    mof.params['coordinates'] = reboundx.coordinates['PARTICLE']; sim.particles[0].params['primary'] = 1
    return sim, rx


def add_obj(sim, state_ecl, beta, A2=0.0):
    pp, vv = state_ecl
    s = sim.particles[0]
    pq = R_ECL2EQ @ pp + np.array(s.xyz); vq = R_ECL2EQ @ vv + np.array(s.vxyz)
    sim.add(m=0, x=pq[0], y=pq[1], z=pq[2], vx=vq[0], vy=vq[1], vz=vq[2])
    sim.particles[sim.N - 1].params['beta'] = float(beta)
    if A2:  # transverse-like drift via velocity-proportional force; tau sign checked against da/dt = 2*A2/n
        sim.particles[sim.N - 1].params['tau_a'] = 0.01720209895 / (2 * A2)


def run_multi(items, direction, jd_end, dt=0.5):
    """items: list of (epoch_jd, state_ecl, beta). Starts at the extreme epoch, adds each particle as
    the sim passes its epoch. Returns jd array and per-particle diagnostics (NaN before particle exists)."""
    order = sorted(range(len(items)), key=lambda k: items[k][0], reverse=(direction < 0))
    jd0 = items[order[0]][0]
    sim, rx = base_sim(jd0)
    nsteps = int(abs(jd_end - jd0) / dt) + 1
    Np = len(items)
    JD = np.empty(nsteps); R = np.full((nsteps, Np), np.nan, np.float32)
    En = np.full((nsteps, Np), np.nan, np.float32); ANG = np.full((nsteps, Np), np.nan, np.float32)
    slot = []  # sim index -> item index
    pend = list(order)
    for k in range(nsteps):
        t_target = direction * (k * dt)
        # add any particle whose epoch is reached before t_target
        while pend and direction * (items[pend[0]][0] - jd0) <= direction * t_target + 1e-9:
            j = pend.pop(0)
            sim.integrate(items[j][0] - jd0, exact_finish_time=1)
            add_obj(sim, items[j][1], items[j][2], items[j][3] if len(items[j]) > 3 else 0.0); slot.append(j)
        sim.integrate(t_target, exact_finish_time=1)
        JD[k] = jd0 + sim.t
        n = sim.N
        if n == NB: continue
        xyz = np.zeros((n, 3)); vxyz = np.zeros((n, 3))
        sim.serialize_particle_data(xyz=xyz, vxvyvz=vxyz)
        emb = (xyz[IE] * GM['earth'] + xyz[IM] * GM['moon']) / GM_EM
        vemb = (vxyz[IE] * GM['earth'] + vxyz[IM] * GM['moon']) / GM_EM
        d = xyz[NB:] - emb; dv = vxyz[NB:] - vemb
        r = np.sqrt((d * d).sum(1))
        s = emb - xyz[0]; vs = vemb - vxyz[0]
        xh = s / np.linalg.norm(s); zh = np.cross(s, vs); zh /= np.linalg.norm(zh); yh = np.cross(zh, xh)
        idx = np.array(slot)
        R[k, idx] = r; En[k, idx] = 0.5 * (dv * dv).sum(1) - GM_EM / r
        ANG[k, idx] = np.arctan2(d @ yh, d @ xh)
    return JD, R, En, ANG


def captures_from(JD, R, En, ANG, rmax=3 * R_HILL, min_days=1.0):
    order = np.argsort(JD)
    JD, R, En, ANG = JD[order], R[order], En[order], ANG[order]
    res = []
    for p in range(R.shape[1]):
        cap = (En[:, p] < 0) & (R[:, p] < rmax)
        eps = []
        if cap.any():
            idx = np.flatnonzero(cap)
            br = np.flatnonzero(np.diff(idx) > 2)
            for s, e in zip(np.r_[idx[0], idx[br + 1]], np.r_[idx[br], idx[-1]]):
                a = np.unwrap(ANG[s:e + 1, p].astype(float))
                dur = JD[e] - JD[s]
                if dur >= min_days:
                    eps.append((JD[s], JD[e], dur, float(np.nanmin(R[s:e + 1, p])), float(abs(a[-1] - a[0]) / (2 * np.pi))))
        res.append(eps)
    return res
