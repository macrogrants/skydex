"""Test timing solutions against Gaia along-scan data. Keep systematics fixed within each comparison."""

import numpy as np
import pandas as pd
import stress
from orbit import base, ellipse, pmdata, pre
from scipy.optimize import differential_evolution, minimize
from variants import variants


class Astro:
    def __init__(self, R, style="normal", bias=0, light=1):
        R, W, _, _ = pre(R, style)
        self.light = light
        t, y, err, scan, p, h, g, fov = R.T
        self.t = (t + 2457936.875 - 2459361.1) / 365.25
        self.sn = np.sin(scan)
        self.cs = np.cos(scan)
        Q = np.linalg.qr(base(R, style) * W[:, None])[0]
        self.W = W
        self.Q = Q
        self.p = p * W - Q @ (Q.T @ (p * W))
        data = (y - p * bias) * W
        self.y = data - Q @ (Q.T @ data)
        self.null = np.sum(
            (self.y - self.p * (self.p @ self.y) / (self.p @ self.p)) ** 2
        )

    def sky(self, params, cap):
        P, e, m, w, f, r, i, node = params
        x, z = ellipse(self.t, P, e, m, np.pi / 2 - w)
        # projected line of sight displacement z is the same shape as the timing term
        rad = (cap * P * P) ** (1 / 3) * f * self.light / np.sin(i)
        a = rad * (
            x * (self.sn * np.cos(node) + self.cs * np.sin(node))
            + z * np.cos(i) * (self.cs * np.cos(node) - self.sn * np.sin(node))
        )
        d = a * self.W
        col = self.p + d - self.Q @ (self.Q.T @ d)
        par = max(0, col @ self.y / (col @ col))
        return np.sum((self.y - par * col) ** 2) - self.null, par


def parameters(r):
    return np.array(
        [
            r.period_years,
            r.e,
            r.M0_rad,
            r.omega_rad,
            (r.q_or_massfunction / r.cap) ** (1 / 3),
            r.slope_min_yr,
        ]
    )


bounds = stress.bounds + [(0.01745, 3.12414), (-2 * np.pi, 4 * np.pi)]


def fixed(params, cap, a):
    def obj(v):
        return a.sky(np.r_[params, v], cap)[0]

    return min(
        (
            minimize(obj, [1.57, j], method="L-BFGS-B", bounds=bounds[-2:])
            for j in [0, np.pi / 2, np.pi, 3 * np.pi / 2]
        ),
        key=lambda s: s.fun,
    )


def score(p, cap, ast):
    m, s, _ = stress.scores(p[:6], cap)
    return m + s + ast.sky(p, cap)[0]


def main():
    R = pmdata()
    ast = Astro(R)
    df = variants().query('aperture==2 and jitter==5 and cap>0 and test!="refit"')
    records = []
    for b, light in [
        (0, 1),
        (-0.046, 1),
        (0.02, 1),
        (0, 0.75),
        (0, 0.5),
        (0, 0.25),
        (0, 0),
    ]:
        a = Astro(R, bias=b, light=light)
        for r in df.itertuples():
            p = parameters(r)
            v = fixed(p, r.cap, a)
            delta, pi = a.sky(np.r_[p, v.x], r.cap)
            records.append([r.test, r.cap, b, light, delta, pi, *np.rad2deg(v.x)])
    table = pd.DataFrame(
        records,
        columns="orbit cap bias_mas retained delta_chi2 parallax_mas i_deg node_deg".split(),
    )
    table.to_csv("bias.csv", index=False, float_format="%.10g")
    print(table.query("cap==1").round(3).to_string(index=False), flush=True)
    rows = []
    for cap in [1.0, 4.0, 0.25]:
        seeds = list(stress.seeds(cap))
        for r in df.query('test=="stress" and cap<=@cap').itertuples():
            p = parameters(r)
            p[4] *= (r.cap / cap) ** (1 / 3)
            seeds.append(p)
        initial = [np.r_[p, fixed(p, cap, ast).x] for p in seeds]
        for seed in [31, 16, 57]:
            d = differential_evolution(
                score,
                [
                    (7, 140),
                    (0, 0.98),
                    (0, 6.284),
                    (0, 6.284),
                    (0, 1),
                    (-150, 150),
                    (0.01745, 3.12414),
                    (0, 6.284),
                ],
                args=(cap, ast),
                popsize=10,
                maxiter=100,
                seed=seed,
                tol=0.0002,
            )
            initial.append(d.x)
        for j, guess in enumerate(initial):
            fit = minimize(
                score,
                guess,
                args=(cap, ast),
                bounds=bounds,
                method="L-BFGS-B",
                options={"ftol": 1e-10, "maxiter": 600},
            )
            p = fit.x
            m, s, diff = stress.scores(p[:6], cap)
            delta, pi = ast.sky(p, cap)
            rows.append([cap, j, *p, cap * p[4] ** 3, m, s, delta, pi, diff, fit.fun])
        table = pd.DataFrame(
            rows,
            columns="cap start period_yr eccentricity M0 w fraction rate i_rad node_rad mass_function modern historic astro parallax_mas diff_jan28 score".split(),
        )
        table.to_csv("joint.csv", index=False, float_format="%.10g")
        print(
            table.loc[table.groupby("cap").score.idxmin()]
            .round(4)
            .to_string(index=False),
            flush=True,
        )


if __name__ == "__main__":
    main()
