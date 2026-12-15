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
bias = -0.04948702751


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


def joint(
    a=al, v=rv, k=5, col=1, offset=0, ratio=None, inc=None, beta=None, m1=3.7, ecc=False
):
    # b = P,longitude at J2017.5 (rad),K,gamma,node (rad),i (deg),parallax,axis
    t, dt, s, c, p = a.T[:5]
    D = base(a)[:, :4]
    proj = np.linalg.pinv(D)
    sigma = rms(ast(a, 164.4, k)[1]) * np.sqrt(len(a) / (len(a) - 9))
    y = a[:, k]

    def unpack(u):
        if ecc:
            h, j = u[-2:]
            u = u[:-2]
        else:
            h = j = 0.0
        fac = np.sqrt(1 - h * h - j * j)

        P, phi, K, g, node, i, pi, A = (*u, 0.0) if len(u) == 7 else u
        if inc is not None:
            i = inc
        if beta is not None:
            m2 = mass(fac * K, P, i, m1)
            A = axis(fac * K, P, i) * (pi - offset) * (1 - beta * (1 + m1 / m2))
        if ratio is not None:
            A = axis(fac * K, P, i) * (pi - offset) * ratio
        return np.array([P, phi, K, g, node, i, pi, A, h, j])

    def calc(u):
        P, phi, K, g, node, i, pi, A, h, j = unpack(u)

        def plane(t):
            L = phi + 2 * np.pi * (t - ref) / P
            F = L.copy()
            for _ in range(7):
                F -= (F - h * np.sin(F) + j * np.cos(F) - L) / (
                    1 - h * np.cos(F) - j * np.sin(F)
                )
            b = 1 / (1 + np.sqrt(1 - h * h - j * j))
            return (
                (1 - b * j * j) * np.cos(F) + b * h * j * np.sin(F) - h,
                (1 - b * h * h) * np.sin(F) + b * h * j * np.cos(F) - j,
            )

        x, y1 = plane(t + dt)
        xx, yy = plane(v[:, 0])

        signal = A * (
            x * (s * np.sin(node) + c * np.cos(node))
            + np.cos(np.radians(i)) * y1 * (s * np.cos(node) - c * np.sin(node))
        )
        res = y - p * pi - signal
        b = proj @ res
        rr = (v[:, col] - g - K * (xx / np.hypot(xx, yy) + h)) / v[:, col + 1]
        return np.r_[(res - D @ b) / sigma, rr], b

    init = [*rvcirc(164.4, col, v)[0], np.radians(104), 83, 0.248, 0.185]
    npar = 7 if ratio is not None or beta is not None else 8
    sol = least_squares(
        lambda u: calc(u)[0],
        init[:npar] + ([0.0, 0.0] if ecc else []),
        bounds=(
            [155, -10, 1, -50, -10, 5, 0.05, 0][:npar]
            + ([-0.45, -0.45] if ecc else []),
            [175, 10, 60, 50, 12, 175, 0.65, 0.8][:npar]
            + ([0.45, 0.45] if ecc else []),
        ),
    )
    return unpack(sol.x), sol.fun @ sol.fun, calc(sol.x)[1]


def groups(t):
    return np.split(np.arange(len(t)), np.where(np.diff(t) > 4)[0] + 1)


def derived(u):
    P, phi, K, g, node, i, pi, A, h, j = u
    v = K * np.sqrt(1 - h * h - j * j)
    M = mass(v, P, i, 3.7)
    a = axis(v, P, i)
    return np.array(
        [
            np.hypot(h, j),
            v**3 * P * 1.03615e-7,
            M,
            mass(v, P, i, 1),
            a,
            pi * a / A,
            (pi - bias) * a / A,
            *[(1 - A / (a * (pi - o))) * M / (3.7 + M) for o in [0, bias]],
        ]
    )


def controls():
    import csv

    rows = list(csv.DictReader((root / "controls.csv").open()))
    d = np.genfromtxt(root / "controls.csv", delimiter=",", names=True)
    print("available temperatures", np.isfinite(d["teff_gspphot"]).sum())
    dz = (d["M2"] - d["M1"]) / np.hypot(d["M2_err"], 0.15 * d["M1"])
    zr = (d["r"] - 1) / d["r_err"]
    print(
        "controls, unique, selected, hot/massive, above one sigma, min R",
        len(rows),
        len(set(r["source_id"] for r in rows)),
        sum((dz > 0.85) & (zr < 1)),
        sum((d["teff_gspphot"] > 7000) & (d["M1"] > 3.2)),
        sum(dz > 1),
        min(d["r"][dz > 1]),
    )
    for z in [4.4, 1.4]:
        rphot = 0.965 - 0.048 * z
        print(
            "frozen light model: a0/a1, beta, corrected R, nominal z",
            rphot,
            (1 - rphot) * 4.71 / 8.41,
            1 / rphot,
            (1 / rphot - 0.965) / 0.048,
        )


def main():
    print("derived e f M2 M2_low a1 Rraw Rcorr beta_raw beta_corr")
    for k in [8, 5]:
        for a in [al, al[al[:, 7] == 1], al[al[:, 7] == 2], al[al[:, 10] == 1]]:
            u, chi, _ = joint(a, k=k, ecc=True)
            print(len(a), k, u.round(5), derived(u).round(5), chi)
    for col in [1, 4, 7, 10]:
        for v in [rv, rv[rv[:, 3] == 0]]:
            u, chi, _ = joint(v=v, k=8, col=col, ecc=True)
            print("RV", len(v), col, u.round(4), derived(u).round(4), chi)
    u, chi, b = joint(k=8, ecc=True)
    print("circular", joint(k=8)[:2])
    times = np.unique(np.r_[al[:, 0], rv[:, 0]])
    sample = []
    for group in groups(times):
        x = joint(
            al[~np.isin(al[:, 0], times[group])],
            rv[~np.isin(rv[:, 0], times[group])],
            k=8,
            ecc=True,
        )[0]
        sample.append(np.r_[x, derived(x)])
    print("group JK", len(sample), np.std(sample, axis=0) * np.sqrt(len(sample) - 1))
    for off in [0, bias]:
        for beta in [0, 0.05, 0.08, 0.10, 0.14, 0.2]:
            x, c, _ = joint(k=8, ecc=True, offset=off, beta=beta)
            print(off, beta, c - chi, derived(x)[2])
    t, g, s, c = load("g").T
    D = np.c_[s * 0 + 1, s * s - c * c, 2 * s * c]
    print(
        "phot G",
        len(g),
        np.std(g),
        rms(fit(D, g)[1]),
        [LombScargle(t, g).power(i / u[0]) for i in [1, 2]],
    )
    print("period", scan(al, 8)[0], scan(al)[0])
    from astropy.time import Time

    controls()
    uc = joint(k=8)[0]
    print(
        "minimum, maximum",
        Time(
            2457936.875 + uc[0] * (np.array([21.5, 22]) - uc[1] / (2 * np.pi)),
            format="jd",
        ).iso,
    )
    print(
        "threshold M1 for M2=3",
        np.sqrt(27 * np.sin(np.radians(u[5])) ** 3 / derived(u)[1]) - 3,
    )
    print(
        "masses at M1=0.6,3.2,3.7,4.19",
        [
            mass(u[2] * np.sqrt(1 - derived(u)[0] ** 2), u[0], u[5], m)
            for m in [0.6, 3.2, 3.7, 4.19]
        ],
    )
    print("secondary", load("secondary")[load("secondary")[:, 2] == 0.7])
    graphic(u, chi)


def graphic(u, chi):
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.labelcolor": "#334155",
            "text.color": "#14263e",
        }
    )
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.9), layout="constrained")
    blue, red = "#166496", "#b54121"
    ax, bx, cx, dx = axes.ravel()
    for a in axes.ravel():
        a.grid(axis="y", alpha=0.18)
        a.set_axisbelow(True)
    ps = np.linspace(140, 190, 401)
    for k, label, color in [(8, "CCD weighted", blue), (5, "CCD median", red)]:
        ax.plot(
            ps, [1000 * rms(ast(al, p, k)[1]) for p in ps], label=label, color=color
        )
    ax.axvline(u[0], color="0.4", ls=":")
    ax.set(
        title="A   Astrometry alone",
        xlabel="Trial period (days)",
        ylabel="Along-scan RMS (µas)",
    )
    ax.legend(frameon=False, fontsize=9)
    for k, label, color, marker in [
        (1, "Gaia", blue, "o"),
        (4, "7000 K template", red, "+"),
    ]:
        circ = rvcirc(u[0], k)[0]
        phase = ((rv[:, 0] - ref) / u[0] + circ[1] / (2 * np.pi)) % 1
        bx.scatter(
            phase,
            rv[:, k] - circ[3],
            s=26,
            marker=marker,
            color=color,
            label=label,
            alpha=0.85,
        )
    x = np.linspace(0, 1, 200)
    bx.plot(x, u[2] * np.cos(2 * np.pi * x), color="0.3", lw=1.2, zorder=0)
    bx.set(
        title="B   Velocities folded at 164.48 days",
        xlabel="Circular phase from RV maximum",
        ylabel="RV minus systemic (km/s)",
    )
    bx.legend(frameon=False, fontsize=9, loc="lower left")
    for o, label, color in [(0, "Raw parallax", blue), (bias, "Bias subtracted", red)]:
        x = np.linspace(0, 0.18, 46)
        cx.plot(
            100 * x,
            [joint(k=8, ecc=True, offset=o, beta=z)[1] - chi for z in x],
            color=color,
            label=label,
            lw=2,
        )
    cx.axhline(4, color="0.5", ls=":")
    cx.set(
        title="C   How much companion light fits?",
        xlabel="Companion share of total G light (%)",
        ylabel="Δχ² from unrestricted fit",
        ylim=(-0.4, 16),
        xlim=(0, 18),
    )
    cx.legend(frameon=False, fontsize=9, loc="upper left")
    m = np.linspace(0.25, 5, 200)
    for i, color, lab in [(1, blue, "Gaia RVs"), (10, red, "9000 K template")]:
        v = joint(k=8, ecc=True, col=i)[0]
        dx.plot(
            m,
            [mass(v[2] * np.sqrt(1 - derived(v)[0] ** 2), v[0], v[5], j) for j in m],
            color=color,
            label=lab,
            lw=2,
        )
    dx.axvspan(3.20, 4.19, color="#bbc6d5", alpha=0.42)
    dx.axhline(3, ls=":", color=".4")
    dx.scatter([3.7], [5.23], color="black", zorder=3)
    dx.set(
        title="D   Mass depends on the visible star",
        xlabel="Assumed primary mass (solar)",
        ylabel="Companion mass (solar)",
    )
    dx.legend(frameon=False, fontsize=9)
    fig.suptitle(
        "Gaia DR4 1826385849976147840   /   101 scans and 38 RVS spectra",
        fontsize=15,
        fontweight="bold",
    )
    out = root.parents[1] / "assets" / root.name if root.parent.name == "code" else root
    out.mkdir(exist_ok=True, parents=True)
    fig.savefig(out / "audit.webp", dpi=126, pil_kwargs={"quality": 89})


def curves_check():
    # Fixed catalogue elements, optimize systemic velocity at each K.
    a = load("curves")
    z = dict(
        t_mjd=a[:, 0],
        flag=a[:, 1].astype(bool),
        velocity=np.arange(-150, 151),
        chi2=a[:, 2:],
    )
    e = 0.015327422
    w = np.radians(125.49316)
    P = 164.3953361
    M = 2 * np.pi * (z["t_mjd"] - 55197 - ref - 15.986775) / P
    E = M.copy()
    for _ in range(7):
        E = M + e * np.sin(E)
    nu = np.arctan2(np.sqrt(1 - e**2) * np.sin(E), np.cos(E) - e)
    shape = np.cos(w + nu) + e * np.cos(w)
    for good in [np.ones(len(E), bool), ~z["flag"]]:

        def stat(K):
            def chi(g):
                return sum(
                    np.interp(g + K * x, z["velocity"], y)
                    for x, y in zip(shape[good], z["chi2"][good])
                )

            return minimize_scalar(chi, bounds=(-10, 45), method="bounded").fun

        k = minimize_scalar(stat, bounds=(20, 75), method="bounded")
        print("curves N K", good.sum(), k.x)
        for pi in [0.24791994657, 0.24791994657 - bias]:
            kd = 0.185199944 / pi / axis(1, P, 83.42753) / np.sqrt(1 - e * e)
            print(
                "parallax, K_dark, delta chi2 plus/minus",
                pi,
                kd,
                stat(kd) - k.fun,
                stat(-kd) - k.fun,
            )


if __name__ == "__main__":
    main()
    curves_check()
