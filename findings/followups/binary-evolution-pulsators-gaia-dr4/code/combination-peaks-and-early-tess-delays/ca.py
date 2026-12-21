"""Recover a velocity orbit directly from all Gaia epoch spectra at fixed P.
A simple line template is used only for differential velocities."""

import numpy as np
import pandas as pd
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize
from specinfo import read

C = 299792.458
lines = [850.035, 854.444, 866.452]
periods = {"cas": (12.0871, 0.3344056052957819), "pup": (20.2328, 0.33571210277236974)}


def cleaned(n):
    T, w, z, e = read(n)
    flux = np.where(np.isfinite(z), z, 1.0)
    err = np.nanmedian(e, 1)
    obs = np.clip(1 - flux, -6 * err[:, None], 1.5)
    obs -= gaussian_filter1d(obs, 12, axis=1)
    return np.asarray(T["obs_time_rv"], float) - 2739.375, w, obs, err


def mask(w, v, sigma, indices):
    rad = w[None, :] / (1 + v[:, None] / C)
    a = sum(
        np.exp(-0.5 * ((rad - lines[j]) / sigma) ** 2) * [0.6, 1, 1][j] for j in indices
    )
    return a


def curves(n, sigma=0.048, indices=(0, 1, 2), h=2, P=None):
    t, w, obs, e = cleaned(n)
    if P is None:
        P = periods[n][0]
    freq = 1 / periods[n][1]
    axis = np.arange(-350.0, 351.0, 2.0)
    T = mask(w, axis, sigma, indices)
    CC = obs @ T.T / np.sqrt(np.sum(T**2, 1))
    phi = t[:, None] * 2 * np.pi * np.arange(1, h + 1) * freq
    X = np.c_[
        np.ones(len(t)),
        np.cos(phi),
        np.sin(phi),
        np.cos(t * 2 * np.pi / P),
        np.sin(t * 2 * np.pi / P),
    ]
    weights = 1 / np.hypot(e, 0.06) ** 2
    weights /= weights.mean()
    cs = CubicSpline(axis, CC.T, extrapolate=False)
    coeffs = cs.c

    def fn(p, wt):
        v = X @ p
        g = np.clip(np.floor((v - axis[0]) / 2).astype(int), 0, len(axis) - 2)
        q = np.clip(v - axis[g], 0, 2)
        a, b, c, d = coeffs[:, g, np.arange(len(t))]
        excess = v - axis[g] - q
        y = ((a * q + b) * q + c) * q + d - 0.1 * excess**2
        deriv = np.where(excess == 0, (3 * a * q + 2 * b) * q + c, -0.2 * excess)
        return -wt @ y, -(wt * deriv) @ X

    def fit(wt, guess):
        opt = minimize(fn, guess, args=(wt,), jac=True, method="BFGS", tol=1e-7)
        return -opt.fun, opt.x

    rng = np.random.default_rng(90)
    s = np.r_[45, np.ones(2 * h) * 9, 50, 50]
    starts = [s * 0] + list(rng.normal(size=(32, len(s))) * s)
    results = [fit(weights, x) for x in starts]
    best, p = max(results, key=lambda a: a[0])
    return t, X, p, fit, weights, CC, axis, results


def main():
    rows = []
    for n in periods:
        for sigma, idx, h, P in [
            (0.048, [0, 1, 2], 2, None),
            (0.032, [0, 1, 2], 2, None),
            (0.065, [0, 1, 2], 2, None),
            (0.048, [0, 1, 2], 1, None),
            (0.048, [0, 1, 2], 3, None),
            (0.048, [0], 2, None),
            (0.048, [1], 2, None),
            (0.048, [2], 2, None),
            (0.048, [0, 1, 2], 2, 20.2422 if n == "pup" else 12.08151),
        ]:
            t, X, p, fit, wt, cc, axis, results = curves(n, sigma, idx, h, P)
            groups = np.floor((t + 1000) / 5)
            jack = np.array([fit(wt * (groups != g), p)[1] for g in np.unique(groups)])
            K = np.linalg.norm(p[-2:])
            dK = np.linalg.norm(jack[:, -2:], axis=1).std() * np.sqrt(len(jack) - 1)
            best = max(s for s, x in results)
            rows.append(
                [
                    n,
                    sigma,
                    "".join(str(i + 1) for i in idx),
                    h,
                    P or periods[n][0],
                    p[0],
                    *p[-2:],
                    K,
                    dK,
                    sum(s > best - 1e-4 for s, x in results),
                ]
            )
    df = pd.DataFrame(
        rows,
        columns="target width_nm lines puls_h period gamma c s K jack K_converged".split(),
    )
    df.to_csv("calcium.csv", index=False, float_format="%.10g")
    print(df.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
