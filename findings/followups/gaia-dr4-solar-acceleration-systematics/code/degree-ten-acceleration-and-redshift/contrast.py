from basis import *


def compare(dat, h=1):
    u, e, n, y, s, b = dat
    C = kernel(*dat)
    X = vsh(u, e, n, h).reshape(-1, 2 * h * (h + 2))
    H = fit(X, y, np.diag(s * s), b >= 0)
    L = np.linalg.cholesky(C)
    r = y - X @ (H @ y)
    var = (s.reshape(-1, 2) ** 2).mean(1)
    T = np.stack([e, n], 1)
    tests = []
    for mask in [b < 30, b >= 45]:
        ind = np.flatnonzero(mask)
        i, j = np.triu_indices(len(ind), 1)
        i, j = ind[i], ind[j]
        a = np.degrees(np.arccos(np.clip((u[i] * u[j]).sum(1), -1, 1)))
        i, j = i[(a > 0.1) & (a < 10)], j[(a > 0.1) & (a < 10)]
        sig = np.mean((r * r - s * s).reshape(-1, 2)[mask])
        w = 1 / (var + max(0.5, sig))
        w = w[i] * w[j]
        w /= 2 * w.sum()
        A = np.zeros_like(C)
        for k in range(2):
            for l in range(2):
                A[2 * i + k, 2 * j + l] = w * (T[i, k] * T[j, l]).sum(1)
        tests.append(A)
    A = tests[0] - tests[1]
    R = L - X @ (H @ L)
    B = R.T @ A @ R
    ev = np.linalg.eigvalsh(0.5 * (B + B.T))
    rng = np.random.default_rng(8462)
    q = np.concatenate(
        [rng.standard_normal((1000, len(ev))) ** 2 @ ev for _ in range(40)]
    )
    print(
        h,
        "observed",
        [r @ a @ r for a in tests],
        r @ A @ r,
        "MC median,95%,one-sided p",
        np.percentile(q, [50, 95]),
        (1 + sum(q >= r @ A @ r)) / (len(q) + 1),
    )


for k in [639, 690]:
    print(k)
    for L in [1, 2, 3]:
        compare(load(k), L)
