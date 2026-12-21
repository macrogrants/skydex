"""Direct ASAS-SN fits. The two pipelines use overlapping exposures."""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from targets import periods


def inputs(star, prod):
    fn = Path(f"{star}_{prod}.csv")
    z = pd.read_csv(fn, comment="#")
    z = z[
        (z.quality == 0) & (z.flux_err > 0) & (z.bjd < 2461394) & np.isfinite(z.flux)
    ].copy()
    return z


def fit(star, z, nh=None, flat=False, anchor=2459361.1, extra=None, initial=None):
    P = periods[star]
    if nh is None:
        nh = 4 if star == "pm" else 6
    # Unit of the timing coefficients is minutes
    t = z.bjd.to_numpy() - anchor
    u = t / 365.25
    y = z.flux.to_numpy()
    cam = z.field + "_" + z.camera
    g = pd.get_dummies(cam).to_numpy(float)
    err = z.flux_err.to_numpy()
    band = z.band.to_numpy()
    k = np.arange(1, nh + 1)
    phase = 2 * np.pi / P * t[:, None] * k
    # free phase per band, independent offsets for each camera-field
    tags = np.unique(band)
    column = np.concatenate(
        [(band == b)[:, None] * np.ones((len(t), nh)) for b in tags], 1
    )
    omega = np.tile(k * 2 * np.pi / (P * 1440), len(tags))
    angle = np.tile(phase, len(tags))
    if extra is not None:
        angle -= extra[:, None] * omega

    def design(a):
        v = angle - (a[0] * u[:, None] + a[1] * u[:, None] ** 2) * omega
        return np.c_[g, np.cos(v) * column, np.sin(v) * column]

    def start(a):
        X = design(a)
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        r = y - X @ b
        return np.r_[a, b], r

    x, r = start([0, 0] if initial is None else initial)
    unc = np.ones(len(z))
    for b in tags:
        j = band == b
        mad = 1.4826 * np.median(abs(r[j] - np.median(r[j])))
        unc[j] = np.hypot(
            np.minimum(err[j], 5 * mad), max(0.5 * mad, np.median(err[j]) * 0.5)
        )
    if flat:
        unc[:] = np.median(unc)

    def resid(p):
        return (design(p) @ p[2:] - y) / unc

    def jac(p):
        X = design(p)
        n = len(omega)
        d = X[:, -n:] @ (p[-2 * n : -n] * omega) - X[:, -2 * n : -n] @ (p[-n:] * omega)
        return np.c_[u * d, u**2 * d, X] / unc[:, None]

    opt = least_squares(resid, x, jac=jac, loss="soft_l1", max_nfev=75)
    p = opt.x
    J = jac(p)
    r = opt.fun
    # Robust score sandwich using clusters of 30 days.
    Jinv = np.linalg.pinv(J.T @ (J * (1 + r * r)[:, None] ** -1.5))
    influence = (J @ Jinv[:, :2]) * (r / np.hypot(1, r))[:, None]

    def group(day):
        grouped = np.zeros((len(np.unique(day)), 2))
        np.add.at(grouped, np.unique(day, return_inverse=True)[1], influence)
        return np.sqrt((grouped**2).sum(axis=0))

    if not opt.success:
        raise ValueError(opt.message)
    fac = 2 * P * 60 / 365.25
    return (
        np.array(
            [
                len(t),
                len(np.unique(t // 1)),
                p[0],
                p[1],
                group(t // 1)[1],
                group(t // 30)[1],
                p[1] * fac,
                group(t // 30)[1] * fac,
            ]
        ),
        p,
        design,
        unc,
    )
