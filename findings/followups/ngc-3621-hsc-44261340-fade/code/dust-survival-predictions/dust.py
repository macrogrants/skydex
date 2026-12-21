"""Broadband consistency checks. Approximations described in README."""

from sed import *
from scipy.optimize import least_squares


def resp(name):
    lam, tr = pd.read_csv(name + ".txt").values.T
    x = lam / 1e4
    wt = tr * np.gradient(np.log(x))
    return x, wt / wt.sum()


keys = [
    "ACS_WFC.F435W",
    "ACS_WFC.F555W",
    "ACS_WFC.F814W",
    "2MASS.J",
    "2MASS.H",
    "2MASS.Ks",
    "IRAC.I1",
    "IRAC.I2",
    "MIRI.F770W",
    "MIRI.F2100W",
    "NIRCam.F200W",
    "NIRCam.F444W",
    "MIRI.F1000W",
    "MIRI.F1500W",
    "MIRI.F2550W",
]
curve = [resp(n) for n in keys]


def band(i, T, l=1, tau=0, p=1.5):
    x, w = curve[i]
    T, l, tau = [np.asarray(v)[..., None] for v in (T, l, tau)]
    return np.sum(bb(x, T, l) * w * np.exp(-tau * (0.55 / x) ** p), axis=-1)


def solve2(f):
    t = brentq(lambda t: band(8, t) / band(9, t) - f[0] / f[1], 90, 900)
    return t, f[1] / band(9, t)


def absorbed(T, tau, p):
    x = np.geomspace(0.1, 100, 400)
    a = bb(x, T) / x
    return (
        np.sum(
            a * (1.0 - np.exp(-np.asarray(tau)[..., None] * (0.55 / x) ** p)), axis=-1
        )
        / a.sum()
    )


def cold():
    for f in [
        [8.18, 23.75],
        [8.60, 30.98],
        [9.28, 33.13],
        [8.23, 28.65],
        [7.0, 38.0],
        [10.0, 18.0],
    ]:
        t, l = solve2(f)
        print(
            "single dust",
            f,
            round(t),
            round(l),
            round(R(t, l), 1),
            "model Jy x1e6 F444,10,15,25.5",
            np.round([band(i, t, l) for i in range(11, 15)], 2),
        )


def progenitor():
    # HST aperture correction is approximate. Test alternatives and luminosity scale.
    rows = []
    for label, y, e in [
        ("optNIR", [0.165, 2.85, 10, 9.6, 12.5], [0.04, 0.42, 4.5, 2.1, 2.4]),
        (
            "including differences",
            [0.165, 2.85, 10, 9.6, 12.5, 10.0, 9.0],
            [0.04, 0.42, 4.5, 2.1, 2.4, 3.0, 3.0],
        ),
        (
            "low flux",
            [0.14, 2.30, 6, 8.0, 10.0, 8.0, 7.8],
            [0.04, 0.42, 4.5, 2.1, 2.4, 3.0, 3.0],
        ),
    ]:
        for t in range(2100, 4001, 50):

            def err(u):
                lum, extra = u
                return (
                    np.array(
                        [
                            band(i + 1, t, lum * 1e4, (0.22 + extra) / 1.086)
                            for i in range(len(y))
                        ]
                    )
                    - y
                ) / e

            fit = least_squares(err, [5.0, 0.5], bounds=([0.4, 0.0], [40.0, 12.0]))
            rows.append([label, t, fit.x[0] * 1e4, fit.x[1], (fit.fun**2).sum()])
    df = pd.DataFrame(rows, columns=["label", "T", "L_sun", "extra_AV", "score"])
    df.to_csv("early_sed.csv", index=False)
    for name, s in df.groupby("label"):
        print(
            name,
            "best and alternatives",
            s.nsmallest(1, "score").round(2).values,
            s[s["T"].isin([2450, 3000, 3500])].round(2).values,
        )


def survivor(temp, lum, av, p, flux, start, alpha, dates):
    # Absorbing sectors intercept a fixed fraction of the sky, including the line of sight.
    # Use an effective dust temperature. Radiated power is the intercepted stellar power.
    now = 2024.45
    tau = av / 1.086
    star = np.array([band(i, temp, lum, tau, p) for i in [8, 9]])
    t0, L0 = solve2(flux - star)
    frac = L0 / (lum * absorbed(temp, tau, p))

    def state(y):
        age = (
            (np.asarray(y) - start) / (now - start)
            if start != 0
            else np.ones_like(np.asarray(y, dtype=float))
        )
        opt = tau / age**2
        return opt, t0 * age ** (-alpha), frac * lum * absorbed(temp, opt, p)

    def light(i, y):
        depth, T, P = state(y)
        return band(i, temp, lum, depth, p) + band(i, T, P)

    def ratio(i, y):
        return light(i, y) / band(i, temp, lum)

    def tail(i):
        z = light(i, dates)
        return z[dates < 2016].mean() - z[dates >= 2016].mean()

    return [
        temp,
        lum,
        av,
        p,
        *flux,
        start,
        alpha,
        t0,
        L0,
        frac,
        *star,
        ratio(2, 2023.99),
        ratio(5, 2013.0),
        state(2013.0)[1],
        tail(6),
        tail(7),
        *[band(i, temp, lum) - light(i, dates).mean() for i in [6, 7]],
        *[light(i, now) for i in [10, 11, 12, 13, 14]],
        *[light(i, 2028.45) for i in [10, 11, 8, 9]],
        light(2, 2028.45),
    ]


def survey():
    dates = np.load("temporal1.npz")["year"][2:]
    rows = []
    for temp, lum in [(2450, 39000), (2450, 50000), (3000, 60000), (3500, 80000)]:
        for av in [6.0, 8.0, 12.0, 16.0, 20.0, 30.0, 50.0, 80.0]:
            for p in [1.0, 1.5, 2.0]:
                for flux in [[8.18, 23.75], [8.6, 30.98]]:
                    for start in [
                        0,
                        2004.6,
                        2006.0,
                        2008.0,
                        2010.0,
                        2011.0,
                        2012.0,
                        2012.75,
                    ]:
                        for alpha in [0.4, 0.5] if start else [0]:
                            rows.append(
                                survivor(temp, lum, av, p, flux, start, alpha, dates)
                            )
    df = pd.DataFrame(
        rows,
        columns="Tstar Lstar Av p F77 F21 event alpha Tdust Ldust fcover direct77 direct21 I23 K13 T13 tail36 tail45 drop36 drop45 F200 F444 F10 F15 F255 N200 N444 N77 N21 I28".split(),
    )
    df.to_csv("survivors.csv", index=False)
    for trial in [
        (2450, 39000, 20, 1.5),
        (2450, 50000, 30, 1.5),
        (3500, 80000, 20, 1.5),
    ]:
        t, l, a, p = trial
        sub = df[
            (df.Tstar == t)
            & (df.Lstar == l)
            & (df.Av == a)
            & (df.p == p)
            & (df.F77 == 8.18)
            & (df.alpha != 0.4)
        ]
        print(
            trial,
            sub[
                "event Tdust Ldust fcover I23 K13 T13 tail36 tail45 drop36 drop45 F200 F444 N200 N444 N77 N21".split()
            ]
            .round(3)
            .to_string(index=False),
        )
    # Broad compatibility windows, not weights or a statistical test
    opt = (df.I23 <= 0.05) & (df.K13 <= 0.30) & (df.T13 < 1500) & (df.fcover < 1)
    warm = (df.tail36.between(-1.5, 4)) & (df.tail45.between(-1.5, 4))
    old = (df.drop36.between(5.0, 17.0)) & (df.drop45.between(4.0, 16.0))
    print(
        df.assign(opt=opt, warm=opt & warm, old=opt & warm & old)
        .groupby("event")[["opt", "warm", "old"]]
        .sum()
    )
    print(
        df[opt & warm & old]
        .groupby("event")[["Lstar", "Av", "F200", "F444", "N77", "N21"]]
        .agg(["min", "max"])
        .round(2)
        .to_string()
    )


if __name__ == "__main__":
    cold()
    progenitor()
    survey()
