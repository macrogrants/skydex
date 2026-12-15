"""Offline ELG runaway audit. Requires numpy scipy matplotlib pillow."""

import numpy as np
from pathlib import Path
from scipy.stats import theilslopes
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

n = 60
root = Path(__file__).resolve().parent
out = root.parents[1] / "assets" / root.name if root.parent.name == "code" else root
out.mkdir(parents=True, exist_ok=True)


def load(f):
    return np.loadtxt(root / (f + ".csv"), delimiter=",")


ra, de, raw, err, bias, ma, md, ea, ed, c1, c2, c3 = load("star")
pi = raw - bias
fig, axs = plt.subplots(2, 2, figsize=(10, 7), layout="constrained")
blue, red = "#166794", "#b84325"
a, b, c, d = axs.flat


def scans():
    tr, t, ang, pf, cf, y, e = load("al").T
    s, h = np.sin(np.radians(ang)), np.cos(np.radians(ang))
    t = (t - 2739.375) / 365.25
    groups = np.cumsum(np.r_[0, np.diff(np.sort(np.unique(t))) > 4 / 365.25])
    block = groups[np.searchsorted(np.unique(t), t)]
    print("CCDs, transits, groups", len(t), len(np.unique(tr)), len(np.unique(block)))
    for label, x in [("5p", None), ("constant", np.ones(len(t))), ("colour", cf)]:
        D = np.c_[s, h, s * t, h * t, pf]
        if x is not None:
            D = np.c_[D, x]

        def fit(ok):
            A = D[ok] / e[ok, None]
            B = y[ok] / e[ok]
            z = np.linalg.lstsq(A, B, rcond=None)[0]
            return z, np.sqrt(np.diag(np.linalg.inv(A.T @ A))), sum((A @ z - B) ** 2)

        z, se, chi = fit(t == t)
        jk = np.array([fit(block != i)[0][4] for i in np.unique(block)])
        print(
            label,
            z[2:].round(4),
            se[4:].round(4),
            round(chi, 2),
            "group omission",
            jk.min(),
            jk.max(),
            "jackknife SE",
            np.std(jk) * np.sqrt(len(jk) - 1),
        )
        a.plot(np.arange(len(jk)) + 1, jk, ".-", ms=4, label=label)
    a.axhline(raw, ls=":", color="0.3")
    a.set(
        title="A   Leave one observing group out",
        xlabel="Omitted group",
        ylabel="Raw parallax (mas)",
    )
    a.legend(fontsize=8, ncol=3)


def ground():
    for name, label, color in [("det", "PS1", blue), ("zt", "ZTF", red)]:
        t, x, y, k = load(name).T
        day = np.floor(t)
        u = np.array(
            [np.median(np.c_[t, x, y][day == v], axis=0) for v in np.unique(day)]
        )
        tt = (u[:, 0] - 57936.375) / 365.25
        print(
            name,
            len(t),
            len(tt),
            np.ptp(tt),
            [
                np.array(theilslopes(q, tt, 0.95))[[0, 2, 3]].round(1)
                for q in u[:, 1:].T
            ],
        )
        b.scatter(tt + 2017.5, u[:, 2], s=8, alpha=0.55, label=label, color=color)
    x = np.arange(-9, 10)
    b.plot(
        x + 2017.5,
        md * x + (de - round(de, 6)) * 3.6e6,
        color="black",
        lw=1,
        label="Gaia PM",
    )
    b.set(
        title="B   Independent ground positions",
        xlabel="Year",
        ylabel="Declination offset (mas)",
    )
    b.legend(fontsize=8)


def vec(a, d):
    a, d = np.radians([a, d])
    return np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])


rot = np.array(
    [
        [-0.05487556, -0.87343709, -0.48383502],
        [0.49410943, -0.44482963, 0.74698224],
        [-0.86766615, -0.19807637, 0.45598378],
    ]
)
r = rot @ vec(ra, de)
L = rot @ vec(ra + 90, 0)
N = rot @ vec(ra, de + 90)
sun = np.array([11.1, 245.0, 7.25])


def velocity(pc):
    return sun + 4.74047 * pc / 1000 * (ma * L + md * N)


def minimum(pc):
    v = velocity(np.asarray(pc)[..., None])
    return np.linalg.norm(v - (v @ r)[..., None] * r, axis=-1)


def tracks(pc):
    # rightward V, U toward centre. Positive vphi means prograde.
    pos = np.array([-8.2, 0, 0.0208]) + pc * r / 1000
    v = velocity(pc)
    az = np.array([pos[1], -pos[0], 0]) / np.linalg.norm(pos[:2])
    print(
        "pc, vmin, rv*, z, UVW, zero vphi RV, zero W RV",
        pc,
        minimum(pc),
        -sun @ r,
        pos[2],
        v,
        -(v @ az) / (r @ az),
        -v[2] / r[2],
    )
    rv = np.arange(-800, 801)
    vel = v + rv[:, None] * r
    return rv, vel, vel @ az


def crossing(pc, alt=False):
    # backward leapfrog in flattened logarithmic potential, illustrative only
    rv, v, _ = tracks(pc)
    x = np.tile(np.array([-8.2, 0, 0.0208]) + pc * r / 1000, (len(v), 1))

    def acc(p):
        if alt:
            rr = np.linalg.norm(p, axis=1)
            z = np.hypot(p[:, 2], 0.28)
            disk = 6.8e10 / (p[:, 0] ** 2 + p[:, 1] ** 2 + (3 + z) ** 2) ** 1.5
            sph = (
                5e9 / (rr * (rr + 0.7) ** 2)
                + 5.4e11 * (np.log1p(rr / 16) - rr / (16 + rr)) / rr**3
            )
            a = p * (sph + disk)[:, None]
            a[:, 2] += disk * p[:, 2] * 3 / z
            return -4.30091e-6 * a
        q = np.array([1, 1, 1 / 0.9**2])
        return -(233**2) * p * q / ((p * p @ q + 0.2**2)[:, None])

    h = -0.02 * 0.001022712
    res = np.full((len(x), 3), np.nan)
    for j in range(5000):
        v += h / 2 * acc(x)
        prev = x.copy()
        x += h * v
        v += h / 2 * acc(x)
        m = (prev[:, 2] * x[:, 2] <= 0) & np.isnan(res[:, 0])
        if m.any():
            R = np.linalg.norm(x[m, :2], axis=1)
            vc = 233 * np.c_[x[m, 1], -x[m, 0], R * 0] / np.sqrt(R**2 + 0.2**2)[:, None]
            if alt:
                speed = np.sqrt(-R * acc(np.c_[R, R * 0, R * 0])[:, 0])
                vc = np.c_[x[m, 1], -x[m, 0], R * 0] * (speed / R)[:, None]
            res[m] = np.c_[R, R * 0 + (j + 1) * 0.02, np.linalg.norm(v[m] - vc, axis=1)]
    for u in [0, round(-sun @ r), -300, 300]:
        print("RV Rcross time speed vs rotation", u, res[rv == u])
    ok = (res[:, 0] > 3) & (res[:, 0] < 15)
    if ok.any():
        i = np.where(ok)[0][res[ok, 2].argmin()]
        print("lowest in R 3-15", rv[i], res[i])
    return rv, res


scans()
ground()
nom = 1000 / pi
for pc in [1000 / (pi + 2 * err), 516 if n == 59 else 392, nom]:
    tracks(pc)
for row in load("fits"):
    he, g, dust, bands, T, m, age, pc, chi, *joint = row
    if dust and bands == (9 if n == 59 else 4) and g <= 8:
        print("joint chi2 pc K mass floor", joint, minimum(joint[1]))
        print(
            "atmosphere He logg T mass cooling_Myr pc chi2 parallax_sigma vmin",
            he,
            g,
            T,
            m,
            age,
            pc,
            chi,
            (1000 / pc - pi) / err,
            minimum(pc),
        )
x = np.linspace(200, 1450, 500)
c.plot(x, minimum(x), color=blue)
c.axvspan(
    1000 / (pi + err), 1000 / (pi - err), color=blue, alpha=0.13, label="Parallax ±1σ"
)
c.axvline(nom, ls=":", color=blue)
c.axhline(500, color="0.5", ls="--")
for g in [7, 7.5, 8]:
    f = load("fits")
    pc = f[
        (f[:, 0] == 0) & (f[:, 1] == g) & (f[:, 2] == 1) & (f[:, 3] == f[:, 3].max()), 7
    ][0]
    c.scatter(pc, minimum(pc), label=f"H, log g {g}", s=36, zorder=5)
c.set(
    title="C   Distance sets the speed floor",
    xlabel="Distance (pc)",
    ylabel="Minimum Galactic speed (km/s)",
)
c.legend(fontsize=8)
rv, res = crossing(nom)
_, alt = crossing(nom, True)
d.plot(rv, alt[:, 2], color=red, lw=1, label="Disk + halo + bulge")
for j, clr, l in [(0, blue, "3–15 kpc"), (1, "0.65", "Other radii")]:
    good = (res[:, 0] > 3) & (res[:, 0] < 15)
    if j:
        good = ~good
    d.scatter(rv[good], res[good, 2], c=clr, s=4, label=l)
d.axvline(0, ls=":", color="0.4")
d.set(
    title="D   Last plane crossing at nominal distance",
    xlabel="Assumed heliocentric RV (km/s)",
    ylabel="Speed relative to disk (km/s)",
)
d.legend(fontsize=8)
rng = np.random.default_rng(531)
C = np.array([[1, c1, c2], [c1, 1, c3], [c2, c3, 1]])
p, u, w = (rng.multivariate_normal([0] * 3, C, 100000) * [err, ea, ed] + [pi, ma, md]).T
keep = p > 0
v = sun + 4.74047 * (u[:, None] * L + w[:, None] * N) / p[:, None]
v0 = np.linalg.norm(v - (v @ r)[:, None] * r, axis=1)
print(
    "positive-parallax measurement draws",
    np.percentile(v0[keep], [2.5, 16, 50, 84]),
    "fraction above 500",
    np.mean(v0[keep] > 500),
)
x = np.arange(150, 2501)
for scale in [0.14, 0.06]:
    for power in [0, 2]:
        W = x**power * np.exp(
            -0.5 * ((1000 / x - pi) / err) ** 2
            - 0.5 * (np.log10(x / (516 if n == 59 else 392)) / scale) ** 2
        )
        print(
            "radius scatter, volume power, median pc, fraction above 500",
            scale,
            power,
            x[np.searchsorted(W.cumsum(), W.sum() / 2)],
            W[minimum(x) > 500].sum() / W.sum(),
        )
fig.suptitle(
    f"ELG-{n}   |   Proper motion, distance and possible Galactic trajectories",
    weight="bold",
)
fig.savefig(out / "audit.webp", dpi=120, pil_kwargs={"quality": 86})
for tag, track in [("flat", res), ("composite", alt)]:
    for limit in [10, 100]:
        ok = track[:, 1] <= limit
        print(
            tag,
            "crossing by",
            limit,
            "Myr, min RV",
            np.min(rv[ok]) if ok.any() else None,
        )
for pc in [337.6, 422, nom]:
    pos = np.array([-8.2, 0, 0.0208]) + pc * r / 1000
    R = np.linalg.norm(pos)
    vesc = np.sqrt(
        2
        * 4.30091e-6
        * (
            5e9 / (R + 0.7)
            + 6.8e10 / np.hypot(np.linalg.norm(pos[:2]), 3 + np.hypot(pos[2], 0.28))
            + 5.4e11 * np.log1p(R / 16) / R
        )
    )
    half = np.sqrt(max(vesc**2 - minimum(pc) ** 2, 0))
    print(
        "illustrative pc escape floor bound interval if escape>floor",
        pc,
        vesc,
        minimum(pc),
        -sun @ r - half,
        -sun @ r + half,
    )
