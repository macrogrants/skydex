"""Independent DR4 audit. Times in days from JD 2455197.5. See rebuild.py for archive extraction."""

import numpy as np
import csv
from pathlib import Path
from scipy.optimize import least_squares, brentq
from astropy.coordinates import SkyCoord
import astropy.units as u
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
out = root.parents[1] / "assets" / root.name if root.parent.name == "code" else root
out.mkdir(exist_ok=True, parents=True)
names = ["TYC 6609-313-1", "HD 291796", "CD-41 4504", "HD 282147", "HD 315642"]
# P,e,T,omega, lower primary mass from Sharma catalog.csv
parent = [
    [1191.521, 0.2111, 3570.7963, 344.55, 2],
    [1416.05, 0.303, 3015.9726, 238.53, 2],
    [311.277, 0.1059, 2896.6502, 98.02, 2.2],
    [153.254, 0.6039, 2569.1015, 282.48, 2.1],
    [1056.445, 0.4358, 3150.3304, 235.24, 2.3],
]


def read(name, j):
    a = np.loadtxt(root / (name + ".csv"), delimiter=",", skiprows=1)
    return a[a[:, 0] == j, 1:]


def ellipse(t, par):
    P, e, T = par[:3]
    M = (t - T) * 2 * np.pi / P
    E = M.copy()
    for _ in range(11):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return np.cos(E) - e, np.sqrt(1 - e**2) * np.sin(E)


def q(t, p):
    x, y = ellipse(t, p)
    w = np.radians(p[3])
    return np.cos(np.arctan2(y, x) + w) + p[1] * np.cos(w)


def fit(D, y):
    b = np.linalg.lstsq(D, y, rcond=None)[0]
    return b, y - D @ b


def rms(y):
    return np.sqrt(np.mean(y * y))


def design(data, p=None):
    t, dt, s, c, pf = data.T[:5]
    yr = (t - 2739.375) / 365.25
    D = np.c_[s, c, s * yr, c * yr, pf]
    if p is None:
        return D
    X, Y = ellipse(t + dt, p)
    return np.c_[D, c * X, s * X, c * Y, s * Y]


def astro(data, seed):
    y = data[:, 5]

    def solve(par):
        return fit(design(data, par), y)

    P, e, T = seed[:3]
    p = least_squares(
        lambda x: solve(x)[1],
        [P, e, T],
        bounds=([0.75 * P, 0, T - P], [1.25 * P, 0.89, T + P]),
        max_nfev=180,
    ).x
    b, r = solve(p)
    A, B, F, G = b[5:]
    plus, minus = np.hypot(A + G, B - F), np.hypot(A - G, B + F)
    i = np.degrees(np.arccos((plus - minus) / (plus + minus)))
    node = (np.arctan2(B - F, A + G) + np.arctan2(B + F, A - G)) / 2 % np.pi
    w = (
        np.degrees(
            np.arctan2(
                -F * np.cos(node) - G * np.sin(node),
                A * np.cos(node) + B * np.sin(node),
            )
        )
        % 360
    )
    return np.r_[p, w, b[4], (plus + minus) / 2, i], b, r


def scan(data):
    t = data[:, 0]
    y = data[:, 5]
    periods = 1 / np.arange(1 / 3000, 1 / 30, 1 / (15 * np.ptp(t)))
    power = np.array([rms(fit(design(data, [p, 0, 0]), y)[1]) for p in periods])
    return periods, power


def annual(data, seed):
    t = data[:, 0]
    groups = np.floor((t - t.min()) / 365.25)
    pred = []
    for yr in np.unique(groups):
        train = data[groups != yr]
        test = data[groups == yr]
        p, b, r = astro(train, seed)
        e = test[:, 5] - design(test, p) @ b
        simple = test[:, 5] - design(test) @ fit(design(train), train[:, 5])[0]
        pred.append([p[0], rms(e), rms(simple)])
    return np.array(pred)


def rv(t, v, p, err=None):
    D = np.c_[t * 0 + 1, q(t, p)]
    if err is None:
        err = np.ones(len(v))
    X = D / err[:, None]
    b, r = fit(X, v / err)
    se = np.sqrt((r @ r) / (len(v) - 2) * np.linalg.inv(X.T @ X)[1, 1])
    return b, se


def lsr(row, pi, pm, vr):
    a = SkyCoord(
        float(row["ra"]) * u.deg,
        float(row["dec"]) * u.deg,
        distance=1000 / pi * u.pc,
        pm_ra_cosdec=pm[0] * u.mas / u.yr,
        pm_dec=pm[1] * u.mas / u.yr,
        radial_velocity=vr * u.km / u.s,
    ).galactic
    return np.r_[
        a.cartesian.z.value,
        np.linalg.norm(a.velocity.d_xyz.value + [11.1, 12.24, 7.25]),
    ]


def run():
    summaries = []
    print((root / "matches.csv").read_text())
    cat = list(csv.DictReader((root / "catalog.csv").open()))
    for j, seed in enumerate(parent):
        data = read("al", j)
        periods, power = scan(data)
        p, b, r = astro(data, [periods[power.argmin()], 0.1, 2739.375])
        t = data[:, 0]
        base = fit(design(data), data[:, 5])[1]
        print(
            names[j],
            len(t),
            sum(data[:, 6]),
            "P,e,T,w,pi,a,i",
            p.round(4),
            "RMS",
            rms(base),
            rms(r),
            "dBIC",
            len(t) * 2 * np.log(rms(base) / rms(r)) - 7 * np.log(len(t)),
        )
        print("blind circular", periods[power.argmin()], power.min())
        trial = annual(data, seed)
        print(
            "annual",
            trial.round(3).T,
            "pass",
            (trial[:, 1] < trial[:, 2]).sum(),
            len(trial),
        )
        print(
            "drop2",
            astro(np.delete(data, np.argsort(abs(r))[-2:], axis=0), seed)[0].round(4),
        )
        for field in [1, 2]:
            sub = data[data[:, 7] == field]
            print("FoV", field, len(sub), astro(sub, seed)[0].round(3))
        row = cat[j]
        print(
            "published inputs Z,LSR",
            lsr(
                row,
                float(row["parallax"]),
                [float(row[k]) for k in ["pmra", "pmdec"]],
                float(row["radial_velocity"]),
            ),
        )
        P, e, T, w, pi, a, i = p
        print(
            "revised Z,LSR",
            lsr(
                row,
                pi - float(row["tentative_parallax_bias"]),
                b[2:4],
                float(row["radial_velocity"]),
            ),
        )
        print(
            "NSS,origin,mh,XP MH,ESP Fe",
            [
                row[k]
                for k in [
                    "non_single_star",
                    "ap_origin",
                    "mh",
                    "mh_gspphot",
                    "feh_esphs",
                ]
            ],
        )
        m = seed[4]
        kd = (
            2
            * np.pi
            * 4.74047
            * a
            / pi
            * np.sin(np.radians(i))
            / (P / 365.25)
            / np.sqrt(1 - e * e)
        )
        print(
            "Kdark",
            kd,
            "mass",
            brentq(
                lambda x: x**3 / (x + m) ** 2 - (a / pi) ** 3 / (P / 365.25) ** 2,
                0.001,
                20,
            ),
        )
        v = read("rvs", j)
        tg, vg, err = read("gaia", j).T
        for label, tx, y, dy in [
            ("Gaia", tg, vg, err),
            ("BOSZ", v[:, 0], v[:, 2], None),
            ("alt", v[:, 0], v[:, 3], None),
        ]:
            bb, se = rv(tx, y, seed, dy)
            print(
                label,
                len(y),
                "gamma,K,se",
                np.round([*bb, se], 2),
                "refit",
                np.round(rv(tx, y, p, dy)[0], 2),
            )
        if j in [1, 3]:
            ap = read("apo", j)
            print(
                "apo",
                ap[:, [1, 2, 6]].round(1),
                "span",
                np.ptp(ap[:, [2, 5, 6]], axis=0),
            )
            flags = ap[:, 4].astype(int)
            print(
                "broad,suspect,reject",
                *[sum((flags & (1 << i)) != 0) for i in (17, 20, 19)],
            )
            if j == 1:
                print(
                    "MJD 56236-8, 56256-7 diffs",
                    np.diff(ap[[6, 7, 8, 9]][:, [2, 6]], axis=0)[::2],
                )
            else:
                print("APOGEE first change", np.diff(ap[:2, [2, 5, 6, 7, 8]], axis=0))
        summaries.append((periods, power, rms(base), p, b, r))
    params = compare(parent[3])
    compare(summaries[3][3])
    plot(summaries, cat, params)


def compare(p):
    t, y, err = read("gaia", 3).T
    X, Y = ellipse(t, p)
    nu = np.arctan2(Y, X)
    shapes = [
        np.ones((len(t), 1)),
        np.c_[t * 0 + 1, q(t, p)],
        np.c_[t * 0 + 1, np.cos(nu) + p[1], -np.sin(nu)],
    ]
    fits = []
    for D in shapes:
        A, z = D / err[:, None], y / err
        b, r = fit(A, z)
        fits.append(b)
        cov = np.linalg.inv(A.T @ A)
        scores = []
        for ix in np.split(np.arange(len(t)), np.flatnonzero(np.diff(t) > 0.5) + 1):
            keep = np.delete(np.arange(len(t)), ix)
            scores.extend((z[ix] - A[ix] @ fit(A[keep], z[keep])[0]) ** 2)
        print(
            "parameters,chi-square,dof,held-out score",
            b,
            r @ r,
            len(t) - len(b),
            sum(scores),
        )
        if len(b) == 3:
            angle = np.degrees(np.arctan2(b[2], b[1])) % 360
            K = np.linalg.norm(b[1:])
            print(
                "free omega, delta mod 180,K,formal err",
                angle,
                abs((angle - p[3] + 90) % 180 - 90),
                K,
                np.sqrt(b[1:] @ cov[1:, 1:] @ b[1:]) / K,
            )
        if len(b) == 2:
            print(
                "K nominal, residual scaled errors",
                np.sqrt(cov[1, 1]),
                np.sqrt(cov[1, 1] * (r @ r) / (len(t) - 2)),
            )
    return fits


def plot(summaries, cat, params):
    navy, blue, red, green = "#153455", "#21659c", "#c74825", "#10806c"
    fig, axs = plt.subplots(2, 2, figsize=(12, 7.6), layout="constrained")
    a, b, c, d = axs.flat
    for j, (periods, power, base, p, coef, res) in enumerate(summaries):
        a.plot(periods, (1 - (power / base) ** 2) * 0.82 + 4 - j, color=blue, lw=0.95)
        a.scatter(
            p[0], 4 - j + 0.82 * (1 - (power.min() / base) ** 2), c=red, s=19, zorder=5
        )
    a.set(
        xscale="log",
        xlim=(30, 3000),
        xlabel="Trial period (days)",
        yticks=np.arange(5) + 0.32,
        yticklabels=names[::-1],
    )
    a.set_xticks(
        [30, 100, 300, 1000, 3000], labels=["30", "100", "300", "1000", "3000"]
    )
    a.set_title("A    Astrometric search across five stars", loc="left")
    ap = read("apo", 1)
    # Parent summary.json, ordered by visit time.
    quoted = np.array(
        [
            31.710,
            17.599,
            7.544,
            21.300,
            38.513,
            50.522,
            40.871,
            82.968,
            9.068,
            47.687,
            40.167,
            47.051,
        ]
    )
    x = np.arange(12)
    b.plot(x, quoted, "o--", lw=1, color=red, label="Submitted", ms=5)
    b.plot(x, ap[:, 2], "o-", lw=1.4, color=blue, label="DR17 VHELIO", ms=5)
    b.scatter(x, ap[:, 6], marker="x", s=32, color=green, label="Br11 refit")
    b.set(
        xticks=x,
        xticklabels=ap[:, 1].astype(int),
        ylabel="Velocity (km/s)",
        xlabel="APOGEE visit MJD (equal spacing)",
    )
    b.tick_params(axis="x", rotation=50, labelsize=8)
    b.set_title("B    HD 291796  /  same 12 visits", loc="left")
    b.legend(frameon=False, fontsize=8, ncol=3, loc="upper left")
    b.set_ylim(-5, 104)
    p = parent[3]
    t, y, e = read("gaia", 3).T
    phase = lambda t: ((t - p[2]) / p[0] + 0.2) % 1 - 0.2
    c.errorbar(
        phase(t), y, yerr=e, fmt="o", ms=4, color=blue, elinewidth=1, label="Gaia"
    )
    _, fixed, free = params
    ugrid = np.linspace(-0.2, 0.8, 500)
    tx = p[2] + ugrid * p[0]
    nu = np.arctan2(*ellipse(tx, p)[::-1])
    c.plot(
        ugrid,
        fixed[0] + fixed[1] * q(tx, p),
        color=green,
        lw=2,
        label="Astrometric angle",
    )
    c.plot(
        ugrid,
        free[0] + free[1] * (np.cos(nu) + p[1]) - free[2] * np.sin(nu),
        color=red,
        ls="--",
        label="Free angle",
    )
    c.set(
        xlabel="Phase from submitted periastron",
        ylabel="Velocity (km/s)",
        xlim=(-0.2, 0.8),
    )
    c.set_title("C    HD 282147  /  Gaia velocities", loc="left")
    c.legend(frameon=False, fontsize=8, ncol=3, loc="lower right")
    yp = np.arange(5)[::-1]
    for key, col, lab, marker in [
        ("mh_gspphot", blue, "GSP-Phot", "o"),
        ("feh_esphs", red, "ESP-HS", "s"),
    ]:
        d.scatter(
            [float(r[key]) for r in cat], yp, c=col, label=lab, s=40, marker=marker
        )
    d.scatter(
        [float(r["mh"]) for r in cat],
        yp,
        facecolor="none",
        edgecolor=navy,
        s=135,
        label="Submitted",
    )
    d.set(
        yticks=yp,
        yticklabels=names,
        ylim=(-1.15, 4.6),
        xlabel="Pipeline abundance (dex)",
    )
    d.set_title("D    Which abundance was quoted?", loc="left")
    d.legend(frameon=False, ncol=3, fontsize=8, loc="lower center")
    for ax in axs.flat:
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(alpha=0.15)
        ax.set_axisbelow(True)
        ax.title.set_color(navy)
    fig.savefig(out / "audit.webp", dpi=125, pil_kwargs={"quality": 90})


if __name__ == "__main__":
    run()
