"""Recompute the reported statistics. Optionally propagate the supplied orbit with DE440s."""

import json
import sys
from pathlib import Path

import numpy as np

here = Path(__file__).parent
data = json.loads((here / "measurements.json").read_text())
controls = json.loads((here / "controls.json").read_text())
rows = data["rows"]
el = data["heliocentric_j2000"]
ids = [n for row in rows for n in row["expnum"]]
assert len(ids) == len(set(ids))
chi = sum(np.dot(r["residual"], np.linalg.solve(r["cov"], r["residual"])) for r in rows)
dof = sum(len(r["residual"]) for r in rows) - 6
assert np.isclose(chi, data["chi2"], atol=1e-8, rtol=0)
print(
    len(rows),
    "nights,",
    len(ids),
    "exposures,",
    len({r["night"][:4] for r in rows}),
    "seasons",
)
print("chi2, dof, reduced", chi, dof, chi / dof)
print("a (au), sigma", el["a_au"], data["clones"]["heliocentric_1sigma"]["a_au"])
b = controls["blind2014"]
print("2014 predicted pixel, controls", b["z_at_blind_zero"], b["ctrl_z_at_zero"])
print(
    "2021 search, subsets and reverse",
    controls["search2021"]["z"],
    controls["tests2021"],
)
print(
    "Raw checks passed",
    sum(r["pass_locked_rule"] for r in controls["raw"]["exposures"]),
)
if len(sys.argv) == 1:
    sys.exit()

from astropy.coordinates import (
    EarthLocation,
    get_body_barycentric_posvel,
    solar_system_ephemeris,
)
from astropy.time import Time
from astropy.utils import iers
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation

iers.conf.auto_download = False
solar_system_ephemeris.set(sys.argv[1])
site = EarthLocation.from_geodetic(-70.8065, -30.169, 2200)
t = Time(
    np.array([r["unix_utc"] for r in rows])[:, None] + [-1800.0, 0.0, 1800.0],
    format="unix",
)
jd = t.tdb.jd
earth = get_body_barycentric_posvel("earth", t)[0].xyz.to_value("au").transpose(1, 2, 0)
obs = earth + site.get_gcrs_posvel(t)[0].xyz.to_value("au").transpose(1, 2, 0)
epoch = el["epoch_jd_tdb"]
sun, vs = get_body_barycentric_posvel("sun", Time(epoch, format="jd", scale="tdb"))
a, e, m = el["a_au"], el["e"], np.deg2rad(el["M_deg"])
mu = 0.0002959122082855911
E = m
for _ in range(10):
    E -= (E - e * np.sin(E) - m) / (1 - e * np.cos(E))
rot = Rotation.from_euler("X", 84381.448 / 3600, degrees=True) * Rotation.from_euler(
    "ZXZ", [el["Omega_deg"], el["i_deg"], el["omega_deg"]], degrees=True
)
h = np.sqrt(1 - e * e)
x = sun.xyz.to_value("au") + rot.apply([np.cos(E) - e, h * np.sin(E), 0]) * a
v = vs.xyz.to_value("au/day") + rot.apply([-np.sin(E), h * np.cos(E), 0]) * np.sqrt(
    mu / a
) / (1 - e * np.cos(E))
bodies = [
    "sun",
    "mercury",
    "venus",
    "earth-moon-barycenter",
    "mars",
    "jupiter",
    "saturn",
    "uranus",
    "neptune",
]
gm = mu / np.array(
    [1, 6023600, 408523.7, 328900.56, 3098703.6, 1047.3486, 3497.9, 22902.98, 19412.24]
)


def rhs(day, state):
    time = Time(day, format="jd", scale="tdb")
    diff = (
        np.array(
            [get_body_barycentric_posvel(b, time)[0].xyz.to_value("au") for b in bodies]
        )
        - state[:3]
    )
    return np.r_[state[3:], (gm / np.linalg.norm(diff, axis=1) ** 3) @ diff]


cross_chi = 0.0
errors = []
for end in [jd.min() - 1, jd.max() + 1]:
    sol = solve_ivp(
        rhs,
        (epoch, end),
        np.r_[x, v],
        method="DOP853",
        dense_output=True,
        rtol=1e-12,
        atol=1e-14,
    )
    assert sol.success
    for r, day, origin in zip(rows, jd, obs):
        if (day[1] - epoch) * (end - epoch) < 0:
            continue
        emission = day
        for _ in range(5):
            vec = sol.sol(emission)[:3] - origin.T
            emission = day - np.linalg.norm(vec, axis=0) / 173.144632674
        ra, dec = np.radians(r.get("center_deg", r.get("radec_deg")))
        east = np.array([-np.sin(ra), np.cos(ra), 0])
        center = np.array(
            [np.cos(ra) * np.cos(dec), np.sin(ra) * np.cos(dec), np.sin(dec)]
        )
        predicted = (
            np.array([east, np.cross(center, east)]) @ vec / (center @ vec) * 206264.806
        )
        model = predicted[:, 1]
        if "measured" in r:
            model = np.r_[model, predicted[:, 2] - predicted[:, 0]]
        residual = np.array(r.get("measured", [0, 0])) - model
        assert np.isfinite(residual).all()
        cross_chi += residual @ np.linalg.solve(r["cov"], residual)
        diff = residual - r["residual"]
        errors.append(np.linalg.norm(diff[:2]))
        print(
            r["night"],
            "O-C (arcsec, arcsec/h)",
            residual.round(5),
            "delta",
            diff.round(6),
        )
assert len(errors) == len(rows)
print("Largest position difference (arcsec)", max(errors))
print("Recomputed chi2 from propagated elements", cross_chi)
