"""Independent differential correction with DOP853, variational equations and iterated light time."""

import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import requests
from astropy.coordinates import EarthLocation
from astropy.time import Time
from astropy.utils import iers
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent
URL = "https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp"
SHA256 = "c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2"


@lru_cache(None)
def kernel():
    path = ROOT / ".cache/de440s.bsp"
    if not path.exists():
        response = requests.get(URL, timeout=120)
        response.raise_for_status()
        if hashlib.sha256(response.content).hexdigest() != SHA256:
            raise ValueError("Unexpected JPL download. Check DE440s before using it.")
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(response.content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError(f"Corrupt ephemeris. Remove {path} and restart the kernel.")
    return SPK.open(str(path))


iers.conf.auto_download = False
DAY = 86400.0
C = 299792.458 * DAY
MU = 126712764.0 * DAY**2
ARC = 180 * 3600 / np.pi
EPOCH = 52695.4427444
# MPC longitude (degrees east), rho cos(phi'), rho sin(phi').
SITES = {
    "304": (289.30858, 0.875513, -0.482346),
    "807": (289.1941, 0.8656, -0.4998),
    "W84": (289.19358, 0.865572, -0.499793),
    "568": (204.5278, 0.94171, 0.33725),
}


def body(k, t):
    return kernel()[0, k].compute(t + 2400000.5).T


@lru_cache(None)
def tides():
    t = np.arange(52690.0, 59840.0, 1.0)
    j = body(5, t)
    return CubicSpline(
        t, np.stack([body(k, t) - j for k in [10, 6]], axis=1), extrapolate=False
    )


def integrate(state, tmax):
    # Integrate in km and days. Columns of phi give derivatives w.r.t. initial state.
    if not EPOCH <= tmax <= 59838:
        raise ValueError("This solver is restricted to the 2003–2022 observation arc.")
    interp = tides()
    gm = np.array([132712440041.0, 37940585.0]) * DAY**2
    ident = np.eye(3)

    def rhs(t, z):
        r = z[:3]
        b = interp(t)
        a = b - r
        rr = r @ r
        aa = (a * a).sum(1)
        bb = (b * b).sum(1)
        f = gm / aa**1.5
        g = MU / rr**1.5
        acc = -g * r + f @ a - (gm / bb**1.5) @ b
        grad = (
            3 * g / rr * np.outer(r, r)
            - (g + f.sum()) * ident
            + (a.T * (3 * f / aa)) @ a
        )
        phi = z[6:].reshape(6, 6)
        return np.concatenate((z[3:6], acc, phi[3:].ravel(), (grad @ phi[:3]).ravel()))

    vals = np.r_[state[:3], state[3:] * DAY, np.eye(6).ravel()]
    s = solve_ivp(
        rhs,
        (EPOCH, tmax + 0.1),
        vals,
        method="DOP853",
        rtol=2e-11,
        atol=1e-11,
        max_step=8,
        dense_output=True,
    )
    if not s.success:
        raise ValueError(s.message)
    return s.sol


class Directions:
    def __init__(self, rows):
        time = Time([float(r["mjd"]) for r in rows], format="mjd", scale="utc")
        lon, rc, rs = np.array([SITES[r["site"]] for r in rows]).T
        loc = EarthLocation.from_geocentric(
            6378.137 * rc * np.cos(np.deg2rad(lon)),
            6378.137 * rc * np.sin(np.deg2rad(lon)),
            6378.137 * rs,
            unit="km",
        )
        self.t = time.tdb.mjd
        self.obs = (
            body(3, self.t)
            + kernel()[3, 399].compute(time.tdb.jd).T
            + loc.get_gcrs_posvel(time)[0].xyz.to_value("km").T
        )
        a, d = np.deg2rad(np.array([[r["ra"], r["dec"]] for r in rows], float)).T
        self.axes = np.stack(
            [
                np.c_[-np.sin(a), np.cos(a), a * 0],
                np.c_[-np.cos(a) * np.sin(d), -np.sin(a) * np.sin(d), np.cos(d)],
            ],
            axis=1,
        )

    def evaluate(self, state):
        path = integrate(state, self.t.max())
        t = self.t - np.linalg.norm(body(5, self.t) - self.obs, axis=1) / C
        for _ in range(4):
            z = path(t).T
            j, v = kernel()[0, 5].compute_and_differentiate(t + 2400000.5)
            ray = j.T + z[:, :3] - self.obs
            dist = np.linalg.norm(ray, axis=1)
            t = self.t - dist / C
        unit = ray / dist[:, None]
        vel = v.T + z[:, 3:6]
        phi = z[:, 6:].reshape(-1, 6, 6)[:, :3].copy()
        phi[:, :, 3:] *= DAY
        dt = (
            -np.einsum("ij,ijk->ik", unit, phi)
            / (C + (unit * vel).sum(axis=1))[:, None]
        )
        part = phi + vel[:, :, None] * dt[:, None, :]
        diff = ARC * np.einsum("ijk,ik->ij", self.axes, unit)
        grad = (ARC * self.axes - diff[:, :, None] * unit[:, None, :]) / dist[
            :, None, None
        ]
        jac = grad @ part
        return diff, jac


def fit(rows, seed, errors):
    g = Directions(rows)
    scale = np.array([1e4] * 3 + [0.001] * 3)
    err = np.array(errors)

    @lru_cache(1)
    def run(arg):
        diff, jac = g.evaluate(seed + scale * np.array(arg))
        return (diff / err[:, None]).ravel(), (
            jac * scale / err[:, None, None]
        ).reshape(-1, 6)

    opt = least_squares(
        lambda x: run(tuple(x))[0],
        np.zeros(6),
        jac=lambda x: run(tuple(x))[1],
        max_nfev=14,
        ftol=1e-8,
        xtol=1e-7,
    )
    if not opt.success:
        raise ValueError(opt.message)
    state = seed + opt.x * scale
    cov = np.linalg.inv(opt.jac.T @ opt.jac) * scale[:, None] * scale
    return state, cov


def refit(*, omit_night=None):
    """Fit the image positions, optionally omitting one UTC night (integer MJD)."""
    with (ROOT / "positions.csv").open() as f:
        rows = list(csv.DictReader(f))
    train = [
        r for r in rows if r["sample"] == "fit" and int(float(r["mjd"])) != omit_night
    ]
    check = [r for r in rows if r["sample"] == "check"]
    seed = json.loads((ROOT / "seed.json").read_text())
    if seed["epoch_mjd_tdb"] != EPOCH:
        raise ValueError("Seed epoch mismatch")
    state, cov = fit(
        train, np.array(seed["state"]), [float(r["sigma_as"]) for r in train]
    )

    def misses(dataset):
        return np.linalg.norm(Directions(dataset).evaluate(state)[0], axis=1)

    return state, cov, misses(train), misses(check)

if __name__ == "__main__":
    state, _, train, check = refit()
    assert (len(train), len(check)) == (28, 9)
    print("State (km, km/s)", state)
    print("Fit RMS (arcsec)", np.sqrt(np.mean(train**2)))
    print("Largest omitted miss (arcsec)", check.max())
    np.testing.assert_allclose(state,json.loads((ROOT / "orbit.json").read_text())["state"],rtol=1e-7)
    assert check.max()<0.88
