from pathlib import Path
import numpy as np
from scipy.optimize import least_squares, minimize_scalar, brentq
from astropy.timeseries import LombScargle
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent


def load(n):
    return np.loadtxt(root / (n + ".csv"), delimiter=",")


al = load("al")
rv = load("rv")
ref = 2739.375
bias = -0.0630694643


def fit(D, y):
    b = np.linalg.lstsq(D, y, rcond=None)[0]
    return b, y - D @ b


def rms(r):
    return np.mean(r**2) ** 0.5


def wave(t, P):
    phi = (t - ref) * 2 * np.pi / P
    return np.c_[np.cos(phi), np.sin(phi)]


def rvcirc(P, idx=1, data=rv):
    t, y, e = data[:, 0], data[:, idx], data[:, idx + 1]
    b, r = fit(np.c_[t * 0 + 1, wave(t, P)] / e[:, None], y / e)
    return np.array([P, np.arctan2(-b[2], b[1]), np.hypot(*b[1:]), b[0]]), r


def base(a):
    t, dt, s, c, p = a.T[:5]
    yr = (t - ref) / 365.25
    return np.c_[s, c, s * yr, c * yr, p]


def ast(a, P, k=5):
    t, dt, s, c = a.T[:4]
    x, y = wave(t + dt, P).T
    b, r = fit(np.c_[base(a), c * x, s * x, c * y, s * y], a[:, k])
    A, B, F, G = b[5:]
    h, l = np.hypot(A + G, B - F), np.hypot(A - G, B + F)
    om = np.arctan2(B - F, A + G)
    node = (om + np.arctan2(B + F, A - G)) / 2
    return np.array(
        [
            P,
            b[4],
            (h + l) / 2,
            np.degrees(np.arccos((h - l) / (h + l))),
            np.degrees(node) % 360,
            np.degrees(om - node) % 360,
        ]
    ), r


def scan(a, k=5):
    ps = 1 / np.arange(1 / 3000, 1 / 10, 1 / (25 * np.ptp(a[:, 0])))
    chi = np.array([rms(ast(a, p, k)[1]) for p in ps])
    P = ps[chi.argmin()]
    p = minimize_scalar(
        lambda x: rms(ast(a, x, k)[1]), bounds=(P * 0.985, P * 1.015), method="bounded"
    ).x
    return ast(a, p, k)


def axis(K, P, i):
    return K * P * 86400 / (2 * np.pi * 149597870.7 * np.sin(np.radians(i)))


def mass(K, P, i, m):
    f = 1.03615e-7 * K**3 * P / np.sin(np.radians(i)) ** 3
    return brentq(lambda x: x**3 / (x + m) ** 2 - f, 0.01, 100)


def joint(a=al, v=rv, k=5, col=1, offset=0, ratio=None, inc=None, beta=None, m1=1.0):
    # b = P,longitude at J2017.5 (rad),K,gamma,node (rad),i (deg),parallax,axis
    t, dt, s, c, p = a.T[:5]
    D = base(a)[:, :4]
    proj = np.linalg.pinv(D)
    sigma = rms(ast(a, 196.2, k)[1]) * np.sqrt(len(a) / (len(a) - 9))
    y = a[:, k]

    def unpack(u):
        P, phi, K, g, node, i, pi, A = (*u, 0.0) if len(u) == 7 else u
        if inc is not None:
            i = inc
        if beta is not None:
            m2 = mass(K, P, i, m1)
            A = axis(K, P, i) * (pi - offset) * (1 - beta * (1 + m1 / m2))
        if ratio is not None:
            A = axis(K, P, i) * (pi - offset) * ratio
        return np.array([P, phi, K, g, node, i, pi, A])

    def calc(u):
        P, phi, K, g, node, i, pi, A = unpack(u)
        l = phi + 2 * np.pi * (t + dt - ref) / P
        signal = A * (
            np.cos(l) * (s * np.sin(node) + c * np.cos(node))
            + np.cos(np.radians(i)) * np.sin(l) * (s * np.cos(node) - c * np.sin(node))
        )
        res = y - p * pi - signal
        b = proj @ res
        rr = (v[:, col] - g - K * np.cos(phi + 2 * np.pi * (v[:, 0] - ref) / P)) / v[
            :, col + 1
        ]
        return np.r_[(res - D @ b) / sigma, rr], b

    init = [*rvcirc(196.2, col, v)[0], np.radians(207), 140, 0.35, 0.3]
    npar = 7 if ratio is not None or beta is not None else 8
    sol = least_squares(
        lambda u: calc(u)[0],
        init[:npar],
        bounds=(
            [185, -10, 1, -50, -10, 90, 0.15, 0][:npar],
            [205, 10, 60, 50, 12, 178, 0.65, 0.8][:npar],
        ),
    )
    return unpack(sol.x), sol.fun @ sol.fun, calc(sol.x)[1]


def groups(t):
    return np.split(np.arange(len(t)), np.where(np.diff(t) > 4)[0] + 1)


def joint_checks():
    for a in [al, al[al[:, 7] == 1], al[al[:, 7] == 2], al[al[:, 10] == 1]]:
        z, r = scan(a)
        r0 = fit(base(a), a[:, 5])[1]
        print(
            "AL median",
            len(a),
            z.round(4),
            rms(r),
            "dBIC",
            len(a) * np.log((r0 @ r0) / (r @ r)) - 5 * np.log(len(a)),
            "alias dlnL",
            len(a) * np.log(rms(ast(a, 182.625)[1]) / rms(r)),
        )
        print("weighted centroid joint", joint(a, k=8)[0])
    for k in [1, 4, 7, 10]:
        p = minimize_scalar(
            lambda x: rms(rvcirc(x, k)[1]), bounds=(190, 203), method="bounded"
        ).x
        b, r = rvcirc(p, k)
        alias = rms(rvcirc(182.625, k)[1]) ** 2 * len(rv)
        print("RV", k, b, r @ r, "alias chi2, delta log L", alias, (alias - r @ r) / 2)
        print("joint", joint(k=8, col=k)[0])
    print("Albireo fits", load("orbits"))
    delta = rv[:, 4] - rv[:, 1]
    print("RV differences median and std", np.median(delta), np.std(delta))
    print("median AL joint", joint()[0])
    z, chi, pm = joint(k=8)
    print("AL phase vs RV", ast(al, z[0], 8)[0], np.degrees(z[1]) % 360)
    from astropy.time import Time

    for phase in [0, 0.5]:
        jd = 2455197.5 + ref + (phase - z[1] / (2 * np.pi)) * z[0]
        print(
            "RV max/min phase",
            phase,
            [
                (
                    Time(jd + n * z[0], format="jd").iso[:10],
                    round(z[3] + (1 - 4 * phase) * z[2], 2),
                )
                for n in range(16, 22)
                if 2461406.5 <= jd + n * z[0] < 2461771.5
            ],
        )
    print("f(M)", 1.03615e-7 * z[0] * z[2] ** 3)
    from astropy.coordinates import SkyCoord
    import astropy.units as u

    for off in [0, bias]:
        sky = SkyCoord(
            44.195503 * u.deg,
            -10.490224 * u.deg,
            distance=1000 / (z[6] - off) * u.pc,
            pm_ra_cosdec=pm[2] * u.mas / u.yr,
            pm_dec=pm[3] * u.mas / u.yr,
            radial_velocity=z[3] * u.km / u.s,
        ).galactic
        vel = sky.velocity.d_xyz.value + [11.1, 12.24, 7.25]
        print(
            "distance,z,UVW,speed",
            sky.distance,
            sky.cartesian.z,
            vel,
            np.linalg.norm(vel),
        )
        print("a0/a1", z[7] / (z[6] - off) / axis(z[2], z[0], z[5]))
        for ratio in [None, 1]:
            b, v, _ = joint(k=8, offset=off, ratio=ratio)
            print(
                "dark constraint",
                ratio,
                b.round(4),
                v - chi,
                [round(mass(b[2], b[0], b[5], m), 3) for m in [0.7, 1.5, 3.5, 5.6]],
            )
        for beta in [0, 0.08, 0.12, 0.20]:
            b, v, _ = joint(k=8, offset=off, beta=beta)
            print(
                "G fraction, delta chi2, i, M2 for M1=1",
                beta,
                v - chi,
                b[5],
                mass(b[2], b[0], b[5], 1),
            )
    fits = []
    t = np.r_[al[:, 0] + al[:, 1], rv[:, 0]]
    ix = np.argsort(t)
    for g in groups(t[ix]):
        drop = ix[g]
        fits.append(
            joint(
                np.delete(al, drop[drop < len(al)], axis=0),
                np.delete(rv, drop[drop >= len(al)] - len(al), axis=0),
                k=8,
            )[0]
        )
    print(
        "groups, jackknife scales, ranges",
        len(fits),
        np.std(fits, axis=0) * np.sqrt(len(fits) - 1),
        np.percentile(fits, [0, 100], axis=0),
    )
    return z, chi


def phot():
    t, m, s, c = load("g").T
    m = (m - m.mean()) * 1000
    D = np.c_[t * 0 + 1, 2 * s * c, c * c - s * s]
    print("G count and scatter", len(t), m.std())
    for P in [196.231, 98.1155]:
        design = np.c_[D, wave(t, P)]
        b, r = fit(design, m)
        r0 = fit(D, m)[1]
        print("phot", P, np.hypot(*b[-2:]), (r0 @ r0 - r @ r) / (len(t) * m.var()))
        pred = []
        null = []
        for g in groups(t):
            keep = np.delete(np.arange(len(t)), g)
            pred.extend(m[g] - design[g] @ fit(design[keep], m[keep])[0])
            null.extend(m[g] - D[g] @ fit(D[keep], m[keep])[0])
        print("held-out RMS with and without", rms(np.array(pred)), rms(np.array(null)))
    x, y, z = load("tess").T
    ls = LombScargle(x, y / np.median(y))
    freq, power = ls.autopower(
        minimum_frequency=1 / 15, maximum_frequency=20, samples_per_peak=10
    )
    freq = freq[power.argmax()]
    print(
        "QLP N,span,corrected/raw ppm,peak period,semiamplitude ppm",
        len(x),
        np.ptp(x),
        1e6 * np.std(y / np.median(y)),
        1e6 * np.std(z / np.median(z)),
        1 / freq,
        np.hypot(*ls.model_parameters(freq)[1:]) * 1e6,
    )
    print("secondary test", load("secondary"))
    print("illustrative UV models", load("uv"))


def graphic(z, chi):
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    a, b, c, d = axes.flat
    blue, red, green = "#1e6090", "#ba4c26", "#088278"
    trial = np.linspace(168, 222, 321)
    red0 = rms(fit(base(al), al[:, 5])[1])
    a.plot(
        trial,
        [1 - (rms(ast(al, x)[1]) / red0) ** 2 for x in trial],
        label="Along scan",
        color=blue,
        lw=2,
    )
    null = (rv[:, 1] - np.average(rv[:, 1], weights=rv[:, 2] ** -2)) / rv[:, 2]
    a.plot(
        trial,
        [1 - (rms(rvcirc(x)[1]) / rms(null)) ** 2 for x in trial],
        label="Gaia RV",
        color=green,
        lw=2,
    )
    a.axvline(182.625, ls=":", color=red, label="Half year")
    a.set(xlabel="Period (days)", ylabel="Fraction of variance explained")
    a.legend(fontsize=8, frameon=False)
    phase = ((rv[:, 0] - ref) / z[0] + z[1] / (2 * np.pi)) % 1
    u = np.linspace(0, 1, 401)
    b.plot(u, z[3] + z[2] * np.cos(2 * np.pi * u), color=green)
    b.errorbar(phase, rv[:, 1], yerr=rv[:, 2], fmt="o", color=blue, ms=4, label="Gaia")
    b.scatter(phase, rv[:, 4], s=24, c=red, marker="x", label="BOSZ 8000 K")
    b.set(xlabel="Orbital phase from velocity maximum", ylabel="Velocity (km/s)")
    b.legend(frameon=False, fontsize=8)
    grid = np.linspace(0.6, 5.6, 140)
    for off, ratio, label, color in [
        (0, None, "Free photocentre", blue),
        (0, 1, "Dark, raw parallax", red),
        (bias, 1, "Dark, bias applied", green),
    ]:
        p, v, _ = joint(k=8, ratio=ratio, offset=off)
        c.plot(
            grid,
            [mass(p[2], p[0], p[5], m) for m in grid],
            color=color,
            label=label,
            lw=2,
        )
    c.axvspan(0.7, 1.5, color="gray", alpha=0.13)
    c.set(xlabel="Primary mass (solar masses)", ylabel="Companion mass (solar masses)")
    c.legend(frameon=False, fontsize=8)
    betas = np.linspace(0, 0.2, 31)
    for off, color, label in [(0, red, "Raw parallax"), (bias, green, "Bias applied")]:
        y = [joint(k=8, beta=h, offset=off)[1] - chi for h in betas]
        d.plot(betas * 100, y, color=color, lw=2, label=label)
    d.axvline(8, ls=":", color="gray")
    d.set(
        xlabel="Secondary share of G light (%)",
        ylabel="Δχ² from free fit",
        ylim=(0, 2.6),
    )
    d.legend(frameon=False, fontsize=8)
    for ax, title in zip(
        axes.flat,
        [
            "Independent circular searches",
            "37 spectra and catalog velocities",
            "Mass depends on orbital constraints",
            "Companion light for a 1 M☉ primary",
        ],
    ):
        ax.set_title(title, loc="left", weight="bold")
        ax.grid(alpha=0.15)
        ax.spines[["right", "top"]].set_visible(False)
    out = root.parents[1] / "assets" / root.name if root.parent.name == "code" else root
    out.mkdir(exist_ok=True, parents=True)
    fig.savefig(out / "audit.webp", dpi=132, pil_kwargs={"quality": 91})


if __name__ == "__main__":
    import json

    parent = (
        root.parents[3] / "code" / "bd-11-557" / "summary.json"
        if root.parent.name == "code"
        else root / "summary.json"
    )
    if parent.is_file():
        pub = json.loads(parent.read_text(encoding="utf-8"))["discovery"][
            "gaia_rvs_epochs"
        ]
        print(
            "Max submission differences",
            np.max(
                abs(rv[:, :3] - np.array([pub["t"], pub["rv"], pub["err"]]).T), axis=0
            ),
        )
    z, chi = joint_checks()
    phot()
    graphic(z, chi)
