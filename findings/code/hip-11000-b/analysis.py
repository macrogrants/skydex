"""Refit the trends, check transit and CCD likelihoods, and read the stored posterior summaries."""

import json
import math

import numpy as np
import pandas as pd
from model import M1, MJ, YR, D, data, gls, lnL
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import spearmanr


def peak():
    return np.array(json.loads((D / "posterior.json").read_text())["transit_peak"])


def trend(S, degree, jerk=False):
    X = S["X"][:, 0, :]
    dt = S["dt"]
    A = np.column_stack(
        [X] + [X[:, :2] * dt[:, None] ** k for k in range(2, 4 if jerk else 3)]
    )
    # Two freely fitted proper-motion offsets leave zero residual in HGCA.
    ast = gls(A, S["y"].ravel(), S["e"].ravel()) - 0.5 * S["ldC"]
    o = np.zeros((len(S["yv"]), len(S["iv"])))
    for j, i in enumerate(S["iv"]):
        o[i, j] = 1
    t = (S["tv"] - S["tv"].mean()) / 3000
    V = np.column_stack([o] + [t**k for k in range(1, degree + 1)])
    return ast + gls(V, S["yv"], S["ev"], -2, 6)


def physical(x, rng):
    # Preserve the primary's reflex amplitude when propagating host mass errors.
    P, mfix = (10 ** x[:, :2]).T
    host = np.clip(rng.normal(M1, 0.09, len(x)), 0.3, 2)
    m = mfix.copy()
    for _ in range(50):
        m = mfix * ((host + m * MJ) / (M1 + mfix * MJ)) ** (2 / 3)
    return P, m


def verify():
    S = data()
    rv = pd.read_csv(D / "radial_velocities.csv")
    a = pd.read_csv(D / "coralie.csv")
    cor = rv.dropna(subset=["did"]).merge(
        a, on="did", suffixes=("", "_eso"), validate="one_to_one"
    )
    assert set(cor.did) == set(a.did[a.used]) and len(cor) == 35
    assert np.max(abs(cor.bjd - cor.bjd_eso)) < 1e-6
    assert np.max(abs(cor.err_ms - 1000 * cor.sigma)) < 1e-6
    for _, g in cor.groupby("inst"):
        assert np.ptp(1000 * g.v - g.rv_ms) < 1e-6
    print(
        "RV count, span (yr)",
        len(rv),
        round(np.ptp(S["tv"]) / YR, 3),
        rv.inst.value_counts().to_dict(),
    )
    print(
        "CORALIE excluded",
        a.loc[~a.used, "did"].item(),
        "BIS km/s",
        round(a.loc[~a.used, "bis"].item(), 4),
    )
    print(
        "HIRES S correlation %.4f  p %.4f"
        % spearmanr(*rv.dropna(subset=["s_index"])[["rv_ms", "s_index"]].values.T)
    )
    C = data("ccd")
    assert C["m"].sum() == 508 and len(S["t"]) == 58 and len(rv) == 49
    print(
        "Gaia transits / CCDs / transits before 2019",
        len(S["t"]),
        C["m"].sum(),
        len(data("ccd", True)["t"]),
    )
    n = len(S["t"]) + len(rv) + 2
    q = peak()

    # Refine the supplied transit maximum locally. This does not search other modes.
    def f(x):
        if not (
            0.4 <= x[0] <= 2.5
            and -0.5 <= x[1] <= 2.9
            and 0 <= x[2] < 0.75
            and abs(x[4]) <= 1
        ):
            return 1e10
        return -lnL(x, S)

    fit = minimize(
        f,
        q,
        method="Nelder-Mead",
        options={"maxiter": 3000, "xatol": 1e-7, "fatol": 1e-8},
    )
    assert fit.success and abs(fit.fun + lnL(q, S)) < 0.0001
    best = -fit.fun
    print(
        "Transit peak lnL %.5f  P %.3f yr  M %.3f MJ  e %.3f"
        % (best, 10 ** q[0], 10 ** q[1], q[2])
    )
    z = q.copy()
    z[1] = -20.0  # negligible reflex amplitude
    null = minimize(lambda j: -lnL(np.r_[z[:7], j], S), z[7:], method="Nelder-Mead")
    assert null.success
    print("Comparator, lnL, extra parameters, BIC(comparator) - BIC(orbit), N =", n)
    for label, ell, k, expected in [
        ("uniform", -null.fun, 0, 23.88),
        ("line", trend(S, 1), 5, -2.82),
        ("quadratic", trend(S, 2), 6, 1.69),
        ("cubic", trend(S, 3), 7, 5.40),
        ("jerk + quadratic", trend(S, 2, True), 8, 7.11),
    ]:
        dbic = 2 * (best - ell) + (k - 7) * math.log(n)
        print("%-17s %9.4f %d %+7.2f" % (label, ell, k, dbic))
        assert abs(dbic - expected) < 0.01

    stats = json.loads((D / "posterior.json").read_text())
    print("CCD posterior summaries (archived quantiles and counts)")
    pool = stats["pooled_7_8"]
    for label in ["mass_jupiter", "period_yr"]:
        print(label, np.round(pool[label], 3))
    print("All data, fraction below 13 MJ", pool["below_13"] / pool["n"])
    for run, st in stats["runs"].items():
        case = data("ccd", skip2019=run == "41", hg=run != "11")
        ll = lnL(np.array(st["test_point"]), case)
        assert abs(ll - st["test_loglike"]) < 1e-5
        print(
            run, st["data"], "fraction below 13 MJ", round(st["below_13"] / st["n"], 4)
        )
        if "weight_sum" in st:
            print(
                "linear prior fraction and weight ESS",
                round(st["below_13_weight"] / st["weight_sum"], 4),
                round(st["weight_sum"] ** 2 / st["sum_squared_weights"], 1),
            )
    beta, err, jit = fit_slope(rv)
    assert abs(beta - stats["slope_msyr"]) < 1e-6
    for _, g in rv.groupby("inst"):
        resid = g.rv_trend_frame_ms - beta * (g.epoch_yr - stats["zero_epoch_yr"])
        assert abs(np.average(resid, weights=1 / (g.err_ms**2 + jit**2))) < 1e-6
    results()


def fit_slope(df):
    t = (df.bjd - df.bjd.mean()).to_numpy() / YR
    X = np.column_stack([pd.get_dummies(df.inst, dtype=float), t])
    y = df.rv_ms.to_numpy()

    def solve(log_jitter):
        v = df.err_ms.to_numpy() ** 2 + np.exp(2 * log_jitter)
        cov = np.linalg.inv(X.T @ (X / v[:, None]))
        beta = cov @ (X.T @ (y / v))
        score = 0.5 * np.sum((y - X @ beta) ** 2 / v + np.log(2 * np.pi * v))
        return score, beta[-1], cov[-1, -1] ** 0.5, np.exp(log_jitter)

    a = minimize_scalar(lambda z: solve(z)[0], method="bounded", bounds=(-2, 6))
    assert a.success
    return solve(a.x)[1:]


def results():
    rv = pd.read_csv(D / "radial_velocities.csv")
    source = pd.read_csv(D / "coralie.csv")
    cor98 = rv[rv.inst == "COR98"].merge(source, on="did")
    zero = np.mean(1000 * cor98.v - cor98.rv_ms)
    extra = source[~source.used].iloc[0]
    assert "2003-09-16" in extra["name"]
    plus = pd.DataFrame(
        [
            dict(
                bjd=extra.bjd,
                inst="COR98",
                rv_ms=extra.v * 1000 - zero,
                err_ms=extra.sigma * 1000,
            )
        ]
    )
    last = source[source.did.isin(rv.did[rv.inst == "COR14"])].sort_values("bjd")
    print("COR14 last - first (m/s) %.3f" % ((last.v.iloc[-1] - last.v.iloc[0]) * 1000))
    for series in (
        rv[~rv.inst.str.startswith("COR")],
        rv,
        pd.concat([rv, plus], ignore_index=True),
    ):
        print(
            "%d RVs, slope %.3f +/- %.3f m/s/yr, jitter %.3f m/s"
            % (len(series), *fit_slope(series))
        )


def summarize(paths):
    """Combine equal sample counts from independent runs of the same model."""
    rng = np.random.default_rng(5)
    runs = []
    for path in paths:
        with np.load(path) as f:
            runs.append(f["x"])
    n = min(map(len, runs))
    if len(runs) == 1:
        x = runs[0]
    else:
        x = np.vstack([r[rng.choice(len(r), n, replace=False)] for r in runs])
    period, mass = physical(x, rng)
    w = period * 10 ** x[:, 1]
    for name, values in [("Period yr", period), ("Mass MJ", mass)]:
        print(name, np.percentile(values, [2.5, 16, 50, 84, 97.5]).round(3))
    print("Fraction below 13 MJ", np.mean(mass < 13))
    print("Linear prior fraction", np.average(mass < 13, weights=w))
    print("Weight ESS", w.sum() ** 2 / (w @ w))


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        summarize(sys.argv[1:])
    else:
        verify()
