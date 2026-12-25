"""2015 GD59: summarize the published bound samples and convert two fitted states.

Python 3.10+, NumPy. No chain resampling, image remeasurement or new fit.
Optional argument: local path to the archived bundle_p2_v3 directory.
"""
import hashlib
import json
from pathlib import Path
import sys
from urllib.request import urlopen

import numpy as np

BASE = "https://raw.githubusercontent.com/Belzedar94/tno-2015-gd59-wide-companion-hst-cfht/a8212155d8bcfe86ddca9317a48efdd5478d7dd9/bundle_p2_v3/"
AU, YEAR, AS = 149597870.7, 365.25 * 86400, 206264.806


def load(name, checksum):
    if len(sys.argv) > 1:
        raw = (Path(sys.argv[1]) / name).read_bytes()
    else:
        with urlopen(BASE + name, timeout=30) as response:
            raw = response.read()
    if hashlib.sha256(raw).hexdigest() != checksum:
        raise ValueError(f"Unexpected release file: {name}")
    return json.loads(raw)


def basis(g):
    """East, north, away from the observer in ICRF."""
    away = g / np.linalg.norm(g)
    east = np.cross([0, 0, 1], away)
    east /= np.linalg.norm(east)
    return np.array([east, np.cross(away, east), away])


def angles(r):
    return np.array([np.arctan2(r[1], r[0]), np.arcsin(r[2] / np.linalg.norm(r))])


def emission(t):
    return t["mjd_tdb"] - t["light_time_day"]


def convert(fit, orbit, epochs):
    ref = epochs["Hubble 2020"]
    g = np.array(ref["observer_to_target_au"]) * AU
    scale = np.linalg.norm(g) / AS
    # Match the obliquity used by gd59/more.py in the discovery release.
    eps = np.radians(23.4393)
    c, s = np.cos(eps), np.sin(eps)
    rot = np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    x = np.array(fit["state"])
    mu = 6.674e-20 * 10**x[6]  # total GM in km^3/s^2, as in gd59/orbit.py
    r, v = x[:6].reshape(2, 3) @ basis(g) @ rot.T * scale
    v /= YEAR
    radius = np.linalg.norm(r)
    h = np.cross(r, v)
    pole = h / np.linalg.norm(h)
    node = np.cross([0, 0, 1], pole)
    ecc = np.cross(v, h) / mu - r / radius
    e = np.linalg.norm(ecc)
    a = 1 / (2 / radius - v @ v / mu)
    rate = np.sqrt(mu / a**3)
    inc = np.arccos(pole[2])
    Omega = np.arctan2(node[1], node[0])
    omega = np.arctan2(np.cross(node, ecc) @ pole, node @ ecc)
    E = np.arctan2(r @ v / np.sqrt(mu * a), 1 - radius / a)
    M = E - e * np.sin(E)
    np.testing.assert_allclose([a, e], [fit["a_km"], fit["e"]], rtol=1e-10)
    print(f"a={a:.3f} km  e={e:.7f}  period={2*np.pi/rate/YEAR:.5f} yr")
    print("i, Omega, omega, M (deg):", np.round(np.degrees([inc, Omega, omega, M]) % 360, 5))

    # Rebuild the orbit from the six elements alone and project to each observing epoch.
    n = np.array([np.cos(Omega), np.sin(Omega), 0])
    b = np.array([-n[1]*np.cos(inc), n[0]*np.cos(inc), np.sin(inc)])
    p = n*np.cos(omega) + b*np.sin(omega)
    q = -n*np.sin(omega) + b*np.cos(omega)
    offsets = []
    for row in orbit["rows"]:
        t = epochs[row["name"]]
        m = M + rate * (emission(t) - emission(ref)) * 86400
        u = m
        for _ in range(12):
            u -= (u - e*np.sin(u) - m) / (1 - e*np.cos(u))
        dr = a * ((np.cos(u)-e)*p + np.sqrt(1-e**2)*np.sin(u)*q)
        g = np.array(t["observer_to_target_au"]) * AU
        delta = angles(g + rot.T @ dr) - angles(g)
        offsets.append(delta * [np.cos(angles(g)[1]), 1] * AS)
    diff = np.ravel(offsets) - orbit["y"]
    chi2 = diff @ np.linalg.solve(orbit["C"], diff)
    np.testing.assert_allclose(diff, np.ravel(fit["offsets"]), atol=1e-7, rtol=0)
    np.testing.assert_allclose(chi2, fit["chi2"], atol=1e-6)
    print(f"Astrometric chi2={chi2:.6f}; max residual discrepancy "
          f"{max(abs(diff-np.ravel(fit['offsets']))):.2g} arcsec")


def main():
    data = load("outputs/results.json", "e5297a039c34a551c5c340b7291689a4054d5db7624bc4fc8d4ef41a1535b02c")
    epochs = load("data/ephem_v3.json", "47a78f59d81b9436bbdac2afd2e2d39f8d328f03e96f24e75558a233879ccc5f")
    epochs = {t["name"]: t for t in epochs["epochs"]}
    print("HST emission JD TDB:", emission(epochs["Hubble 2020"]) + 2400000.5)
    for key, model in [("mass_prior", "closed_mass_prior"), ("flat_log_mass", "closed_free_mass")]:
        summary = data["orbit_summary"][key]
        print(key, summary["states"], "bound draws; percentiles", summary["percentiles"])
        for prop in ("a_km", "e", "inclination_to_ecliptic_deg", "P_yr", "mass_kg", "retrograde_share"):
            print(prop, summary[prop])
        print("Individual fit, NOT medians:", model)
        convert(data["orbit"]["families"][model], data["orbit"], epochs)


if __name__ == "__main__":
    main()
