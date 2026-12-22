"""Motion of Gaia DR4 1289291943235160448 in the Galaxy.  Its radial velocity is unknown, so it is a free parameter.

Takes the proper motion of the centre of mass from the joint orbit fit and the parallax from results.json (run fit_orbit.py first
if that file is missing).  Prints the lowest speed against Galactic rotation, the reach of the orbit for three radial
velocities, and where the star lies among field stars.  Needs numpy, scipy and pandas; takes a few seconds.
Conventions: Sun at 8.2 kpc and 21 pc above the plane, rotation 232 km/s, solar motion (11.1, 12.24, 7.25) km/s, and the
MWPotential2014 of Bovy (2015) scaled to these.
field_proper_motions.csv: Gaia DR4 stars within 5 degrees with the star's colour and brightness; proper motions along l and b (mas/yr).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import gammainc

HERE = Path(__file__).resolve().parent
RA, DEC, PMRA, PMDEC = 223.523783, 32.578277, 5.456, -16.548                # degrees, mas/yr
R0, V0, Z0, SUN, K, KPC = 8.2, 232.0, 0.021, np.array([11.1, 12.24, 7.25]), 4.740470463, 1.0227121650537077      # KPC: km/s in kpc/Gyr
TO_GALACTIC = np.array([[-0.0548755604, -0.8734370902, -0.4838350155], [0.4941094279, -0.4448296300, 0.7469822445], [-0.8676661490, -0.1980763734, 0.4559837762]])


def acceleration(p):
    """km/s per Gyr: bulge with a cut-off, Miyamoto-Nagai disc and NFW halo, 5 : 60 : 35 per cent of the force at the Sun."""
    x = p / R0; r = np.sqrt((x * x).sum(-1)); a, b, h, c = 3 / 8, 0.28 / 8, 2.0, 1.9 / 8
    bulge = 0.05 * gammainc(0.6, (r / c) ** 2) / gammainc(0.6, c ** -2); nfw = lambda s: np.log(1 + s / h) - s / h / (1 + s / h)
    q = np.sqrt(x[..., 2] ** 2 + b * b); disc = 0.6 * (1 + (a + b) ** 2) ** 1.5 / (x[..., 0] ** 2 + x[..., 1] ** 2 + (a + q) ** 2) ** 1.5
    out = -x * ((bulge + 0.35 * nfw(r) / nfw(1.0)) / r ** 3)[..., None]; out[..., :2] -= x[..., :2] * disc[..., None]; out[..., 2] -= x[..., 2] * (a + q) / q * disc
    return out * V0 ** 2 / R0 * KPC


def state(parallax, rv):
    """Galactocentric position (kpc) and velocity (km/s); the Sun at x = +R0, rotation along +y."""
    a, d = np.radians(RA), np.radians(DEC); n = [np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]
    east = [-np.sin(a), np.cos(a), 0]; north = [-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)]; n, east, north = (TO_GALACTIC @ np.array(v) for v in (n, east, north))
    flip = np.array([-1, 1, 1]); return np.array([R0, 0, Z0]) + flip * n / parallax, flip * (K / parallax * (PMRA * east + PMDEC * north) + rv * n + SUN + [0, V0, 0])


def against_rotation(p, v):
    R = np.hypot(p[0], p[1]); return np.sqrt(((p[0] * v[0] + p[1] * v[1]) / R) ** 2 + ((p[0] * v[1] - p[1] * v[0]) / R - V0) ** 2 + v[2] ** 2)


def reach(p, v, years=3.0, dt=1e-3):
    """Smallest and largest distance from the Galactic centre and greatest height (kpc) over that many Gyr."""
    a = acceleration(p); r, z = [], []
    for _ in range(int(years / dt)):
        v = v + 0.5 * dt * a; p = p + dt * KPC * v; a = acceleration(p); v = v + 0.5 * dt * a; r.append(np.sqrt(p @ p)); z.append(abs(p[2]))
    return min(r), max(r), max(z)


if __name__ == "__main__":
    plx = json.loads((HERE / "results.json").read_text())["posterior_all"]["parallax_mas"]; rv = np.arange(-300, 301, 1.0)
    for name, w in (("nearer (84%)", plx[3]), ("median", plx[2]), ("farther (16%)", plx[1])):
        s = [against_rotation(*state(w, r)) for r in rv]; i = int(np.argmin(s)); print(f"{name:14s} {1 / w:.2f} kpc, {state(w, 0.0)[0][2]:.2f} kpc above the plane: at least {s[i]:.0f} km/s against rotation (at radial velocity {rv[i]:+.0f} km/s)")
    for r in (-100.0, 0.0, 100.0):
        print("radial velocity %+4.0f km/s: %.1f to %.1f kpc from the centre, up to %.1f kpc from the plane" % (r, *reach(*state(plx[2], r))))
    a, d = np.radians(RA), np.radians(DEC); v = TO_GALACTIC @ (np.array([-np.sin(a), np.cos(a), 0]) * PMRA + np.array([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)]) * PMDEC)
    n = TO_GALACTIC @ np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]); l, b = np.arctan2(n[1], n[0]), np.arcsin(n[2])
    own = np.array([-np.sin(l) * v[0] + np.cos(l) * v[1], -np.sin(b) * np.cos(l) * v[0] - np.sin(b) * np.sin(l) * v[1] + np.cos(b) * v[2]]); f = pd.read_csv(HERE / "field_proper_motions.csv")[["pm_l", "pm_b"]].to_numpy(); m = np.median(f, 0)
    print("proper motion along l, b: %.2f, %.2f mas/yr; %.0f%% of %d field stars lie farther from their median" % (*own, 100 * np.mean(np.hypot(*(f - m).T) >= np.hypot(*(own - m))), len(f)))
