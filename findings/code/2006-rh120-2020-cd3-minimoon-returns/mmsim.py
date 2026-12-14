"""Minimoon search: shared constants, DE421 states and element conversion.

Units: AU, days, GM in AU^3/day^2. Frame: ICRF (equatorial J2000), solar-system barycentric.
Bodies: Sun, Mercury, Venus, Earth, Moon, Mars, Jupiter..Neptune (system barycentres), Pluto.
Asteroids are test particles. Optional radial non-grav A1 via reboundx radiation_forces.
"""
import numpy as np, rebound, reboundx, de421
from jplephem import Ephemeris

EPH = Ephemeris(de421)
AU_KM = EPH.AU
C = dict((k, getattr(EPH, k)) for k in dir(EPH) if k.startswith('GM') or k == 'EMRAT')
GMS = C['GMS']
GM = {'sun': GMS, 'mercury': C['GM1'], 'venus': C['GM2'], 'mars': C['GM4'], 'jupiter': C['GM5'],
      'saturn': C['GM6'], 'uranus': C['GM7'], 'neptune': C['GM8'], 'pluto': C['GM9']}
GMB = C['GMB']
GM['earth'] = GMB * C['EMRAT'] / (1 + C['EMRAT'])
GM['moon'] = GMB / (1 + C['EMRAT'])
OBL = np.radians(84381.448 / 3600.0)
R_ECL2EQ = np.array([[1, 0, 0], [0, np.cos(OBL), -np.sin(OBL)], [0, np.sin(OBL), np.cos(OBL)]])
ORDER = ['sun', 'mercury', 'venus', 'earth', 'moon', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune', 'pluto']


def body_state(name, jd):
    """Barycentric ICRF state in AU, AU/day."""
    if name in ('earth', 'moon'):
        pe, ve = EPH.position_and_velocity('earthmoon', jd)
        pm, vm = EPH.position_and_velocity('moon', jd)
        if name == 'earth':
            p = pe - pm * (1 / (1 + C['EMRAT'])); v = ve - vm * (1 / (1 + C['EMRAT']))
        else:
            p = pe + pm * (C['EMRAT'] / (1 + C['EMRAT'])); v = ve + vm * (C['EMRAT'] / (1 + C['EMRAT']))
    else:
        p, v = EPH.position_and_velocity(name, jd)
    return p.ravel() / AU_KM, v.ravel() / AU_KM


def kep2cart(e, q, tp, node, peri, inc, jd, mu=GMS):
    """Heliocentric ecliptic elements -> heliocentric ecliptic state (AU, AU/d)."""
    a = q / (1 - e)
    n = np.sqrt(mu / a ** 3)
    M = n * (jd - tp)
    M = np.mod(M + np.pi, 2 * np.pi) - np.pi
    E = M.copy() if np.ndim(M) else M
    for _ in range(50):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    cosE, sinE = np.cos(E), np.sin(E)
    x_p = a * (cosE - e); y_p = a * np.sqrt(1 - e * e) * sinE
    r = a * (1 - e * cosE)
    vx_p = -np.sqrt(mu * a) / r * sinE; vy_p = np.sqrt(mu * a) / r * np.sqrt(1 - e * e) * cosE
    O, w, i = np.radians(node), np.radians(peri), np.radians(inc)
    cO, sO, cw, sw, ci, si = np.cos(O), np.sin(O), np.cos(w), np.sin(w), np.cos(i), np.sin(i)
    P = np.array([cO * cw - sO * sw * ci, sO * cw + cO * sw * ci, sw * si])
    Q = np.array([-cO * sw - sO * cw * ci, -sO * sw + cO * cw * ci, cw * si])
    pos = x_p * P + y_p * Q
    vel = vx_p * P + vy_p * Q
    return pos.T, vel.T


def load_orbits(path):
    objs = []
    for line in open(path):
        f = line.rstrip('\n').split('|')
        if len(f) < 15:
            continue
        mp = dict(kv.split('=') for kv in f[14].split(';') if kv)
        objs.append(dict(des=f[0], epoch=float(f[1]), el=[float(x) for x in f[2:8]], H=float(f[8]),
                         nobs=int(f[9]), arc=int(f[10]), first=f[11], last=f[12], cc=f[13],
                         A1=float(mp.get('A1', 0)), A2=float(mp.get('A2', 0))))
    return objs


NB = len(ORDER)
IE, IM = ORDER.index('earth'), ORDER.index('moon')
IS = 0
GM_EM = GM['earth'] + GM['moon']
R_HILL = 1.0 * (GM_EM / (3 * GMS)) ** (1 / 3)  # ~0.01 AU
