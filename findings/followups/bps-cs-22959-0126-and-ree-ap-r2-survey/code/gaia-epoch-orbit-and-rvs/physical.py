from joint import *


def kphys(x):
    return (
        2
        * np.pi
        * x[1]
        / x[5]
        * np.sin(np.deg2rad(x[2]))
        * 149597870.7
        / (x[0] * 86400)
    )


def constrained(sign=1):
    def convert(y):
        x = init.copy()
        x[:7] += y * scale[:7]
        x[7] = sign * kphys(x)
        return x

    def fun(y):
        return like(convert(y))

    ans = minimize(
        fun,
        np.zeros(7),
        bounds=[
            (-5, 5),
            (-6, 6),
            (-5, (179.99 - init[2]) / 7),
            (-9, 9),
            (-9, 9),
            (-4, 4),
            (-6, 6),
        ],
        method="L-BFGS-B",
    )
    x = convert(ans.x)
    print(
        "dark",
        sign,
        ans.fun,
        x,
        astobj(x),
        "delay",
        abs(x[-1]) * x[0] * 86400 / 2 / np.pi / 299792.458,
    )
    return x


def stats():
    b = np.load("boot.npy")
    print(
        "delay",
        np.percentile(
            499 * b[:, 1] / b[:, 5] * np.sin(np.deg2rad(b[:, 2])), [16, 50, 84]
        ),
    )
    # profile absolute differences; estimate direct fixed-phase score with block sign flips
    g = groups(t)
    u = np.unique(g)

    def scores(x):
        v = rvmodel(x)
        a, d = interp(ab, v)
        sc = a.sum() / d.sum()
        return 2 * sc * a - d * sc**2

    g0 = minimize_scalar(
        lambda h: -power(ab, t * 0 + h), bounds=(-110, -50), method="bounded"
    ).x
    scores0 = scores([g0, 0])
    x = fitK(ab)
    print("K", x, g0)
    h = 0.05
    gradient = np.array(
        [
            (scores([g0 + h, 0]) - scores([g0 - h, 0])) / (2 * h),
            (scores([g0, h]) - scores([g0, -h])) / (2 * h),
        ]
    )
    J = np.c_[np.ones(N), -np.cos(t * 2 * np.pi / P + np.radians(phi))]
    a, b = interp(ab, g0 + 0 * t)
    s = a.sum() / b.sum()

    def fixed(u):
        r, d = interp(ab, t * 0 + u)
        return 2 * s * r - d * s * s

    w = -(fixed(g0 + h) - 2 * fixed(g0) + fixed(g0 - h)) / h**2
    r = gradient[1] - gradient[0] * np.average(J[:, 1], weights=w)
    U = np.bincount(g, weights=r)
    rnd = np.random.default_rng(120).choice([-1, 1], (80000, len(U))) @ U
    print("score flip", np.mean(abs(rnd) >= abs(U.sum())))
    for i in [0, 12.75, 16.28, -12.75]:
        v = minimize_scalar(
            lambda h: -power(ab, rvmodel([h, i])), bounds=(-110, -50), method="bounded"
        ).x
        dd = np.bincount(g, weights=scores(x) - scores([v, i]))
        print(i, v, dd.sum(), np.linalg.norm(dd), sum(dd > 0))
    print("strongest blind periods refined")
    for p in [2.568, 2.597, 2.499, 85.13]:
        tab = np.loadtxt("rvscan.csv", delimiter=",")
        P0 = tab[np.argmin(abs(tab[:, 0] - p)), 0]
        print(P0, run(ab, P0, phi))


if __name__ == "__main__":
    constrained()
    constrained(-1)
    stats()
