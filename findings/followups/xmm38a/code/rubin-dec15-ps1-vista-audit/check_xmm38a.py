"""Check the XMM38A association and predict withheld positions.

From a checkout of macrogrants/skydex, run
python check_xmm38a.py PATH_TO_AUDIT_CHECKOUT PATH_TO_DE440_BSP
The external checkout must be wenyaolinxi/xmm-kbo-1-audit at
29a54cd644c31148c140a3e8f8d261423a9e7af3. Use its requirements.txt.
All inputs are read locally. Use a trusted local copy of audit.py.
"""
import csv
import sys
from pathlib import Path

import numpy as np
from astropy.time import Time
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

repo = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(repo))
import audit as model

base = Path("findings/code/xmm38a")
model.sp.furnsh(sys.argv[2])
model.SITES["W84"] = (289.19358, 0.865572, -0.499793)


def parent(tag):
    with (base / ("XMM38A_" + tag + ".ades.psv")).open(encoding="utf-8-sig") as f:
        lines = (line for line in f if "|" in line)
        return [{k.strip(): v.strip() for k, v in r.items()}
                for r in csv.DictReader(lines, delimiter="|")]


rub = model.rows("rubin.csv")
archive = model.rows("archive_proxies.csv")
x05, w84 = parent("X05_Rubin"), parent("W84_FULL")
assert len(x05) == 26 and len(w84) == 53
by_id = {row["obsSubID"]: row for row in x05}
common = [r for r in rub if r["id"] in by_id]
extra = [r for r in rub if r["id"] not in by_id]
assert len(common) == 16 and len(extra) == 1
for r in common:
    old = by_id[r["id"]]
    assert old["obsTime"] == r["utc"] + "Z"
    assert abs(float(old["ra"]) - float(r["ra_deg"])) < 1e-7
    assert abs(float(old["dec"]) - float(r["dec_deg"])) < 1e-7

data = w84 + x05
test = extra + archive
t0 = model.EPOCH
train_t = Time([r["obsTime"] for r in data], scale="utc").tdb.jd
test_t = [Time(float(extra[0]["mjd_tai"]), format="mjd", scale="tai").tdb.jd]
test_t.extend(float(r["jd_tdb"]) for r in archive)
t = np.r_[train_t, test_t] - t0
sites = np.array([r["stn"] for r in data] + ["X05"] + [r["station"] for r in archive])
obs = model.observer(t, sites)
ra, dec = np.deg2rad(np.array(
    [[r["ra"], r["dec"]] for r in data] +
    [[r["ra_deg"], r["dec_deg"]] for r in test], float)).T
east = np.array([-np.sin(ra), np.cos(ra), np.zeros_like(ra)]).T
north = np.array([-np.sin(dec)*np.cos(ra), -np.sin(dec)*np.sin(ra), np.cos(dec)]).T
weights = np.array([[r["rmsRA"], r["rmsDec"]] for r in data], float)
grid = np.arange(-6000., 3.)
planets = CubicSpline(grid, np.stack([model.position(i, grid)
                      for i in [10,1,2,3,4,5,6,7,8]], axis=1))


def accel(time, state):
    delta = planets(time) - state[:3]
    return np.r_[state[3:], (model.GM / np.sum(delta**2, axis=1)**1.5) @ delta]


def residuals(state):
    sol = solve_ivp(accel, (0., min(t)-1), state, method="DOP853",
                    rtol=2e-12, atol=1e-14, dense_output=True)
    if not sol.success:
        raise ArithmeticError(sol.message)
    delay = 0
    for _ in range(3):
        direction = sol.sol(t-delay)[:3].T - obs
        distance = np.linalg.norm(direction, axis=1)
        delay = distance/model.C
    return np.stack([(east*direction).sum(1), (north*direction).sum(1)],
                    axis=1)*206264.806247/distance[:, None]


def initial():
    # Start with the parent page's heliocentric ecliptic elements, propagated
    # only for initialization. This seed does not depend on the December 15 row.
    epoch = 2461349.73838
    mu = 132712440041.94
    el = np.array([45.935053*(1-.233416)*model.AU, .233416,
                   *np.deg2rad([18.54436,135.93609,305.35940,328.75114]), 0.,mu])
    state = model.sp.conics(el, (t0-epoch)*86400)
    rot = Rotation.from_euler('x', 23.4392911, degrees=True)
    sun = model.sp.spkgeo(10,(t0-2451545)*86400,'J2000',0)[0]
    return (rot.apply(state.reshape(2,3)).ravel()+sun)*np.array([1]*3+[86400]*3)/model.AU


def fit(n):
    def error(state):
        return (residuals(state)[:n]/weights[:n]).ravel()

    def jac(state):
        step = np.array([1e-6]*3+[2e-9]*3)
        return np.array([(error(state+v)-error(state-v))/(2*h)
                         for h, v in zip(step, np.diag(step))]).T

    # A nearby initial guess only. No withheld measurements enter the objective.
    sol = least_squares(error, initial(), jac=jac, method="lm",
                        max_nfev=50, ftol=1e-9, xtol=1e-12)
    assert sol.success, sol.message
    offset = residuals(sol.x)
    rms = np.sqrt(np.mean(np.sum(offset[:n]**2, axis=1)))
    print("Training rows", n, "RMS arcsec", round(float(rms), 5))
    print("a e i q", model.elements(sol.x))
    for row, delta in zip(test, offset[len(data):]):
        print(row.get("id") or row["label"], "predicted minus measured (arcsec)",
              delta.round(4), "radial", round(float(np.linalg.norm(delta)), 4))


print("Shared X05 IDs", len(common))
print("Extra X05", extra[0]["id"], extra[0]["utc"])
print("Added days", round(test_t[0] - max(train_t), 6))
fit(len(w84))
fit(len(data))
