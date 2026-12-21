from paper import *


def offset():
    _, (n, e), _, t, a, X, y, err = original()
    n, e = n[-len(t) :], e[-len(t) :]
    q = 0.0707
    p = 0.0232
    pe = np.hypot(q, p)
    th = 1.943
    tau = (t - t0) / 81.62 + q * n + p * e
    beta = 0.6566 + p * n - q * e
    r = tau * tau + beta * beta
    f = 0.642
    z = A(r)
    F = f * z / (1 + f * (z - 1))
    alg = (
        th
        * F
        / (r + 2)
        * (-tau * np.cos(a - np.arctan2(p, q)) + beta * np.sin(a - np.arctan2(p, q)))
    )
    for moving in [False, True]:
        V = (F - f)[:, None] * X[:, : 4 if moving else 2]
        W = np.c_[X, V] / err[:, None]
        b = np.linalg.lstsq(W, (y - alg) / err, rcond=None)[0]
        cov = np.linalg.inv(W.T @ W)
        print(
            "offset E,N + relative motion",
            moving,
            b[9:],
            np.sqrt(cov.diagonal()[9:]),
            "ellipse 95% semimajor",
            np.sqrt(5.991 * np.linalg.eigvalsh(cov[9:11, 9:11])[-1]),
        )


if __name__ == "__main__":
    offset()
