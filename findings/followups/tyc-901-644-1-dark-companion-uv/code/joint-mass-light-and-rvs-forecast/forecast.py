from dynamics import *


def combined(D, t, v, s, floor=0.1, accel=False):
    at, p, pf, y, sig = D
    z0, _ = skyfit(D, floor)

    def fun(z, report=False):
        X = coeff(at, p, pf, *z)
        if accel:
            X = np.c_[X, ((at - 2739.375) / 365.25)[:, None] ** 2 * X[:, :2]]
        er = np.hypot(sig, floor)
        h = np.linalg.lstsq(X / er[:, None], y / er, rcond=None)[0]
        a, i, w = elements(h[:9])
        V = np.c_[np.ones(len(t)), wave(t, *z, w)]
        b = np.linalg.lstsq(V / s[:, None], v / s, rcond=None)[0]
        if report:
            return np.r_[z, h[:9], b, h[9:]]
        return np.r_[(y - X @ h) / er, (v - V @ b) / s]

    sol = least_squares(fun, z0[:3], bounds=([900, 0.05, 3100], [3200, 0.94, 3750]))
    a = fun(sol.x, True)

    def allres(q):
        X = coeff(at, p, pf, *q[:3])
        if accel:
            X = np.c_[X, ((at - 2739.375) / 365.25)[:, None] ** 2 * X[:, :2]]
        w = elements(q[3:12])[2]
        return np.r_[
            (y - X @ np.r_[q[3:12], q[14:]]) / np.hypot(sig, floor),
            (v - q[12] - q[13] * wave(t, *q[:3], w)) / s,
        ]

    J = approx_derivative(allres, a, method="3-point", rel_step=1.0e-6)
    cov = np.linalg.inv(J.T @ J) * max(1, sol.fun @ sol.fun / (len(sol.fun) - len(a)))
    return a, cov, sol.fun @ sol.fun


def forecast():
    data = along()
    t, v, s = np.loadtxt(
        "velocities.csv", delimiter=",", skiprows=1, usecols=(0, 1, 2)
    ).T
    skyparams, _ = skyfit(data, 0.1)
    w = elements(skyparams[3:])[2]
    _, _, chi0 = fitrv(t, v, s, *skyparams[:3], w)
    s *= np.sqrt(max(1, chi0 / (len(v) - 2)))
    for floor, acc in [(0.1, False), (0.05, False), (0.15, False), (0.1, True)]:
        z, C, chi = combined(data, t, v, s, floor, acc)
        print(
            "fit",
            floor,
            acc,
            chi,
            z[:3],
            z[12:14],
            np.sqrt(C.diagonal()[12:14]),
            date(z[2] + 2 * z[0]),
        )
    z, C, chi = combined(data, t, v, s)
    g = np.cumsum(np.r_[0, np.diff(data[0]) > 1.5])
    drop = []
    for j in np.unique(g):
        zz, _, _ = combined(data[:, g != j], t, v, s)
        drop.append(zz[2] + 2 * zz[0])
    print("drop AL group", len(drop), date(min(drop)), date(max(drop)))
    g = np.cumsum(np.r_[0, np.diff(t) > 1.5])
    drop = []
    for j in np.unique(g):
        k = g != j
        zz, _, _ = combined(data, t[k], v[k], s[k])
        drop.append(zz[2] + 2 * zz[0])
    print("drop RV group", len(drop), date(min(drop)), date(max(drop)))
    rng = np.random.default_rng(901)
    draws = rng.multivariate_normal(z, C, 30000).T
    P, e, T = draws[:3]
    gamma, K = draws[12:14]
    a, i, w = elements(draws[3:12].T)
    M, beta, kdark = reduce(
        P, e, i, w, T, a, draws[7] + 0.0583081, K, rng.normal(0.628, 0.013, len(K))
    )
    print("M beta Kdark", summarize(M), summarize(100 * beta), summarize(kdark))
    print("periastron", list(map(date, summarize(T + 2 * P))))
    for j in [-1, 1]:
        f = (0 if j == -1 else np.pi) - w
        E = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(f / 2))
        tt = T + 2 * P + (E - e * np.sin(E)) * P / (2 * np.pi)
        print(
            "extrema",
            j,
            list(map(date, summarize(tt))),
            summarize(gamma + K * (-j + e * np.cos(w))),
        )
    ds = np.arange(day("2028-11-01"), day("2029-05-01"))
    with open("forecast.csv", "w", newline="") as h:
        out = csv.writer(h)
        out.writerow(["date", "t", "rv16", "rv50", "rv84"])
        for dt in ds:
            val = summarize(gamma + K * wave(dt, P, e, T, w))
            out.writerow([date(dt).date(), dt, *val])
            if date(dt).day in [1, 15]:
                print(date(dt).date(), val)
    np.savetxt("solution.csv", z, delimiter=",")


if __name__ == "__main__":
    forecast()
