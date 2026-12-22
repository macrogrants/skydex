"""Offline reconstruction for J1854+4105. Run from any directory."""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar, least_squares
from search import arrays, fit, extra, axis, pick, scancurve, diagnostics

HERE = Path(__file__).resolve().parent


def scene():
    v = pd.read_csv(HERE / "transits.csv", dtype={"transit_id": str})
    p, q = (
        pd.read_csv(HERE / "components.csv")
        .sort_values("phot_g_mean_mag")
        .itertuples(index=False)
    )
    east = (q.ra - p.ra) * 3.6e6 * np.cos(np.radians(p.dec))
    north = (q.dec - p.dec) * 3.6e6
    dt = v.t.values / 365.25
    x = east + (q.pmra - p.pmra) * dt
    y = north + (q.pmdec - p.pmdec) * dt
    z = (q.parallax - p.parallax) * v.pf.values
    ratio = 10 ** (-0.4 * (q.phot_g_mean_mag - p.phot_g_mean_mag))
    return v, x, y, z, ratio, np.hypot(east, north), np.arctan2(east, north)


def free_fit(v, seed):
    """Profile over linear astrometric and Thiele-Innes coefficients."""
    t, a, y, w, m = arrays(v)

    def model(par):
        period, phase, e = par
        return fit(np.c_[m[0], extra(t, a, [period, period * phase, e])], y, w)

    solves = [
        least_squares(
            lambda u: model(u)[1],
            [seed, ph, 0.3],
            bounds=([seed * 0.96, -2, 0], [seed * 1.04, 3, 0.9]),
            ftol=1e-12,
            xtol=1e-12,
        )
        for ph in np.arange(8) / 8
    ]
    period, phase, e = min(solves, key=lambda r: r.cost).x
    coeff, _, cost = model([period, phase, e])
    return [period, phase * period, e], coeff, cost


def spectrum(t, a, w, A, Y):
    # Periodogram for several signals simultaneously. No added special frequency.
    Q = np.linalg.qr(A * w[:, None])[0]
    V = Y * w[:, None]
    V -= Q @ (Q.T @ V)
    V /= np.linalg.norm(V, axis=0)

    def power(ph):
        b = (
            np.stack(
                [
                    np.cos(ph) * np.cos(a),
                    np.cos(ph) * np.sin(a),
                    np.sin(ph) * np.cos(a),
                    np.sin(ph) * np.sin(a),
                ],
                axis=2,
            )
            * w[None, :, None]
        )
        b -= Q @ (Q.T @ b)
        h = b.transpose(0, 2, 1)
        g = h @ V
        return (g * np.linalg.solve(h @ b, g)).sum(axis=1)

    step = 1 / (24 * np.ptp(t))
    grid = np.arange(1 / np.ptp(t), 0.5, step)
    values = np.vstack(
        [
            power(2 * np.pi * grid[j : j + 256, None] * t)
            for j in range(0, len(grid), 256)
        ]
    )
    peaks = []
    for j, k in enumerate(values.argmax(axis=0)):

        def cost(f):
            return fit(np.c_[A, extra(t, a, [1 / f, 0, 0])], Y[:, j], w)[2]

        r = minimize_scalar(
            cost,
            bounds=(grid[k] - step, grid[k] + step),
            method="bounded",
            options={"xatol": 1e-12},
        )
        peaks.append(1 / r.x)
    print("Training peaks, days (observed, 45, 55)", peaks)
    quarter = power(8 * np.pi * t[None, :] / 365.25)[0]
    print("Fraction explained at exactly four cycles/year", quarter)
    days, k = np.unique(np.floor(t), return_inverse=True)
    rng = np.random.default_rng(973)
    draws = []
    for _ in range(32):
        order = rng.uniform(size=(512, len(days))).argsort(axis=1)
        fake = days[order[:, k]] + (t - np.floor(t))[None, :]
        draws.append(power(8 * np.pi * fake / 365.25))
    draws = np.vstack(draws)
    print(
        "Permuted dates at fixed frequency, n, maxima, >= actual",
        len(draws),
        draws.max(0),
        (draws >= quarter).sum(0),
    )
    return grid, values, peaks


def colour(pa):
    c = pd.read_csv(HERE / "colour.csv")
    b = c[c.good]
    rot = np.array([[np.sin(pa), -np.cos(pa)], [np.cos(pa), np.sin(pa)]])
    print("PS1 accepted / total", len(b), len(c))

    def projected(d, omit=-1):
        X = d[["hN", "hE"]].to_numpy() * [-1, 1]
        X /= np.linalg.norm(X, axis=1)[:, None]
        y = (X * d[["east", "north"]].to_numpy()).sum(axis=1)
        w = d.groupby("night").night.transform("size").to_numpy() ** -0.5 * (
            d.night.to_numpy() != omit
        )

        def solve(g):
            return np.linalg.lstsq(X * g[:, None], y * g, rcond=None)[0]

        ans = solve(w)
        for _ in range(32):
            ans = solve(w * (1 + ((y - X @ ans) / 15) ** 2) ** (-0.25))
        return ans

    g, z = [b[b.band == k] for k in "gz"]

    def raw(d):
        return d.groupby("night")[["east", "north"]].median().median().to_numpy()

    print(
        "g,z nights and raw along/across (mas)",
        g.night.nunique(),
        z.night.nunique(),
        (raw(z) - raw(g)) @ rot,
    )

    def shift(i):
        return (projected(z, i) - projected(g, i)) @ rot

    omit = np.array([shift(i) for i in set(g.night) | set(z.night)])
    print(
        "Zenith-projected along/across (mas), leave-night-out ranges",
        shift(-1),
        omit.min(0),
        omit.max(0),
    )
    return b, rot, projected


def run():
    v, x, n, z, r, sep, pa = scene()
    tr = ~v.test.values
    train = v[tr]
    t, a, y, w, M = arrays(v)
    A = M[0]
    wt = arrays(train)[3]
    wh = arrays(v[~tr])[3]
    pred = diagnostics(train)
    params, b, chi = free_fit(v, pred["P"])
    print("Transits, training, later", len(v), sum(tr), sum(~tr))
    print(
        "Full fit P, e, a0, parallax, weighted RSS",
        params[0],
        params[2],
        axis(b[-4:]),
        b[4],
        chi,
    )
    print(
        "Implied lower mass scale if physical (solar)",
        (axis(b[-4:]) / b[4]) ** 3 / (params[0] / 365.25) ** 2,
    )
    H = scancurve(a)
    h = pick(A[tr], H[tr], y[tr], wt)
    print("Training and full axis, degrees", 2 * (h % 90), 2 * (pick(A, H, y, w) % 90))
    d = x * np.sin(a) + n * np.cos(a) + z
    multi = v.multi.values
    print("Catalog, mas, PA (deg), flux ratio", sep, np.degrees(pa), r)
    print("Multipeak, blended", multi.sum(), v.blend.sum())
    pos, neg = abs(d[multi]), abs(d[~multi])
    print(
        "Median absolute projection, AUC",
        np.median(pos),
        np.median(neg),
        np.mean(pos[:, None] > neg),
    )
    _, day, count = np.unique(np.floor(t[~tr]), return_inverse=True, return_counts=True)

    def forecast(X, shift=0):
        coef = fit(X[tr], (y - shift)[tr], wt)[0]
        err = wh * (y - shift - X @ coef)[~tr]
        return np.sum(np.minimum(err**2, 100) / count[day])

    print(
        "Later loss, baseline, circular, static",
        forecast(A),
        forecast(np.c_[A, extra(t, a, [pred["P"], 0, 0])]),
        forecast(np.c_[A, H[:, h]]),
    )
    curves = {u: r * d * np.exp(-0.25 * (d / u) ** 2) for u in (35, 45, 55, 70)}
    print(
        "Fixed width (mas) and later loss",
        {k: forecast(A, g) for k, g in curves.items()},
    )
    grid, values, peaks = spectrum(
        t[tr], a[tr], wt, A[tr], np.c_[y, curves[45], curves[55]][tr]
    )
    c, rot, projected = colour(pa)
    q = pd.read_csv(HERE / "spectrum.csv")
    q["gain"] = q.signed.clip(lower=0) ** 2
    print("LAMOST red template gains per window")
    print(q.pivot(index="lo", columns="template", values="gain").round(2))
    print("Total", q.groupby("template").gain.sum().round(2).to_dict())
    agg = pd.read_csv(HERE / "aggregate.csv")
    print("Archived seven-cadence totals (including two extra J1854 shapes)")
    print(
        agg.groupby(agg.signal == "circular")[
            ["n", "passed", "heldStatic", "both"]
        ].sum()
    )
    assert abs(params[0] - 91.30621) < 0.0001 and h % 90 == 32
    assert np.allclose(peaks, [91.316164, 91.346416, 91.301539], atol=0.00005, rtol=0)
    return grid, values, peaks, d, y - A @ fit(A, y, w)[0], multi, c, rot, projected


if __name__ == "__main__":
    run()
