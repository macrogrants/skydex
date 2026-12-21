"""Free phase drift at the orbital frequency and twice the orbital frequency. ZTF archive, PM 1-23."""

from pathlib import Path

import numpy as np
import pandas as pd
import requests
from scipy.optimize import least_squares

fn = Path("pm.csv")
if not fn.exists():
    a = requests.get(
        "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves",
        params={"POS": "CIRCLE 103.555981 -10.760630 0.0005", "FORMAT": "CSV"},
        timeout=60,
    )
    a.raise_for_status()
    fn.write_bytes(a.content)
data = pd.read_csv(fn)


def fit(z, harmonics, robust=True):
    z = z[(z.catflags == 0) & (z.mjd <= 60949)].copy()
    t = z.hjd.to_numpy() - 2459359
    year = t / 365.25
    y = z.mag.to_numpy()
    w = 1 / np.hypot(z.magerr.to_numpy(), 0.02)
    X = pd.get_dummies(z.oid).to_numpy(float)

    def model(p):
        cols = [X]
        for h in range(1, harmonics + 1):
            i = 0 if len(p) == 2 or h % 2 else 2
            phase = (
                (t - (p[i] * year + p[i + 1] * year**2) / 1440)
                * h
                * (2 * np.pi * 0.7918853)
            )
            cols += [np.cos(phase), np.sin(phase)]
        return np.column_stack(cols)

    a = model(np.zeros(2))
    coef = np.linalg.lstsq(a, y, rcond=None)[0]

    def solve(p):
        n = len(p)

        def fun(v):
            return w * (model(v[:n]) @ v[n:] - y)

        fit = least_squares(
            fun, np.r_[p, coef], loss="soft_l1" if robust else "linear", f_scale=1
        )
        # Approximate internal precision. Not calibrated for time-correlated residuals.
        e = np.sqrt(
            np.diag(np.linalg.inv(fit.jac.T @ fit.jac))
            * 2
            * fit.cost
            / (len(y) - len(fit.x))
        )
        return fit.x[:n], e[:n], fit.cost

    p, e, c = solve([0, -2.4])
    r, u, d = solve(np.tile(p, 2))
    print(
        harmonics,
        robust,
        len(t),
        "amplitudes",
        np.hypot(coef[X.shape[1] :: 2], coef[X.shape[1] + 1 :: 2]).round(3),
        "common",
        np.round([p[1], e[1]], 2),
        "odd/even",
        np.round([r[1], u[1], r[3], u[3]], 2),
        "difference in cost",
        round(c - d, 1),
    )


for band in ("zg", "zr"):
    print(
        band,
        "harmonics, robust, n, amplitudes in mag, O-C quadratic terms and formal errors in min/yr^2",
    )
    for robust in (True, False):
        for h in [2, 3, 4]:
            fit(data[data.filtercode == band], h, robust)
