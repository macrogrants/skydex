"""Run from this directory. Native units are kpc, km/s and Myr."""

import numpy as np, time, sys
from scipy.special import ndtri, ndtr
from scipy.stats import qmc
from pathlib import Path
from galpy.potential import (
    MWPotential2014,
    evaluateRforces,
    evaluatezforces,
    evaluatePotentials,
    vcirc,
)
from galpy.orbit import Orbit
from galpy.util.conversion import time_in_Gyr
from copy import deepcopy

root = Path(__file__).resolve().parent
R0, V0 = 8.2, 233.0
timeunit = time_in_Gyr(V0, R0) * 1000


def potential(heavy):
    p = deepcopy(MWPotential2014)
    if heavy:
        p[2] = p[2] * 1.3
    return p


def samples(n, k, seed):
    ra, de, raw, e, bias, ma, md, ea, ed, c1, c2, c3 = np.loadtxt(
        root / f"{n}.csv", delimiter=","
    )
    u = qmc.Sobol(5, scramble=True, seed=seed + n).random_base2(k)
    # Half distance proposal uniform, half a truncated Gaussian around ordinary WD solution
    mu = 0.54 if n == 59 else 0.38
    sig = 0.17 if n == 59 else 0.12
    lo, hi = 0.15, 2.5
    a, b = ndtr((np.array([lo, hi]) - mu) / sig)
    d = np.where(
        u[:, 0] < 0.5,
        lo + 2 * u[:, 0] * (hi - lo),
        mu + sig * ndtri(a + np.mod(u[:, 0] * 2, 1) * (b - a)),
    )
    q = 0.5 / (hi - lo) + 0.5 * np.exp(-0.5 * ((d - mu) / sig) ** 2) / (
        sig * np.sqrt(2 * np.pi) * (b - a)
    )
    # Two-component RV mixture: Gaussian center and broad tails from a uniform component
    rv = np.where(
        u[:, 1] < 0.65,
        270 * ndtri(u[:, 1] / 0.65),
        -3000 + 6000 * (u[:, 1] - 0.65) / 0.35,
    )
    qr = 0.65 * np.exp(-0.5 * (rv / 270) ** 2) / (
        270 * np.sqrt(2 * np.pi)
    ) + 0.35 / 6000 * (abs(rv) < 3000)
    z = (1 / d - (raw - bias)) / e
    C = np.array([[1, c1, c2], [c1, 1, c3], [c2, c3, 1]])
    corr = np.c_[z, ndtri(u[:, 2:4])] @ np.linalg.cholesky(C).T
    ma = ma + ea * corr[:, 1]
    md = md + ed * corr[:, 2]
    # Galpy U points towards GC, X towards Sun. Cartesian heliocentric ICRS basis
    rot = np.array(
        [
            [-0.05487556, -0.87343709, -0.48383502],
            [0.49410943, -0.44482963, 0.74698224],
            [-0.86766615, -0.19807637, 0.45598378],
        ]
    )

    def vec(a, b):
        a, b = np.radians([a, b])
        return rot @ np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)])

    r = vec(ra, de)
    x = ([R0, 0, 0.0208] + d[:, None] * r * [-1, 1, 1]) / R0
    v = (
        (
            [11.1, 245.0, 7.25]
            + 4.74047
            * d[:, None]
            * (ma[:, None] * vec(ra + 90, 0) + md[:, None] * vec(ra, de + 90))
            + rv[:, None] * r
        )
        * [-1, 1, 1]
        / V0
    )
    return dict(d=d, rv=rv, zscore=z, q=q, qr=qr, x=x, v=v)


def gaussian(s, m, sd, low, high):
    return (
        np.exp(-0.5 * ((s - m) / sd) ** 2)
        / (sd * np.sqrt(2 * np.pi) * (ndtr((high - m) / sd) - ndtr((low - m) / sd)))
        * ((s >= low) & (s <= high))
    )


def speeds(s):
    # Densities in 3-velocity, NOT densities in scalar speed
    s = np.maximum(s, 1.0)
    dyn = (
        (s >= 80)
        * (s <= 800)
        * s ** (-8 / 3)
        * (5 / 3)
        / (80 ** (-5 / 3) - 800 ** (-5 / 3))
    )
    return np.array(
        [gaussian(s, 450, 160, 100, 1200), dyn, gaussian(s, 1500, 350, 800, 2500)]
    ) / (4 * np.pi * s * s)


def trace(n, heavy, k=15, seed=406, dt=0.25, stop=300):
    p = potential(heavy)
    if n == 0:
        # Integral over local velocity volume at the Sun, using isotropic proposal about circular motion
        u = qmc.Sobol(3, scramble=True, seed=seed).random_base2(k)
        sp = 2550 * u[:, 0]
        co = 2 * u[:, 1] - 1
        az = 2 * np.pi * u[:, 2]
        si = np.sqrt(1 - co**2)
        v = sp[:, None] * np.c_[si * np.cos(az), si * np.sin(az), co] + [
            0,
            vcirc(p, 1.0, use_physical=False) * V0,
            0,
        ]
        data = dict(
            x=np.tile([1.0, 0, 0.0208 / R0], (len(sp), 1)),
            v=v / V0,
            vol=4 * np.pi * sp**2 * 2550,
        )
    else:
        data = samples(n, k, seed)
    x, v = data["x"].copy(), data["v"].copy()
    N = len(x)
    grid = np.geomspace(1e-4, 100, 4096)
    circ = vcirc(p, grid, use_physical=False) * V0

    def rad(x):
        return np.hypot(x[:, 0], x[:, 1])

    def force(x):
        r = rad(x)
        return np.c_[
            x[:, :2]
            * (evaluateRforces(p, r, x[:, 2], use_physical=False) / r)[:, None],
            evaluatezforces(p, r, x[:, 2], use_physical=False),
        ]

    def phi(x):
        return evaluatePotentials(p, rad(x), x[:, 2], use_physical=False)

    vesc = (
        np.sqrt(2 * (evaluatePotentials(p, 1e10, 0.0, use_physical=False) - phi(x)))
        * V0
    )
    en = phi(x) + 0.5 * (v * v).sum(1)
    first = np.full((N, 3), np.nan)
    firstdisk = first.copy()
    acc = force(x)
    wt = np.zeros((3, N))
    old = np.zeros_like(wt)
    disk = np.zeros_like(wt)
    data.update(vesc=vesc, first=first, firstdisk=firstdisk)
    nsteps = round(10 / (dt / 2))
    times = np.r_[np.linspace(0, 10, nsteps + 1), np.arange(10 + dt, stop + dt / 2, dt)]
    # Keep trajectory subset for independent Orbit.integrate checks
    check = [x[:12].copy()]
    for i in range(1, len(times)):
        t = times[i]
        step = times[i] - times[i - 1]
        h = -step / timeunit
        prev = x
        prevv = v
        vh = v + acc * (h / 2)
        x = x + vh * h
        acc = force(x)
        v = vh + acc * (h / 2)
        check.append(x[:12].copy())
        change = x[:, 2] * prev[:, 2] <= 0
        # Analytically average the vertical Gaussian within each step
        keep = change | (abs(x[:, 2]) < 0.24) | (abs(prev[:, 2]) < 0.24)
        ids = np.flatnonzero(keep)
        a = prev[ids, 2] * R0 / 0.1
        b = x[ids, 2] * R0 / 0.1
        avg = (ndtr(b) - ndtr(a)) / np.where(b != a, b - a, 1.0) / 0.1
        avg = np.where(
            abs(b - a) < 1e-6, np.exp(-0.5 * a * a) / (0.1 * np.sqrt(2 * np.pi)), avg
        )
        frac = np.where(change[ids], a / (a - b + 1e-25), 0.5)
        pos = prev[ids] + (x[ids] - prev[ids]) * frac[:, None]
        vel = (prevv[ids] + (v[ids] - prevv[ids]) * frac[:, None]) * V0
        R = rad(pos)
        vc = np.interp(R, grid, circ)
        vel[:, :2] -= np.c_[-pos[:, 1], pos[:, 0]] * (vc / R)[:, None]
        s = np.linalg.norm(vel, axis=1)
        R = R * R0
        hits = np.c_[t - step * (1 - frac), R, s]
        for arr, msk in [
            (first, change[ids]),
            (firstdisk, change[ids] & (R >= 3) & (R <= 15)),
        ]:
            take = msk & np.isnan(arr[ids, 0])
            arr[ids[take]] = hits[take]
        # Axisymmetric disk birth rate normalized over space. Stationary collisionless transport.
        base = step * np.exp(-R / 2.6) / (2 * np.pi * 2.6**2) * speeds(s)
        wt[:, ids] += base * avg
        disk[:, ids] += base * avg * ((R >= 3) & (R <= 15))
        old[:, ids] += base * np.where(
            abs(b - a) < 1e-6,
            np.exp(-0.5 * (a / 3) ** 2) / (0.3 * np.sqrt(2 * np.pi)),
            (ndtr(b / 3) - ndtr(a / 3)) / np.where(b != a, b - a, 1.0) / 0.1,
        )
        if t in [10, 100, 300]:
            data["launch" + str(int(t))] = wt.T.copy()
    data["extended"] = old.T.copy()
    data["annulus"] = disk.T.copy()
    data["drift"] = abs(phi(x) + 0.5 * (v * v).sum(1) - en)
    # Compare with galpy's independent adaptive solver at full output times
    xx, vv = data["x"][:12], data["v"][:12]
    R = rad(xx)
    o = Orbit(
        np.c_[
            R,
            (xx[:, :2] * vv[:, :2]).sum(1) / R,
            (xx[:, 0] * vv[:, 1] - xx[:, 1] * vv[:, 0]) / R,
            xx[:, 2],
            vv[:, 2],
            np.arctan2(xx[:, 1], xx[:, 0]),
        ]
    )
    o.integrate(-times / timeunit, p, method="odeint", numcores=1, progressbar=False)
    y = o.getOrbit()
    true = np.stack(
        [y[:, :, 0] * np.cos(y[:, :, 5]), y[:, :, 0] * np.sin(y[:, :, 5]), y[:, :, 3]],
        axis=-1,
    )
    discrepancy = (
        np.linalg.norm(np.array(check).transpose(1, 0, 2) - true, axis=-1) * R0
    )
    data["check"] = np.percentile(discrepancy.max(1), [50, 90, 100])
    print(
        n,
        heavy,
        N,
        "position max over time kpc p50 90 100",
        data["check"],
        "energy drift",
        np.quantile(data["drift"], [0.5, 0.99, 0.999]),
        flush=True,
    )
    return data


if __name__ == "__main__":
    for case in sys.argv[1:] or ["590", "600", "591", "601"]:
        start = time.time()
        n = int(case[:2])
        test = case.endswith("x")
        a = trace(
            n,
            int(case[2]),
            k=13 if test else (16 if case == "600" else 15),
            dt=0.125 if test or case == "600" else 0.25,
        )
        np.savez_compressed(root / (case + ".npz"), **a)
        print(case, time.time() - start, flush=True)
