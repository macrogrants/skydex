from data61 import *
from scipy.optimize import least_squares
from scipy.stats import chi2
import matplotlib.pyplot as plt


def ast(k="strict", harm=(3, 5), floor=0, daily=False, drop=()):
    d = raw(k)
    t, ang, pf, y, err, n, tf, cf = d.T
    good = np.ones(len(t), bool)
    for day in drop:
        good &= abs(t - day) > 0.6
    t, ang, pf, y, err, n, tf, cf = d[good].T
    h = np.deg2rad(ang)
    s, c = np.sin(h), np.cos(h)
    yr = (t - 2739.375) / 365.25
    X = np.c_[s, c, yr * s, yr * c, pf]
    for j in harm:
        X = np.c_[X, np.cos(j * h), np.sin(j * h)]
    gr = np.r_[0, np.cumsum(np.diff(t) > 0.3)]
    err = np.hypot(err, floor)
    if daily:
        err *= np.sqrt(np.bincount(gr)[gr])
    return t, s, c, X, y, err, gr


def linear(k="strict", harm=(3, 5), floor=0, daily=False, drop=(), detail=False):
    t, s, c, X, y, err, gr = ast(k, harm, floor, daily, drop)
    tau = (t - t0) / 61
    den = tau * tau + 1.535**2 + 2
    amp = den / np.sqrt(den**2 - 4)
    v = 1 - 1 / amp
    V = np.c_[s * v, c * v]
    moving = np.c_[V, V * tau[:, None]]
    T = []

    def fit(M):
        K = np.linalg.pinv(M / err[:, None])
        b = K @ (y / err)
        r = (y - M @ b) / err
        return r @ r, b, K @ K.T, r

    null = fit(X)[0]
    for sign in [-1, 1]:
        G = np.c_[s * tau - sign * 1.535 * c, c * tau + sign * 1.535 * s] / den[:, None]
        M = np.c_[X, G]
        ch, b, C, r = fit(M)
        T.append((ch, G, b, C, r))
    ch, G, b, C, r = min(T, key=lambda x: x[0])

    def theta(ch, b, C, r):
        u = b[-2:]
        th = np.linalg.norm(u)
        se = np.sqrt(u @ C[-2:, -2:] @ u) / th * np.sqrt(max(1, ch / (len(t) - len(b))))
        return np.round([th, se, th / se], 3)

    if detail:
        print(
            "models",
            k,
            harm,
            "null, lens, VIM, moving, joint static, joint moving",
            np.round(
                [
                    null,
                    ch,
                    *[
                        fit(np.c_[X, z])[0]
                        for z in [V, moving, np.c_[V, G], np.c_[moving, G]]
                    ],
                ],
                2,
            ),
        )
        print(
            "joint theta static moving",
            theta(*fit(np.c_[X, V, G])),
            theta(*fit(np.c_[X, moving, G])),
        )
        print("moving coefficients", fit(np.c_[X, moving])[1][-4:])
        print("raw pi,pm", b[4], b[2:4])
        for P in [X, np.c_[X, V], np.c_[X, moving]]:
            print("block wild", wild(P, [j[1] for j in T], y, err, gr))
    return np.r_[
        len(t),
        len(set(gr)),
        theta(ch, b, C, r),
        null - ch,
        fit(np.c_[X, V])[0] - ch,
        fit(np.c_[X, moving])[0] - ch,
    ]


def wild(X, G, y, err, g):
    # Rademacher multiplier by observing cluster; condition on observed residual magnitudes.
    A = X / err[:, None]
    Q = np.linalg.qr(A)[0]
    r = y / err - Q @ (Q.T @ (y / err))
    R = []
    for Z in G:
        W = Z / err[:, None]
        u = np.linalg.qr(W - Q @ (Q.T @ W))[0]
        R.append(np.array([np.bincount(g, r * v) for v in u.T]))
    R = np.vstack(R)

    def stat(m):
        return np.max(np.sum((R @ m).reshape(2, 2, -1) ** 2, axis=1), axis=0)

    obs = stat(np.ones(R.shape[1]))[0]
    trial = stat(np.random.default_rng(61).choice([-1.0, 1.0], (R.shape[1], 80000)))
    return (
        obs,
        (1 + sum(trial >= obs - 1e-9)) / (len(trial) + 1),
        np.percentile(trial, [95, 99]),
    )


def main():
    print("N groups radius error ratio improvement over null, static, moving")
    for k in ["strict", "all", "paper", "mad"]:
        for h in [(), (3, 5), (2, 3, 4, 5, 6, 7)]:
            print(k, h, linear(k, h, detail=h == (3, 5) and k in ("strict", "paper")))
    for daily in [False, True]:
        for floor in [0, 0.15, 0.3]:
            print(
                "equal-group",
                daily,
                "floor",
                floor,
                linear("strict", floor=floor, daily=daily),
            )
    days = [2071.7, 2101, 2123, 2258, 2289.46]
    for drop in [[x] for x in days] + [days[3:], days[:3], days, days[2:4]]:
        print(drop, linear(drop=drop))


if __name__ == "__main__":
    main()
