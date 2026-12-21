"""Try to find new orbits that mimic steady drift into January 2028.
Use the original ASAS-3 plus 21 timing score. The synthetic point enters only as a penalty.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from astropy.time import Time
from scipy.optimize import differential_evolution, minimize

from clock import data, g, old, p_ref, t, v, y

src = pd.read_csv(Path(__file__).with_name("direct.csv"))
anchor = float(data[data.epoch == "S110"].year.iloc[0]) - 2021.4
future = (Time("2028-01-01").jd - 2459361.1) / 365.25
both = np.r_[t, old, anchor, future]
err = np.hypot(data.err_min.values, 5)
W = g / err[:, None]
B = (np.eye(len(t)) - W @ np.linalg.pinv(W)) / err
wt = 1 / np.maximum(0.02, v[:, 8])
mag = (v[:, 3] - np.average(v[:, 3], weights=wt**2)) * wt


def cost(ph):
    X = np.c_[wt, wt * np.sin(ph), wt * np.cos(ph)]
    r = X @ np.linalg.lstsq(X, mag, rcond=None)[0] - mag
    return r @ r


baseline = minimize(
    lambda p: cost(2 * np.pi * v[:, 0] / (0.63153 + 1e-5 * p[0])),
    [0.0],
    method="Nelder-Mead",
).fun
ref = src[(src.aperture == 2) & (src.jitter == 5)].iloc[0]
drift = (future - anchor) * (
    ref.slope_min_yr + (future + anchor) * ref.q_or_massfunction
)


def curve(p, cap):
    P, e, m, w, f, r = p
    M = both * (2 * np.pi / P) + m
    E = M + np.sign(np.sin(M)) * 0.85 * e
    for _ in range(11):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    v = 8.316746 * (cap * P * P) ** (1 / 3) * f
    return both * r + v * (
        (np.cos(E) - e) * np.cos(w) + np.sqrt(1 - e * e) * np.sin(E) * np.sin(w)
    )


def scores(p, cap):
    a = curve(p, cap)
    r = B @ (y - a[: len(t)])
    s = cost(2 * np.pi * (v[:, 0] - a[len(t) : -2] / 1440) / p_ref)
    return r @ r, (s - baseline) * (len(v) - 4) / baseline, a[-1] - a[-2] - drift


def objective(p, cap, weight):
    m, s, f = scores(p, cap)
    return m + s + weight * (f / 5) ** 2


bounds = [
    (7, 140),
    (0, 0.98),
    (-2 * np.pi, 4 * np.pi),
    (-2 * np.pi, 4 * np.pi),
    (0, 1),
    (-150, 150),
]


def seeds(cap):
    for row in src[(src.cap > 0) & (src.q_or_massfunction <= cap)].itertuples():
        yield np.array(
            [
                row.period_years,
                row.e,
                row.M0_rad,
                row.omega_rad,
                (row.q_or_massfunction / cap) ** (1 / 3),
                row.slope_min_yr,
            ]
        )


def main():
    rows = []
    for cap in [1.0, 4.0, 0.25]:
        pool = list(seeds(cap))
        for wt0 in [1, 0]:
            for seed in [4, 72, 101]:
                best = differential_evolution(
                    objective,
                    [
                        (7, 140),
                        (0, 0.98),
                        (0, 2 * np.pi),
                        (0, 2 * np.pi),
                        (0, 1),
                        (-150, 150),
                    ],
                    args=(cap, wt0),
                    seed=seed,
                    popsize=10,
                    maxiter=100,
                    tol=0.0005,
                )
                pool.append(best.x)
        original = pool.copy()
        for wt0 in [0, 1, 0]:
            if wt0 == 1:
                pool += original
            for i, x in enumerate(pool.copy()):
                res = minimize(
                    objective,
                    x,
                    args=(cap, wt0),
                    bounds=bounds,
                    method="L-BFGS-B",
                    options={"ftol": 1e-11, "maxiter": 500},
                )
                p = res.x
                m, s, f = scores(p, cap)
                rows.append([cap, wt0, i, *p, cap * p[4] ** 3, m, s, m + s, f, res.fun])
                pool[i] = p
        df = pd.DataFrame(
            rows,
            columns="cap penalty start period_yr e M0 omega fraction slope mass_func modern old historical_score diff_2028_min objective".split(),
        )
        df.to_csv("stress.csv", index=False, float_format="%.11g")
        print(
            df.loc[df.groupby(["cap", "penalty"]).objective.idxmin()]
            .round(3)
            .to_string(index=False),
            flush=True,
        )


if __name__ == "__main__":
    main()
