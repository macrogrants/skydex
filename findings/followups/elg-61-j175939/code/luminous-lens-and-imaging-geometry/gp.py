from joint import *
from scipy.optimize import minimize
from scipy.linalg import solve_triangular

D = list(prepare("fresh"))
dt = D[0][: D[2]]
Y = D[4]
idx = dt < -400


def L(x, t):
    a, b, c = np.exp(x)
    return np.linalg.cholesky(
        a * a * np.eye(len(t)) + b * b * np.exp(-abs(t[:, None] - t[None, :]) / c)
    )


def likelihood(x):
    l = L(x, dt[idx])
    z = solve_triangular(l, Y[idx], lower=True)
    b = solve_triangular(l, np.ones(len(z)), lower=True)
    z -= b * (b @ z) / (b @ b)
    return 0.5 * (z @ z) + np.log(np.diag(l)).sum()


r = min(
    [
        minimize(
            likelihood,
            np.log([0.005, 0.005, t]),
            bounds=np.log([[0.001, 0.03], [0.0001, 0.03], [2, 300]]),
        )
        for t in [5, 30, 100]
    ],
    key=lambda r: r.fun,
)
print(
    "white correlated time",
    np.exp(r.x),
    "n",
    sum(idx),
    "delta2logL",
    2 * (likelihood(np.log([Y[idx].std(), 1e-8, 40])) - r.fun),
    flush=True,
)
with open(root / "GP.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(
        "mode,kind,mass,chi,I,G,AL,dt,te,u,phi,th,pe,dl,fi,fg,mu,lg,li,lk".split(",")
    )
    for mode, x in [("baselineGP", r.x), ("30day", np.log([0.005, 0.006, 30]))]:
        D[5] = np.linalg.inv(L(x, dt))
        for kind in ["free", "dark", "MS"]:
            for M in (
                [0.5, 0.6, 0.7, 0.8, 0.9, 1]
                if kind == "MS"
                else [0.6, 1, 1.4, 2, 3, 5, 15, 0]
            ):
                result = fit(D, M, kind)
                out.writerow([mode, kind, M, *result])
                f.flush()
                print(mode, kind, M, round(result[0], 3), flush=True)
