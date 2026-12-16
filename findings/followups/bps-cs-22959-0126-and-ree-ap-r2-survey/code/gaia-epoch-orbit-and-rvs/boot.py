from astro import *

D = data(floor=0.02624)


def kep(D, P, e, phase):
    t, d, h, p, y, err, n, F = D
    M = t * 2 * np.pi / P + phase
    E = M.copy()
    for _ in range(12):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    c, s = np.cos(h), np.sin(h)
    x = np.cos(E) - e
    z = np.sin(E) * np.sqrt(1 - e**2)
    X = np.c_[design(D), c * x, s * x, c * z, s * z]
    b = np.linalg.lstsq(X / err[:, None], y / err, rcond=None)[0]
    return (y - X @ b) / err, b


def ecc(D):
    f = lambda p: kep(D, *p)[0]
    ans = min(
        [
            least_squares(f, [85.13, e, p], bounds=([83, 0, -15], [87, 0.89, 15]))
            for p in np.arange(-3, 3.1, 1)
            for e in (0.05, 0.5)
        ],
        key=lambda a: a.cost,
    )
    r, b = kep(D, *ans.x)
    return np.r_[ans.x, r @ r, elements(b)]


def groups(t):
    return np.r_[0, np.cumsum(np.diff(t) > 1.0)]


if __name__ == "__main__":
    z = fit(D, 84, 86)
    P = z[0]
    print("base", z, "ecc", ecc(D))
    print("fov", *[fit(D[:, D[-1] == i], 84, 86).round(4) for i in [1, 2]])
    g = groups(D[0])
    u = np.unique(g)
    print("groups", len(u))
    a = linear(D, P)
    r = a[2]
    m = D[4] - r
    print("rms", np.std(linear(D)[2]), np.std(r), "b", a[1])
    null = linear(D)
    res = null[2]
    nullm = D[4] - res
    rng = np.random.default_rng(7129)
    boot = []
    for j in range(2500):
        d = D.copy()
        d[4] = m + r * rng.choice([-1, 1], len(u))[g] * np.sqrt(160 / 150)
        boot.append(fit(d, 84, 86))
    b = np.array(boot)
    np.save("boot", b)
    print("bootstrap", np.percentile(b[:, :6], [16, 50, 84], axis=0))
    l = []
    cv = []
    dels = []
    for j in u:
        test = g == j
        d = D[:, ~test]
        pp = fit(d, 84, 86)
        l.append(pp)
        for period in [None, pp[0]]:
            bb = linear(d, period)[1]
            T = D.copy()
            T[4] = 0
            if period is None:
                X = design(T)
            else:
                t, _, h = T[:3]
                q = 2 * np.pi * t / period
                s, c = np.sin(h), np.cos(h)
                X = np.c_[
                    design(T),
                    c * np.cos(q),
                    s * np.cos(q),
                    c * np.sin(q),
                    s * np.sin(q),
                ]
            cv.append(sum((D[4, test] - X[test] @ bb) ** 2))
    print(
        "LOO",
        np.min(l, 0)[:6],
        np.max(l, 0)[:6],
        "cv rms",
        np.sqrt(np.array(cv).reshape(-1, 2).sum(0) / 160),
    )
    # Fast projected grid, use same 2-1000 day search and clustered Rademacher null
    t, d, h, p, y, e, n, F = D
    s, c = np.sin(h), np.cos(h)
    X = design(D) / e[:, None]
    Q = np.linalg.qr(X)[0]
    proj = np.eye(len(y)) - Q @ Q.T
    f = np.arange(0.001, 0.5, 1 / (12 * np.ptp(t)))
    Y = np.eye(len(u))[g] * (res / e)[:, None]
    signs = rng.choice([-1.0, 1.0], (len(u), 3000))
    mx = np.zeros(signs.shape[1])
    best = 0
    for i in range(0, len(f), 180):
        ang = f[i : i + 180, None] * 2 * np.pi * t
        U = (
            np.stack(
                [c * np.cos(ang), s * np.cos(ang), c * np.sin(ang), s * np.sin(ang)],
                axis=2,
            )
            / e[None, :, None]
        )
        R = np.linalg.qr(proj @ U)[0].transpose(0, 2, 1)
        score = R @ Y
        best = max(best, np.sum(score.sum(axis=2) ** 2, axis=1).max())
        mx = np.maximum(mx, np.max(np.sum((score @ signs) ** 2, axis=1), axis=0))
    print("global", best, np.percentile(mx, [50, 95, 99, 100]), sum(mx >= best))
    np.save("null", mx)
