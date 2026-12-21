"""Carry archived drift and Keplerian solutions over to unused ASAS-SN fluxes."""

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from ground import fit, inputs, periods
from variants import variants


def pred(row, t):
    p, e, m0, w, r, a = row[
        [
            "period_years",
            "e",
            "M0_rad",
            "omega_rad",
            "slope_min_yr",
            "q_or_massfunction",
        ]
    ]
    if not p:
        return t * (r + t * a)
    M = t * 2 * np.pi / p + m0
    E = M + np.sign(np.sin(M)) * 0.85 * e
    for _ in range(12):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    assert abs(E - e * np.sin(E) - M).max() < 1e-8
    return t * r + 8.316746 * (a * p * p) ** (1 / 3) * (
        (np.cos(E) - e) * np.cos(w) + np.sqrt(1 - e * e) * np.sin(E) * np.sin(w)
    )


def score(prod, band, nh):
    z = inputs("pm", prod)
    if band != "both":
        z = z[z.band == band]
    res, p, design, unc = fit("pm", z, nh)
    u = (z.bjd.to_numpy() - 2459361.1) / 365.25
    y = z.flux.to_numpy()

    def cost(v):
        # Solve the same set of nuisance coefficients, including independent filters.
        X = design([0, 0])
        n = nh * z.band.nunique()
        a = (
            2
            * np.pi
            * v[:, None]
            * np.tile(np.arange(1, nh + 1), z.band.nunique())
            / (1440 * periods["pm"])
        )
        c = X[:, -2 * n : -n].copy()
        s = X[:, -n:].copy()
        X[:, -2 * n : -n] = c * np.cos(a) + s * np.sin(a)
        X[:, -n:] = s * np.cos(a) - c * np.sin(a)
        A = X / unc[:, None]
        Y = y / unc
        opt = least_squares(
            lambda b: A @ b - Y,
            np.linalg.lstsq(A, Y, rcond=None)[0],
            jac=lambda b: A.copy(),
            loss="soft_l1",
        )
        return 2 * (np.hypot(1, opt.fun) - 1)

    ref = cost(p[0] * u + p[1] * u**2)
    out = []
    for (test, ap, jitter), group in src.groupby(["test", "aperture", "jitter"]):
        for _, row in group.iterrows():
            curve = pred(row, u)
            v = cost(curve)
            if not row.cap:
                quad = v
            d = v - quad
            err = np.linalg.norm(
                np.bincount(
                    np.unique(u * 365.25 // 90, return_inverse=True)[1], weights=d
                )
            )
            out.append(
                [
                    test,
                    prod,
                    band,
                    nh,
                    ap,
                    jitter,
                    row.cap,
                    (v - ref).sum(),
                    d.sum(),
                    err,
                ]
            )
    return out


if __name__ == "__main__":
    src = variants()
    out = []
    for prod in ["aperture", "subtracted"]:
        for band in ["both", "g", "V"]:
            for nh in [4, 2]:
                out += score(prod, band, nh)
    df = pd.DataFrame(
        out,
        columns="test pipeline band harmonics historic_ap jitter cap delta_free delta_drift score_scale90".split(),
    )
    df.to_csv("prediction.csv", index=False, float_format="%.8g")
    print(
        df[
            (df.band == "both")
            & (df.historic_ap == 2)
            & (df.jitter == 5)
            & (df.harmonics == 4)
        ]
        .round(2)
        .to_string(index=False)
    )
