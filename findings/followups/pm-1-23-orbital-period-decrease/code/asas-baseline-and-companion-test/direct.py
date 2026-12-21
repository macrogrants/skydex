"""Replace the historical slope approximation by the original magnitudes.
Fit a free sine phase, amplitude and constant to 315 observations in each model.
"""

import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution, minimize

from clock import data, g, old, p_ref, t, v, y

both = np.r_[t, old]


def orbit(params, cap):
    P, e, m0, omega, frac, rate = params
    M = both * (2 * np.pi / P) + m0
    # Newton solve with an eccentricity-dependent starting step.
    E = M + np.sign(np.sin(M)) * 0.85 * e
    for _ in range(10):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    amp = 8.316746 * (cap * P * P) ** (1 / 3) * frac
    return rate * both + amp * (
        (np.cos(E) - e) * np.cos(omega) + np.sqrt(1 - e * e) * np.sin(E) * np.sin(omega)
    )


rows = []
for aperture in [2, 0]:
    wt = 1 / np.maximum(0.02, v[:, 6 + aperture])
    mag = (v[:, 1 + aperture] - np.average(v[:, 1 + aperture], weights=wt**2)) * wt

    def cost(phase, wt=wt, mag=mag):
        X = np.column_stack([wt, np.sin(phase) * wt, np.cos(phase) * wt])
        r = X @ np.linalg.lstsq(X, mag, rcond=None)[0] - mag
        return r @ r

    # Free sine reference from a separate single-frequency scan around the reported peak.
    baseline = minimize(
        lambda p: cost(2 * np.pi * v[:, 0] / (0.63153 + 1e-5 * p[0])),
        [0.0],
        method="Nelder-Mead",
    ).fun
    for jitter in (5, 10):
        err = np.hypot(data.err_min.values, jitter)
        W = g / err[:, None]
        B = (np.eye(len(t)) - W @ np.linalg.pinv(W)) / err

        def measure(curve, B=B, baseline=baseline):
            r = B @ (y - curve[: len(t)])
            ph = 2 * np.pi * (v[:, 0] - curve[len(t) :] / 1440) / p_ref
            return r @ r, (cost(ph) - baseline) / (baseline / (len(v) - 4))

        def quadratic(q):
            return both * (q[0] + q[1] * both)

        result = minimize(
            lambda q: sum(measure(quadratic(q))), [3, -2.5], method="Nelder-Mead"
        )
        rows.append(
            [
                aperture,
                jitter,
                "quadratic",
                0,
                0,
                0,
                0,
                0,
                *result.x,
                *measure(quadratic(result.x)),
            ]
        )
        previous = None
        for cap in (0.25, 1.0, 4.0):

            def fun(p, cap=cap):
                return sum(measure(orbit(p, cap)))

            bounds = [
                (7, 140),
                (0, 0.98),
                (0, 2 * np.pi),
                (0, 2 * np.pi),
                (0, 1),
                (-150, 150),
            ]
            options = [
                differential_evolution(
                    fun, bounds, seed=k, popsize=9, maxiter=85, tol=0.0005
                )
                for k in [5, 38]
            ]
            # Every smaller orbit in the preceding search remains admissible at the new cap.
            if previous is not None:
                guess = previous.copy()
                guess[4] *= (0.25) ** (1 / 3)
                options.append(minimize(fun, guess, method="L-BFGS-B", bounds=bounds))
            best = min(options, key=lambda r: r.fun)
            previous = best.x.copy()
            P, e, M, w, f, s = best.x
            rows.append(
                [
                    aperture,
                    jitter,
                    "outer",
                    cap,
                    P,
                    e,
                    M,
                    w,
                    s,
                    cap * f**3,
                    *measure(orbit(best.x, cap)),
                ]
            )
df = pd.DataFrame(
    rows,
    columns=[
        "aperture",
        "jitter",
        "model",
        "cap",
        "period_years",
        "e",
        "M0_rad",
        "omega_rad",
        "slope_min_yr",
        "q_or_massfunction",
        "modern_chi2",
        "historical_delta",
    ],
)
df["score"] = df.modern_chi2 + df.historical_delta
df.to_csv("direct.csv", index=False, float_format="%.9g")
print(df.round(3).to_string(index=False))
