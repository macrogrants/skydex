"""Sensitivity to eccentricities capped at .9, to avoid depending on nearly parabolic solutions."""

from joint import (
    Astro,
    bounds,
    fixed,
    np,
    parameters,
    pd,
    pmdata,
    score,
    stress,
    variants,
)
from scipy.optimize import differential_evolution, minimize


def main():
    ast = Astro(pmdata())
    limits = bounds.copy()
    limits[1] = (0, 0.90)
    src = pd.read_csv("joint.csv")
    rows = []
    for cap in [1.0, 4.0, 0.25]:
        starts = (
            src[src.cap == cap]
            .sort_values("score")
            .iloc[:6]
            .loc[:, "period_yr":"node_rad"]
            .to_numpy()
        )
        for seed in [31, 16]:
            opt = differential_evolution(
                score,
                [
                    (7, 140),
                    (0, 0.90),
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
            starts = np.vstack((starts, opt.x))
        for r in (
            variants().query("aperture==2 and jitter==5 and cap==@cap").itertuples()
        ):
            p = parameters(r)
            p[1] = min(p[1], 0.90)
            starts = np.vstack((starts, np.r_[p, fixed(p, cap, ast).x]))
        for j, guess in enumerate(starts):
            fit = minimize(
                score,
                guess,
                args=(cap, ast),
                bounds=limits,
                method="L-BFGS-B",
                options={"ftol": 1e-10, "maxiter": 500},
            )
            p = fit.x
            m, s, diff = stress.scores(p[:6], cap)
            delta, pi = ast.sky(p, cap)
            rows.append([cap, j, *p, cap * p[4] ** 3, m, s, delta, pi, diff, fit.fun])
    df = pd.DataFrame(rows, columns=src.columns)
    df.to_csv("moderate.csv", index=False, float_format="%.10g")
    print(df.loc[df.groupby("cap").score.idxmin()].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
