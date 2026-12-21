from model import *
from scipy.stats import t as tdist

Q = P[(P.bp_mag > 17) & (P.rp_mag > 15)].copy()
d = raw("all")
a = np.radians(d[np.argmin(abs(Q.g_obs_time.values[:, None] - d[:, 0]), 1), 1])
Q["gid"] = group(Q.g_obs_time.values)
Q["color"] = Q.bp_mag - Q.rp_mag
Q["colorerr"] = 1.0857 * np.hypot(1 / Q.bp_flux_over_error, 1 / Q.rp_flux_over_error)
print(Q.groupby("gid")[["g_obs_time", "g_mag", "color", "colorerr"]].mean().round(3))
for h in [[], [2, 4], [2, 3, 4, 5]]:
    for mean in [False, True]:
        X = np.stack(
            [np.ones(len(Q)), 16.87 - Q.g_mag.values]
            + [g(a * j) for j in h for g in [np.cos, np.sin]],
            1,
        )
        y = Q.color.values
        idx = Q.gid.values
        n = max(idx) + 1
        if mean:
            X = np.array([X[idx == j].mean(0) for j in range(n)])
            y = np.array([y[idx == j].mean() for j in range(n)])
            idx = np.arange(n)
        V = np.linalg.inv(X.T @ X)
        b = V @ X.T @ y
        influence = (X @ V) * (y - X @ b)[:, None]
        sig = np.sqrt(
            np.sum([influence[idx == j].sum(0) ** 2 for j in range(n)], 0)
            * n
            / (n - 1)
            * (len(y) - 1)
            / (len(y) - len(b))
        )
        print(
            h,
            mean,
            "deltaColor/bright",
            b[1],
            sig[1],
            b[1] / sig[1],
            tdist.sf(b[1] / sig[1], n - 1) * 2,
        )
# Paired, grouped resampling of all bands
Y = 10 ** (-0.4 * (Q[["g_mag", "bp_mag", "rp_mag"]].values - 16.84))
g = Q.gid.values
n = g.max() + 1
wt = np.random.default_rng(7).multinomial(n, np.ones(n) / n, size=5000)[:, g]
wt = np.vstack([np.ones(len(g)), wt])


def colors(z):
    m = wt.sum(1)
    c = wt @ z / m
    q = wt @ Y / m[:, None]
    slope = (wt @ (z[:, None] * Y) / m[:, None] - q * c[:, None]) / (
        (wt @ z**2 / m - c * c)[:, None]
    )
    intercept = q - slope * c[:, None]
    with np.errstate(invalid="ignore"):
        source = -2.5 * np.log10(slope[:, 1] / slope[:, 2])
        blend = -2.5 * np.log10(intercept[:, 1] / intercept[:, 2])
        G = 16.84 - 2.5 * np.log10(intercept[:, 0])
    r = np.stack(
        [
            slope[:, 0] / (slope[:, 0] + intercept[:, 0]),
            G,
            source,
            blend,
            source - blend,
        ],
        1,
    )
    return np.r_[r[0], np.nanpercentile(r[1:, 3], [16, 84]), np.nanstd(r[1:, -1])]


t = Q.g_obs_time.values - t0
print("direct", colors(A((t / 81.05) ** 2 + 0.6499**2)))
print("nopar", colors(A(((t + 0.20) / 88.78) ** 2 + 0.6277**2)))
R = pd.read_csv("physical.csv")
n, e = sun(t + t0)
vals = []
for i, row in R.iterrows():
    phi = np.deg2rad(row.pa)
    tau = (t - row["dt"]) / row.te + row.pe * (n * np.cos(phi) + e * np.sin(phi))
    beta = row.u + row.pe * (n * np.sin(phi) - e * np.cos(phi))
    vals.append(colors(A(tau * tau + beta * beta)))
R[["Gfrac", "blendG", "src", "blend", "diff", "low", "hi", "sd"]] = vals
R["delta"] = R.chi - R.groupby("mode").chi.transform(lambda v: v.iloc[0])
R.to_csv("color.csv", index=False)
print(
    R[(R.mass.isin([0, 1, 1.15, 1.5, 2.5])) & (R.kind != "moving")][
        [
            "mode",
            "kind",
            "mass",
            "M",
            "delta",
            "pe",
            "theta",
            "fs",
            "blendG",
            "src",
            "blend",
            "low",
            "hi",
            "muhel",
            "pahel",
        ]
    ]
    .round(3)
    .to_string(index=False)
)
