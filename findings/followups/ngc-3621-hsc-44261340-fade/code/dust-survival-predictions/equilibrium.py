"""Partially covered star with wavelength-dependent optical depth and radiative equilibrium."""

from dust import *
from scipy.optimize import brentq

mw = 0.22 / 1.086
now = 2024.45
solar_kg = 1.98847e30
# Planck integral with dimensionless x = hc/lambda kT.
x = np.geomspace(0.002, 50.0, 300)
weight = x**4 / np.expm1(x)
weight /= weight.sum()


def eps(T, tau, p):
    wavelength = 1.0e6 * h * c / (k * x * np.asarray(T)[..., None])
    return np.sum(
        weight * (-np.expm1(-np.asarray(tau)[..., None] * (0.55 / wavelength) ** p)),
        axis=-1,
    )


def spec(i, T, L, tau, p, dust=False):
    xx, wt = curve[i]
    iT, iL, it = [np.asarray(a)[..., None] for a in (T, L, tau)]
    trans = np.exp(-it * (0.55 / xx) ** p)
    m = np.exp(-mw * (0.55 / xx) ** 1.5)
    return np.sum(bb(xx, iT, iL) * wt * m * (1 - trans if dust else trans), axis=-1)


def eqmodel(ts, ls, av, p, data, events):
    tau = av / 1.086

    def pure(i):
        return spec(i, ts, ls, 0, p)

    def direct(i):
        return spec(i, ts, ls, tau, p)

    def emit(i, t):
        return spec(i, t, 1.0, tau, p, True)

    a, b = data[0] - direct(8), data[1] - direct(9)
    T = brentq(lambda t: emit(8, t) / emit(9, t) - a / b, 70, 900)
    norm = b / emit(9, T)
    thermal = eps(T, tau, p)
    absfrac = eps(ts, tau, p)
    L = norm * thermal
    cover = L / (ls * absfrac)
    rad = R(T, ls * absfrac / thermal)
    # fiducial V-band opacity 100 cm2 g^-1 = 10 m2 kg^-1 for total mass
    mass = cover * 4 * np.pi * (rad * astronomical_unit) ** 2 * tau / 10 / solar_kg
    t = np.load("temporal1.npz")["year"][2:]
    years = np.r_[2013.0, t, 2023.99, now, 2026.97, 2028.45]
    ratio = np.array(
        [np.ones_like(years) if yr == 0 else (years - yr) / (now - yr) for yr in events]
    )
    depths = tau / ratio**2
    # Each covered element radiates outward through one effective surface
    rhs = T**4 * thermal * (eps(ts, depths, p) / absfrac) / ratio**2
    lo = np.zeros_like(rhs) + 20.0
    hi = np.zeros_like(rhs) + 5000.0
    for _ in range(25):
        mid = 0.5 * (lo + hi)
        below = mid**4 * eps(mid, depths, p) < rhs
        lo = np.where(below, mid, lo)
        hi = np.where(below, hi, mid)
    temp = (lo + hi) * 0.5
    bol = ls * cover * eps(ts, depths, p)
    amps = bol / eps(temp, depths, p)

    def flux(i, j):
        return spec(i, ts, ls, depths[:, j], p) + spec(
            i, temp[:, j], amps[:, j], depths[:, j], p, True
        )

    f1, f2 = [flux(i, slice(1, len(t) + 1)) for i in (6, 7)]

    def delta(f):
        return f[:, t < 2016].mean(axis=1) - f[:, t >= 2016].mean(axis=1)

    res = [
        flux(2, -4) / pure(2),
        flux(5, 0) / pure(5),
        temp[:, 0],
        delta(f1),
        delta(f2),
        pure(6) - f1.mean(axis=1),
        pure(7) - f2.mean(axis=1),
    ]
    for j in [-3, -2, -1]:
        res.extend([flux(i, j) for i in (10, 11, 8, 9)])
    res.extend([flux(i, -3) for i in (12, 13, 14)])
    for idx, yr in enumerate(events):
        speed = rad * 4.74047 / (now - yr) if yr else 0
        yield [
            ts,
            ls,
            av,
            p,
            *data,
            yr,
            T,
            L,
            absfrac,
            thermal,
            cover,
            rad,
            speed,
            mass,
            direct(8),
            direct(9),
            *[v[idx] for v in res],
        ]


def run():
    events = [0, 2004.6, 2006.0, 2008.0, 2010.0, 2011.0, 2012.0, 2012.75]
    rows = [
        r
        for ts, ls in [
            (2450, 39000),
            (2450, 45000),
            (2450, 50000),
            (3000, 60000),
            (3500, 80000),
        ]
        for av in [6, 8, 12, 16, 20, 30, 50, 80]
        for p in [1.0, 1.5, 2.0]
        for d in [[8.18, 23.75], [8.6, 30.98]]
        for r in eqmodel(ts, ls, av, p, d, events)
    ]
    df = pd.DataFrame(
        rows,
        columns="Tstar Lstar Av p F77 F21 event Tdust Ldust absorbed emissivity covering R_AU km_s mass_Msun direct77 direct21 I23 K13 T13 tail36 tail45 drop36 drop45 F200 F444 pred77 pred21 now200 now444 now77 now21 N200 N444 N77 N21 F10 F15 F255".split(),
    )
    assert np.max(abs(df.F77 - df.pred77)) < 0.0001
    assert np.max(abs(df.F21 - df.pred21)) < 0.0001
    df.to_csv("equilibrium.csv", index=False)
    sub = df[(df.Lstar == 45000) & (df.Av == 30) & (df.p == 1.5) & (df.F77 == 8.18)]
    print(sub.round(3).to_string(index=False))
    print("pre", np.array([spec(i, 2450, 45000, 0, 1.5) for i in range(8)]).round(3))
    opt = (df.I23 <= 0.05) & (df.K13 <= 0.30) & (df.T13 < 1500) & (df.covering < 1)
    warm = (df.tail36.between(-1.5, 4)) & (df.tail45.between(-1.5, 4))
    old = (df.drop36.between(5.0, 17.0)) & (df.drop45.between(4.0, 16.0))
    print(
        df.assign(opt=opt, warm=opt & warm, old=opt & warm & old)
        .groupby("event")[["opt", "warm", "old"]]
        .sum()
    )
    print(
        df[opt & warm & old]
        .groupby("event")[["Lstar", "Av", "km_s", "N200", "N444", "N77", "N21"]]
        .agg(["min", "max"])
        .round(2)
        .to_string()
    )


if __name__ == "__main__":
    run()
