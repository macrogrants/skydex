from orbit import *
from datetime import date, timedelta

r = rows("nss_two_body_orbit")[0]
bias = float(rows("gaia_source")[0]["tentative_parallax_bias"])


def mass(f, m=0.58546, beta=0):
    x = f + m
    for j in range(15):
        x = x - ((1 - beta) * x - beta * m - f ** (1 / 3) * (m + x) ** (2 / 3)) / (
            1 - beta - 2 / 3 * (f / (m + x)) ** (1 / 3)
        )
    return x


def props(z):
    P, e, T = z[:3]
    a, i, w = elements(z[3:])
    p = z[7]
    return np.array(
        [
            P,
            e,
            T,
            a,
            np.degrees(i),
            np.degrees(w) + 180,
            p,
            mass((a / (p - bias)) ** 3 / (P / 365.25) ** 2),
        ]
    )


def checks():
    a = np.genfromtxt("longarc_epochs.csv", delimiter=",", names=True)
    scans = np.array(
        [
            (a["t"] - 2010) * 365.25,
            np.radians(a["theta"]),
            a["pf_al"],
            a["eta"],
            a["sig"],
        ]
    )
    refit, res = skyfit(scans, 0)
    print("Parameter order: period, e, T, a0, i, omega, parallax, corrected M2")
    print(
        "Refit of Longarc reduction", len(a), a["n_ccd"].sum(), props(refit), res @ res
    )
    print("Longarc blind search", rows("longarc")[0])
    print("Gaia masses", rows("nss_masses")[0])
    print(
        "Gaia valid RVs",
        sum(z["rv_validity_flag"] == "true" for z in rows("PARAMETERS_RVS_SINGLE")),
    )
    d = along()
    t, p, pf, y, s = d
    z, r0 = skyfit(d)
    print("AGIS", props(z), r0 @ r0, abs(r0).max())
    er = np.hypot(s, 0.05)
    X = coeff(t, p, pf, *z[:3])
    L = X[:, :5]
    orb = X[:, 5:] @ z[8:]

    def lin(X, Y, keep):
        h = np.linalg.lstsq((X / er[:, None])[keep], (Y / er)[keep], rcond=None)[0]
        return h, np.sum(((Y - X @ h) / er)[keep] ** 2)

    dt = (t - 2739.375) / 365.25
    H = np.column_stack([f(m * p) for m in (2, 3, 4, 5) for f in (np.sin, np.cos)])
    for A in (
        L,
        np.c_[L, L[:, :2] * dt[:, None] ** 2, L[:, :2] * dt[:, None] ** 3],
        np.c_[L, H],
    ):
        print("linear", lin(A, y, t > 0))
    for k in (t < 2706, t >= 2706):
        print("5p half", lin(L, y, k), "projected", lin(L, L @ z[3:8] + orb, k))
    for floor in (0, 0.2):
        print("floor", floor, props(skyfit(d, floor)[0]))
    print("max at", t[abs(r0).argmax()])
    good = abs(r0) < 3
    print("clip", good.sum(), props(skyfit(d[:, good])[0]))
    groups = np.cumsum(np.r_[0, np.diff(t) > 1.5])
    jack = np.array([props(skyfit(d[:, groups != j])[0]) for j in np.unique(groups)])
    print(len(jack), "jack", jack.min(0), jack.max(0))

    def extra(v):
        A = np.c_[coeff(t, p, pf, *v), H] / er[:, None]
        h = np.linalg.lstsq(A, y / er, rcond=None)[0]
        return y / er - A @ h, h[:9]

    q = least_squares(lambda u: extra(u)[0], z[:3]).x
    rr, h = extra(q)
    print("harmonic", props(np.r_[q, h]), rr @ rr)
    for k in [t < 2850, t > 2600, abs(t - 2410) > 65, abs(t - 3314) > 65]:
        print("subset", k.sum(), props(skyfit(d[:, k])[0]))
    np.savez("sky.npz", t=t, orb=orb, y=y - L @ z[3:8], er=er, jack=jack)


def mc():
    keys = "ra dec parallax pmra pmdec semi_major_axis arg_periastron pos_ascending_node inclination eccentricity period t_periastron".split()
    C = np.eye(12)
    C[np.tril_indices(12, -1)] = arr(r, "correlations")
    C = C + C.T - np.eye(12)
    print("covariance min eigenvalue", np.linalg.eigvalsh(C).min())
    rng = np.random.default_rng(1328)
    x = np.array([float(r[k]) for k in keys])
    s = np.array([float(r[k + "_error"]) for k in keys])
    _, _, p, _, _, a, w, _, i, e, P, T = (
        x + rng.standard_normal((200000, 12)) @ np.linalg.cholesky(C).T * s
    ).T
    T += 2739.375
    m = rng.normal(0.58546, 0.013, len(p))

    def pct(v):
        return np.round(np.percentile(v, [2.5, 16, 50, 84, 97.5]), 5)

    for delta in [0, bias]:
        b = a / (p - delta)
        f = b**3 / (P / 365.25) ** 2
        M = mass(f, m)
        K = 2 * np.pi * 1731.45684 * b * np.sin(np.radians(i)) / P / np.sqrt(1 - e**2)
        print(
            "bias",
            delta,
            "d",
            pct(1000 / (p - delta)),
            "f",
            pct(f),
            "AMRF",
            pct((f / m) ** (1 / 3)),
            "K",
            pct(K),
            "M",
            pct(M),
            "fractions >1.35,1.4",
            np.mean(M > 1.35),
            np.mean(M > 1.4),
        )
        if delta == 0:
            raw = M
    print(
        "primary dependence",
        [
            (v, round(float(mass(np.median(f), v)), 3))
            for v in [0.50, 0.58546, 0.64, 0.70]
        ],
        "beta .05",
        mass(np.median(f), 0.58546, 0.05),
    )
    base = date(2010, 1, 1)
    for j in [4, 5, 6]:
        print(
            "periastron",
            j,
            [str(base + timedelta(days=float(u))) for u in pct(T + j * P)],
        )

    def predict(y, month, day):
        t = (date(y, month, day) - base).days
        return K * wave(t, P, e, T, np.radians(w))

    for v in [
        predict(2027, 2, 15),
        predict(2028, 5, 15),
        predict(2029, 2, 15),
        predict(2028, 5, 15) - predict(2027, 2, 15),
        predict(2029, 2, 15) - predict(2028, 5, 15),
    ]:
        print("plan", pct(v))
    dates = np.arange((date(2027, 1, 1) - base).days, (date(2030, 1, 1) - base).days, 2)
    rv = np.array(
        [
            K[:4000] * wave(day, P[:4000], e[:4000], T[:4000], np.radians(w[:4000]))
            for day in dates
        ]
    )
    for j in range(0, len(dates), 30):
        print(base + timedelta(days=int(dates[j])), pct(rv[j]))
    np.savez(
        "mc.npz", dates=dates, rv=np.percentile(rv, [16, 50, 84], axis=1), M=M, raw=raw
    )


if __name__ == "__main__":
    checks()
    mc()
