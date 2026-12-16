from basis import *
from scipy.optimize import minimize


def reml(dat, L, aniso):
    u, e, n, y, s, b = dat
    X = vsh(u, e, n, L, E).reshape(len(y), -1)

    def f(p, ret=False):
        amp, tc, nug = np.exp(p[:3])
        fac = np.exp(p[3]) if aniso else 1.0
        C = kernel(*dat, amp * np.where(b < 30, fac, 1.0), tc, nug)
        if ret:
            return C
        F = cho_factor(C)
        V = cho_solve(F, X)
        M = X.T @ V
        z = cho_solve(F, y)
        r = y - X @ np.linalg.solve(M, X.T @ z)
        return 2 * np.log(np.diag(F[0])).sum() + np.linalg.slogdet(M)[1] + z @ r

    res = minimize(
        f,
        np.log([3.7, 9.84, 0.735] + ([2.0] if aniso else [])),
        bounds=[(-4, 4), (0.4, 4.3), (-6, 3)] + ([(-5, 5)] if aniso else []),
        method="L-BFGS-B",
        options={"ftol": 1e-8, "eps": 0.0001},
    )
    print("REML", L, aniso, np.exp(res.x), res.fun, flush=True)
    return f(res.x, True)


def trials(dat, C, nmc=100000):
    u, e, n, y, s, b = dat
    X = vsh(u, e, n, 2, E).reshape(len(y), -1)
    hs = []
    for a in range(15, 46, 5):
        h = fit(X, y, C, b < a)
        k = fit(X, y, C, b >= a)
        hs.append((h - k)[11:16])
    h = np.vstack(hs)
    v = h @ C @ h.T
    r = h @ y
    rng = np.random.default_rng(4821)
    sim = np.vstack([r, rng.normal(size=(nmc, 35)) @ np.linalg.cholesky(v).T])
    scores = np.array(
        [
            np.sum(
                np.linalg.solve(
                    np.linalg.cholesky(v[i : i + 5, i : i + 5]), sim[:, i : i + 5].T
                )
                ** 2,
                axis=0,
            )
            for i in range(0, 35, 5)
        ]
    )
    z = np.abs(sim / np.sqrt(v.diagonal()))
    for tag, d in [
        ("5D", scores.max(0)),
        ("s22", z[:, 3::5].max(1)),
        ("S all", z.max(1)),
    ]:
        print(tag, d[0], np.mean(d[1:] >= d[0]))
    print("all", scores[:, 0], chi2.sf(scores[:, 0], 5))


if __name__ == "__main__":
    for k in [690, 639]:
        dat = load(k)
        C = kernel(*dat)
        trials(dat, C)
        for L in [1, 2]:
            for aniso in [False, True]:
                C = reml(dat, L, aniso)
                if L == 2:
                    tests(dat, C)
                    hemi(dat, C)
