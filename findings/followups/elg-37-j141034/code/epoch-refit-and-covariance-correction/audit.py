from pathlib import Path
import csv, numpy as np
from scipy.stats import chi2
from scipy.optimize import least_squares
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent


def read(name):
    return sorted(
        csv.DictReader(open(root / (name + ".csv"), encoding="utf-8-sig")),
        key=lambda r: r["source_id"],
        reverse=True,
    )


def vals(r, n):
    return np.array([float(r[k]) for k in n.split()])


a, b = read("gaiadr4.gaia_source")
o = read("gaiadr4.nss_two_body_orbit")[0]
m1 = float(read("gaiadr4.nss_masses")[0]["m1"])
pm = "pmra pmdec"


def pv(r):
    return vals(r, "parallax " + pm) - [float(r["tentative_parallax_bias"]), 0, 0]


def cov(r):
    s = vals(r, "parallax_error pmra_error pmdec_error")
    R = np.eye(3)
    R[np.triu_indices(3, 1)] = vals(
        r, "parallax_pmra_corr parallax_pmdec_corr pmra_pmdec_corr"
    )
    return np.outer(s, s) * (R + R.T - np.eye(3))


def mass(f, m=m1):
    x = f + m
    for _ in range(15):
        x -= (x**3 - f * (x + m) ** 2) / (3 * x * x - 2 * f * (x + m))
    return x


G = 887.128
P, T, e, i, w, node, axis = vals(
    o,
    "period t_periastron eccentricity inclination arg_periastron pos_ascending_node semi_major_axis",
)
plx = pv(a)[0]
sep = (
    np.linalg.norm(
        (vals(a, "ra dec") - vals(b, "ra dec"))
        * [np.cos(np.deg2rad(float(a["dec"]))), 1]
    )
    * 3600
)
m2 = mass((axis / plx) ** 3 / (P / 365.25) ** 2)


def compare(ax):
    d = pv(a) - pv(b)
    S = cov(a) + cov(b)
    for k in [1, 0]:
        c = d[k:] @ np.linalg.solve(S[k:, k:], d[k:])
        print("PM or 3D", d[k:], c, chi2.sf(c, 3 - k))
    v = 4.74047 / plx
    esc = np.sqrt(2 * G * (m1 + m2 + 0.65) * plx / (1000 * sep))
    print(
        "sep,AU,v,errors,escape,mu limit",
        sep,
        1000 * sep / plx,
        v * np.linalg.norm(d[1:]),
        v * np.sqrt(np.diag(S)[1:]),
        esc,
        esc / v,
    )
    rng = np.random.default_rng(370)
    q = rng.multivariate_normal(d[1:], S[1:, 1:], 300000)
    print(
        "flat transverse likelihood inside",
        np.mean(np.linalg.norm(q, axis=1) < esc / v),
    )
    ax.scatter(*(q[:2500] * v).T, s=2, alpha=0.13)
    ax.add_patch(
        plt.Circle(
            (0, 0),
            esc,
            fill=False,
            color="#c34615",
            lw=2,
            label="Projected escape limit",
        )
    )
    ax.plot(*(d[1:] * v), "k+", ms=12)
    ax.set(
        aspect="equal",
        xlim=(-4, 4),
        ylim=(-4, 4),
        xlabel="Δv east (km/s)",
        ylabel="Δv north (km/s)",
        title="C   A − B relative velocity",
    )
    ax.legend(fontsize=8)
    field = np.array(
        [
            vals(r, pm)
            for r in read("field")
            if r["source_id"] not in [a["source_id"], b["source_id"]]
        ]
    )
    for r in [a, b]:
        u = np.linalg.norm(field - vals(r, pm), axis=1)
        print(
            "field",
            len(u),
            [sum(u <= x) for x in [0.0813, 0.30, 0.5, 1]],
            np.sort(u)[:4],
        )
    print(
        "Poisson expected 236 for 2",
        np.array([2, *list(chi2.ppf([0.025, 0.975], [4, 6]) / 2)])
        * 236
        * (5.05 / 10800) ** 2,
    )
    R = np.eye(12)
    R[np.tril_indices(12, -1)] = np.fromstring(o["correlations"].strip("()"), sep=",")
    R += np.tril(R, -1).T
    sig = vals(
        o,
        "parallax_error pmra_error pmdec_error period_error t_periastron_error eccentricity_error inclination_error arg_periastron_error pos_ascending_node_error semi_major_axis_error",
    )
    idx = [2, 3, 4, 10, 11, 9, 8, 6, 7, 5]
    C = R[np.ix_(idx, idx)] * np.outer(sig, sig)
    print("a0 vs P and T0", R[5,10], R[5,11])
    print("corr", R[5:, 5:].round(2))
    u = np.r_[pv(a), P, T, e, i, w, node, axis]
    for name in ["A", "raw", "shared parallax", "shared parallax and PM"]:
        h = {"A": 0, "raw": 0, "shared parallax": 1, "shared parallax and PM": 3}[name]
        K = C[:, :h] @ np.linalg.inv(C[:h, :h] + cov(b)[:h, :h])
        r = rng.multivariate_normal(u - K @ d[:h], C - K @ C[:h], 200000)
        pi, _, _, p, t, ec, inc, arg, nod, aa = r.T
        if name == "raw":
            pi += float(a["tentative_parallax_bias"])
        f = (aa / pi) ** 3 / (p / 365.25) ** 2
        if name == "A":
            varied = mass(f, np.random.default_rng(37).normal(m1, .04, len(f)))
            print("Variable primary dark mass (2.275,16,50,84), fraction above 1.38",
                  np.percentile(varied,[2.275,16,50,84]), np.mean(varied>1.38))
        M = mass(f)
        rv = (
            2
            * np.pi
            * 4.74047
            * aa
            / pi
            * np.sin(np.radians(inc))
            / (p / 365.25)
            / np.sqrt(1 - ec**2)
        )
        print(
            name,
            "pi P a",
            np.median(r[:, [0, 3, -1]], axis=0),
            "mass",
            np.percentile(M, [2.275, 16, 50, 84]),
            "above",
            np.mean(M > 1.38),
            "K",
            np.percentile(rv, [16, 50, 84]),
        )
        if name == "A":
            print(
                "nominal",
                m2,
                "K",
                2
                * np.pi
                * 4.74047
                * axis
                / plx
                * np.sin(np.radians(i))
                / (P / 365.25)
                / np.sqrt(1 - e**2),
            )


if __name__ == "__main__":
    compare(plt.subplots()[1])
