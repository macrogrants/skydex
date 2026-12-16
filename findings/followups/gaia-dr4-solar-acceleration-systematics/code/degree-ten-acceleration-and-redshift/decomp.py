from basis import *


def breakdown(u, e, n, y, s, b):
    X = vsh(u, e, n, 2, E).reshape(len(y), -1)
    M = X[:, :6]
    a = np.repeat(u @ G[0] > 0, 2)[:, None]
    Z = np.c_[M * a, M * (~a)]
    white = np.diag(s * s)
    C = kernel(u, e, n, y, s, b)
    for name, V in [("W", white), ("G", C)]:
        h = fit(X, y, V, b >= 0)
        for lab, m in [("all", b >= 0), ("belt", b < 30), ("caps", b >= 45)]:
            A = fit(Z, y, V, m)
            q = A[0] - A[6]
            t = q @ X
            z = t * (h @ y)
            r = q - t @ h
            print(
                name,
                lab,
                "split T S s22 residual err",
                np.round(
                    [
                        q @ y,
                        sum(z[6:11]),
                        sum(z[11:]),
                        z[14],
                        r @ y,
                        np.sqrt(r @ C @ r),
                    ],
                    3,
                ),
            )
            if lab == "belt":
                k = fit(X, y, V, m)
                print("belt fitted Q", np.round((t * (k @ y))[11:], 3))


if __name__ == "__main__":
    for v in [639, 690, 436]:
        print(v)
        breakdown(*load(v))
