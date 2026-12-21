from orbit import *
from datetime import datetime, timedelta


def approx_derivative(fun, z, method, rel_step):
    step = rel_step * np.maximum(np.abs(z), 1.0e-3)
    return np.array(
        [(fun(z + u) - fun(z - u)) / (2 * size) for u, size in zip(np.diag(step), step)]
    ).T


def date(t):
    return datetime(2010, 1, 1) + timedelta(days=float(t))


def day(d):
    return (datetime.fromisoformat(d) - datetime(2010, 1, 1)).total_seconds() / 86400


def masses(a1, P, m1):
    f = a1**3 / (P / 365.25) ** 2
    m = np.ones_like(f)
    for j in range(14):
        m -= (m**3 / (m + m1) ** 2 - f) / ((m + 3 * m1) * m**2 / (m + m1) ** 3)
    return m


def reduce(P, e, i, w, T, a, pl, K, m1):
    a1 = K * 86400 * P * np.sqrt(1 - e * e) / (2 * np.pi * 149597870.7 * np.sin(i))
    m = masses(a1, P, m1)
    beta = m / (m + m1) * (1 - a / (pl * a1))
    return m, beta, K * a / (pl * a1)


def fitrv(t, v, s, P, e, T, w):
    g = wave(t, P, e, T, w)
    X = np.c_[np.ones(len(g)), g] / s[:, None]
    y = v / s
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ b
    chi = r @ r
    cov = np.linalg.inv(X.T @ X) * max(1, chi / (len(y) - 2))
    return b, np.sqrt(cov.diagonal()), chi


def rvdraw(t, v, s, P, e, T, w, rng):
    g = wave(t[:, None], P, e, T, w)
    weights = s**-2
    x = weights @ g / weights.sum()
    y = np.average(v, weights=weights)
    h = g - x
    a = np.sum(weights[:, None] * h * h, axis=0)
    K = (weights * (v - y)) @ h / a
    res = (v[:, None] - y - K * h) / s[:, None]
    sc = np.sqrt(np.maximum(1, (res * res).sum(0) / (len(v) - 2)))
    K += sc * rng.normal(size=len(P)) / np.sqrt(a)
    return K, y - x * K + sc * rng.normal(size=len(P)) / np.sqrt(weights.sum())


def summarize(x):
    return np.round(np.percentile(x, [16, 50, 84], axis=0), 5)


def sky(data, floor=0.1):
    z, r = skyfit(data, floor)
    t, p, pf, y, s = data

    def res(q):
        return (coeff(t, p, pf, *q[:3]) @ q[3:] - y) / np.hypot(s, floor)

    J = approx_derivative(res, z, method="3-point", rel_step=1.0e-6)
    cov = np.linalg.inv(J.T @ J) * max(1, r @ r / (len(t) - len(z)))
    return z, cov


def parent(n, rng, m1, inputs=False):
    r = rows("orbit_dr4")[0]
    labels = "ra dec parallax pmra pmdec period t_periastron eccentricity inclination arg_periastron pos_ascending_node semi_major_axis center_of_mass_velocity semi_amplitude_primary".split()
    sig = np.array([float(r[k + "_error"]) for k in labels])
    mean = np.array([0.0, 0.0] + [float(r[k]) for k in labels[2:]])
    C = np.eye(14)
    idx = np.tril_indices(14, -1)
    C[idx] = arr(r, "correlations")
    C = C + C.T - np.eye(14)
    d = rng.multivariate_normal(mean, C * np.outer(sig, sig), n).T
    P, T, e, i, w, node, a, g, K = d[5:]
    if inputs:
        return P, e, np.radians(i), a, d[2] + 0.0583081, K
    return reduce(P, e, np.radians(i), w, T, a, d[2] + 0.0583081, K, m1)


def report(label, m, b, k):
    print(
        label, "M, beta percent, Kdark", summarize(m), summarize(b * 100), summarize(k)
    )
    print(
        "r",
        np.corrcoef(m, b)[0, 1],
        "M physical",
        summarize(m[b >= 0]),
        "beta95",
        100 * np.percentile(b[b >= 0], 95),
        "M at 1.8-2.0%",
        summarize(m[(b > 0.018) & (b < 0.020)]),
    )


def run():
    rng = np.random.default_rng(644)
    data = along()
    z, C = sky(data)
    a, i, w = elements(z[3:])
    print("sky", z[:3], z[7], a, np.degrees(i), np.degrees(w))
    t, v, s = np.loadtxt(
        "rv_epochs.csv", delimiter=",", skiprows=1, usecols=(1, 2, 3)
    ).T
    d = np.loadtxt("velocities.csv", delimiter=",", skiprows=1).T
    assert np.allclose(t, d[0], atol=0.001)
    for label, yy, ee in [
        ("catalogue", v, s),
        ("BOSZ", *d[1:3]),
        ("lowR", *d[3:5]),
        ("nonCa", *d[5:7]),
        ("Ca", *d[7:9]),
    ]:
        print(label, fitrv(t, yy, ee, *z[:3], w))
        xs = []
        groups = np.cumsum(np.r_[0, np.diff(t) > 1.5])
        for g in np.unique(groups):
            q = groups != g
            xs.append(fitrv(t[q], yy[q], ee[q], *z[:3], w)[0][1])
        print("leave group", min(xs), max(xs))
    dates = []
    for g in np.unique(np.floor(data[0])):
        zz, _ = skyfit(data[:, np.floor(data[0]) != g], 0.1)
        dates.append(zz[2] + 2 * zz[0])
    print("LOO periastron", date(min(dates)), date(max(dates)))
    n = 120000
    A = rng.multivariate_normal(z, C, n).T
    P, e, T = A[:3]
    a, i, w = elements(A[3:].T)
    pl = A[7] + 0.0583081
    print(
        "astrometry",
        summarize(P),
        summarize(e),
        summarize(a),
        summarize(np.degrees(i)),
        summarize(pl),
    )
    print("periastron", list(map(date, summarize(T + 2 * P))))
    m1 = rng.normal(0.628, 0.013, n)
    print("dark M", summarize(masses(a / pl, P, m1)))
    print("dark M higher primary", summarize(masses(a / pl, P, 0.74)))
    m, b, k = parent(n, rng, m1)
    report("parent", m, b, k)
    for label, yy, ee in [("BOSZ", *d[1:3]), ("catalogue", v, s)]:
        K, gamma = rvdraw(t, yy, ee, P, e, T, w, rng)
        print(label, "K and gamma", summarize(K), summarize(gamma))
        report(label, *reduce(P, e, i, w, T, a, pl, K, m1))


if __name__ == "__main__":
    run()
