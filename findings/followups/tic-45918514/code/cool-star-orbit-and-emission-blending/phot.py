from orbit import *
from scipy.optimize import minimize_scalar


def basis(t, p, odd=True):
    a = 2 * np.pi * (t - t0) / p
    return np.array(
        [f(j * a) for j in ([2, 4, 1, 3] if odd else [2, 4]) for f in (np.cos, np.sin)]
    ).T


def regress(t, y, s, p, odd=True, detr=0):
    H = basis(t, p, odd)
    I = np.column_stack([1.0 * (s == k) for k in np.unique(s)])
    L = I * (t[:, None] - np.array([np.mean(t[s == k]) for k in np.unique(s)])) / 10
    X = np.c_[H, I] if detr == 0 else np.c_[H, I, L]
    h = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ h
    n = len(t)
    return h[: H.shape[1]], e, n * np.log(np.mean(e**2)) + len(h) * np.log(n)


def info(t, y, s, p=p0, detr=0, prt=True):
    h, e, b = regress(t, y, s, p, True, detr)
    dh = regress(t, y, s, p, False, detr)[-1] - b
    a = basis(np.linspace(-p * 0.24, p * 0.76, 1000, endpoint=False) + t0, p) @ h
    gap = a[500:].min() - a[:500].min()
    if prt:
        print(
            len(t),
            detr,
            "A2 phi rms BIC gap",
            np.round(
                [np.linalg.norm(h[:2]), np.arctan2(h[1], h[0]), np.std(e), dh, gap], 4
            ),
        )
    return gap, h


q = np.loadtxt("qlp.csv", delimiter=",")
s, n, qt, qy, det = q.T
qy = 100 * (qy - 1)
det = 100 * (det - 1)
g = pd.read_csv("PHOTOMETRY.csv")


def gaia(b):
    a = g.dropna(subset=[b + "_flux", b + "_obs_time"])
    t = bt(a[b + "_obs_time"])
    y = a[b + "_flux"].values
    return t, 100 * (y / np.median(y) - 1), t * 0


def fitp(sets, detr):
    def fun(p):
        return sum(
            len(y) * np.log(np.mean(regress(t, y, u, p, True, detr)[1] ** 2))
            for t, y, u in sets
        )

    return minimize_scalar(fun, bounds=[31.03, 31.18], method="bounded").x


def run():
    print("TESS", n.sum())
    info(qt, qy, s * 0)
    info(qt, qy, s)
    info(qt, qy, s, detr=1)
    for k in [36, 62, 63, 89, 90, 99]:
        use = s != k
        print("drop", k, end=" ")
        info(qt[use], qy[use], s[use])
    print("det")
    info(qt, det, s)
    for b in ["bp", "g", "rp"]:
        print(b, end=" ")
        info(*gaia(b))
    print(
        "periods per survey",
        fitp([(qt, qy, s)], 0),
        fitp([gaia("g")], 0),
        fitp([gaia("rp")], 0),
    )
    print("TESS sectors")
    for k in np.unique(s):
        i = s == k
        print(
            k,
            len(qy[i]),
            np.percentile(qy[i], [0, 50, 100]),
            "rms",
            np.std(regress(qt[i], qy[i], s[i], p0)[1]),
        )
    rng = np.random.default_rng(142)
    for dr in [0, 1]:
        h, e, b = regress(qt, qy, s, p0, True, dr)
        he, ee, be = regress(qt, qy, s, p0, False, dr)
        for step in [1.0, 3.0, 7.0, 40.0]:
            a = s * 1000 + np.floor(
                (qt - np.array([min(qt[s == v]) for v in s])) / step
            )
            _, ix = np.unique(a, return_inverse=True)
            X = basis(qt, p0)
            I = np.column_stack([1.0 * (s == k) for k in np.unique(s)])
            L = (
                I
                * (qt[:, None] - np.array([np.mean(qt[s == k]) for k in np.unique(s)]))
                / 10
            )
            Z = np.c_[I, L, X[:, :4]] if dr else np.c_[I, X[:, :4]]
            Xo = X[:, 4:] - Z @ np.linalg.lstsq(Z, X[:, 4:], rcond=None)[0]
            Q = np.linalg.qr(Xo)[0]
            stat = np.linalg.norm(ee @ Q)
            flips = rng.choice([-1, 1], (4000, ix.max() + 1))[:, ix]
            null = np.linalg.norm((flips * ee) @ Q, axis=1)
            print(
                "null sign groups,tail",
                dr,
                step,
                ix.max() + 1,
                np.mean(null >= stat - 1e-8),
            )


if __name__ == "__main__":
    run()
