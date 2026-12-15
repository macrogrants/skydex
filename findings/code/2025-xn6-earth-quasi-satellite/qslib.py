"""Earth quasi-satellite search: shared tools.

Units AU, day, GM in AU^3/day^2. Frame: ecliptic J2000, solar-system barycentric.
Planet states from JPL DE440s (jplephem); GMs from the DE440 header.
"""
import os, numpy as np, rebound
from jplephem.spk import SPK

HERE = os.path.dirname(os.path.abspath(__file__))
EPH_PATH = os.environ.get('DE440S', os.path.join(HERE, '..', 'eph', 'de440s.bsp'))
AU_KM = 149597870.7
EMRAT = 81.30056822149722
GMS = 0.00029591220828411956
GMB = 8.997011392947347e-10
GM = dict(sun=GMS, mercury=4.912500194889318e-11, venus=7.243452332644119e-10, emb=GMB,
          earth=GMB * EMRAT / (1 + EMRAT), moon=GMB / (1 + EMRAT), mars=9.549548829725812e-11,
          jupiter=2.825345825225792e-07, saturn=8.45970599337629e-08, uranus=1.29202656496824e-08,
          neptune=1.524357347885194e-08, pluto=2.175096464893358e-12)
NAIF = dict(sun=10, mercury=1, venus=2, emb=3, mars=4, jupiter=5, saturn=6, uranus=7, neptune=8, pluto=9)
OBL = np.radians(84381.448 / 3600.0)
R_EQ2ECL = np.array([[1, 0, 0], [0, np.cos(OBL), np.sin(OBL)], [0, -np.sin(OBL), np.cos(OBL)]])
K2 = 0.01720209895 ** 2  # Gaussian GM of the Sun used for SBDB osculating elements
JD0 = 2461200.5          # common epoch of current JPL orbits (2026-06-09 TDB)

SCREEN_BODIES = ['sun', 'mercury', 'venus', 'emb', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune']
FULL_BODIES = ['sun', 'mercury', 'venus', 'earth', 'moon', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune', 'pluto']

_kern = None
def kern():
    global _kern
    if _kern is None:
        _kern = SPK.open(EPH_PATH)
    return _kern


def body_state(name, jd):
    """Barycentric ecliptic-J2000 state (AU, AU/d) from DE440s."""
    k = kern()
    if name in ('earth', 'moon'):
        pe, ve = k[0, 3].compute_and_differentiate(jd)
        p2, v2 = k[3, 399 if name == 'earth' else 301].compute_and_differentiate(jd)
        p, v = pe + p2, ve + v2
    else:
        p, v = k[0, NAIF[name]].compute_and_differentiate(jd)
    return R_EQ2ECL @ (p / AU_KM), R_EQ2ECL @ (v / AU_KM)


def kep2cart(a, e, inc, node, peri, M, mu=K2):
    """Heliocentric ecliptic elements (deg) -> heliocentric ecliptic state. Vectorised over rows."""
    a, e, inc, node, peri, M = [np.atleast_1d(np.asarray(x, float)) for x in (a, e, inc, node, peri, M)]
    M = np.radians(M)
    E = M + e * np.sin(M)
    for _ in range(60):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    cE, sE = np.cos(E), np.sin(E)
    r = a * (1 - e * cE)
    xp, yp = a * (cE - e), a * np.sqrt(1 - e * e) * sE
    vxp, vyp = -np.sqrt(mu * a) / r * sE, np.sqrt(mu * a) / r * np.sqrt(1 - e * e) * cE
    O, w, i = np.radians(node), np.radians(peri), np.radians(inc)
    cO, sO, cw, sw, ci, si = np.cos(O), np.sin(O), np.cos(w), np.sin(w), np.cos(i), np.sin(i)
    P = np.array([cO * cw - sO * sw * ci, sO * cw + cO * sw * ci, sw * si])
    Q = np.array([-cO * sw - sO * cw * ci, -sO * sw + cO * cw * ci, cw * si])
    pos = (xp * P + yp * Q).T
    vel = (vxp * P + vyp * Q).T
    return pos, vel


def cart2mlon(pos, vel, mu):
    """Mean longitude, a, e, i (deg) from relative states. Arrays (n,3)."""
    r = np.linalg.norm(pos, axis=-1); v2 = (vel * vel).sum(-1)
    a = 1.0 / (2.0 / r - v2 / mu)
    h = np.cross(pos, vel); hn = np.linalg.norm(h, axis=-1)
    inc = np.degrees(np.arccos(np.clip(h[..., 2] / hn, -1, 1)))
    evec = np.cross(vel, h) / mu - pos / r[..., None]
    e = np.linalg.norm(evec, axis=-1)
    node = np.arctan2(h[..., 0], -h[..., 1])
    # true longitude
    nvec = np.stack([np.cos(node), np.sin(node), np.zeros_like(node)], -1)
    # argument of latitude u (angle from node to position in orbit plane)
    zhat = h / hn[..., None]
    u = np.arctan2((np.cross(nvec, pos) * zhat).sum(-1), (nvec * pos).sum(-1))
    om = np.arctan2((np.cross(nvec, evec) * zhat).sum(-1), (nvec * evec).sum(-1))
    f = u - om
    E = 2 * np.arctan2(np.sqrt(np.clip(1 - e, 0, None)) * np.sin(f / 2), np.sqrt(1 + e) * np.cos(f / 2))
    M = E - e * np.sin(E)
    lam = node + om + M
    return lam, a, e, inc


def make_sim(jd, bodies, massless=()):
    sim = rebound.Simulation(); sim.G = 1.0; sim.t = 0.0
    for nm in bodies:
        p, v = body_state(nm, jd)
        m = 0.0 if nm in massless else GM[nm]
        sim.add(m=m, x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
    sim.N_active = len(bodies); sim.testparticle_type = 0
    sim.integrator = 'ias15'
    return sim


def wrap(x):
    return (x + np.pi) % (2 * np.pi) - np.pi


def running_mean(y, w):
    if w <= 1:
        return y
    k = np.ones(w) / w
    yp = np.pad(y, (w // 2, w - 1 - w // 2), mode='edge')
    return np.convolve(yp, k, mode='valid')


def classify(t, phi, smooth_days=365.25, hyst_deg=1.0):
    """Find quasi-satellite episodes in phi = lambda - lambda_Earth (radians), sampled at times t (days, increasing).

    phi is unwrapped and smoothed over one year. Crossings of multiples of 180 deg are found with a small
    hysteresis: an even multiple is a passage of Earth's mean longitude (0), an odd one a passage of the
    point opposite Earth (180). A QS episode is a run of >= 2 consecutive 0-crossings with alternating
    direction and no 180-crossing between them: phi passes Earth, turns back and passes it again.
    Returns (episodes, events, smoothed phi).
    """
    dt = t[1] - t[0]
    u = np.unwrap(phi)
    w = max(1, int(round(smooth_days / dt)))
    us = running_mean(u, w)
    h = np.radians(hyst_deg)
    s_hi = np.floor((us - h) / np.pi).astype(int).tolist()
    s_lo = np.floor((us + h) / np.pi).astype(int).tolist()
    tl = t.tolist()
    s = int(np.floor(us[0] / np.pi))
    ev = []
    for j in range(1, len(tl)):
        if s < s_hi[j]:
            for b in range(s + 1, s_hi[j] + 1):
                ev.append((tl[j], 0 if b % 2 == 0 else 180, +1))
            s = s_hi[j]
        elif s > s_lo[j]:
            for b in range(s, s_lo[j], -1):
                ev.append((tl[j], 0 if b % 2 == 0 else 180, -1))
            s = s_lo[j]
    eps, run = [], []
    def close(run):
        if len(run) >= 2:
            eps.append(dict(t_start=run[0][0], t_end=run[-1][0], n_cross=len(run)))
    for e in ev:
        if e[1] == 180:
            close(run); run = []; continue
        if run and e[2] == run[-1][2]:
            close(run); run = [e]
        else:
            run.append(e)
    close(run)
    for ep in eps:
        m = (t >= ep['t_start']) & (t <= ep['t_end'])
        ep['amp_deg'] = float(np.degrees(np.max(np.abs(wrap(us[m]))))) if m.any() else np.nan
    return eps, ev, us


def turning_points(t, us, rev_deg=2.0):
    """Turning points of the smoothed, unwrapped angle us: a local extremum counts once phi has moved
    back from it by more than rev_deg. Returns list of (t, value_rad_unwrapped, +1 max / -1 min)."""
    r = np.radians(rev_deg)
    tl, ul = t.tolist(), us.tolist()
    tps = []
    ext_i, mode = 0, 0  # mode +1 tracking a max, -1 tracking a min, 0 undecided
    lo_i = hi_i = 0
    for j in range(1, len(ul)):
        if mode == 0:
            if ul[j] > ul[hi_i]: hi_i = j
            if ul[j] < ul[lo_i]: lo_i = j
            if ul[hi_i] - ul[j] > r and hi_i > 0: tps.append((tl[hi_i], ul[hi_i], +1)); mode = -1; ext_i = j
            elif ul[j] - ul[lo_i] > r and lo_i > 0: tps.append((tl[lo_i], ul[lo_i], -1)); mode = +1; ext_i = j
        elif mode == +1:  # rising, looking for a max
            if ul[j] >= ul[ext_i]: ext_i = j
            elif ul[ext_i] - ul[j] > r: tps.append((tl[ext_i], ul[ext_i], +1)); mode = -1; ext_i = j
        else:
            if ul[j] <= ul[ext_i]: ext_i = j
            elif ul[j] - ul[ext_i] > r: tps.append((tl[ext_i], ul[ext_i], -1)); mode = +1; ext_i = j
    return tps


def qs_librations(t, phi, smooth_days=365.25, rev_deg=2.0):
    """QS libration segments: consecutive turning points of opposite sign about Earth's longitude
    (a max above 0 and a min below 0 of the same 360-degree branch), so that phi swings across 0 and
    back without passing 180. Returns (segments, turning points, smoothed phi)."""
    dt = t[1] - t[0]
    us = running_mean(np.unwrap(phi), max(1, int(round(smooth_days / dt))))
    tps = turning_points(t, us, rev_deg)
    segs = []
    for (t1, u1, s1), (t2, u2, s2) in zip(tps[:-1], tps[1:]):
        # same branch: nearest multiple of 2pi to the midpoint
        c = 2 * np.pi * np.round((u1 + u2) / (4 * np.pi))
        a1, a2 = u1 - c, u2 - c
        if a1 * a2 < 0 and abs(a1) < np.pi and abs(a2) < np.pi:
            segs.append(dict(t_start=t1, t_end=t2, amp1=float(np.degrees(a1)), amp2=float(np.degrees(a2))))
    # merge contiguous segments into episodes
    eps = []
    for s in segs:
        if eps and abs(eps[-1]['t_end'] - s['t_start']) < 1e-6:
            eps[-1]['t_end'] = s['t_end']; eps[-1]['n_half'] += 1
            eps[-1]['amp'] = max(eps[-1]['amp'], abs(s['amp1']), abs(s['amp2']))
        else:
            eps.append(dict(t_start=s['t_start'], t_end=s['t_end'], n_half=1, amp=max(abs(s['amp1']), abs(s['amp2']))))
    return eps, tps, us
