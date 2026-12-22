"""Observed velocities and donor-subtracted wing motion. No hot-star RVs inferred."""

from plot import *
from scipy.optimize import brentq

F, W = data(-1)
cool = build(4500, 16, 0.6)(lam / (1 + (gamma - 76 * s[:, None]) / C))
D = F - 0.335 * cool
vout = pd.DataFrame(
    dict(btjd=t, phase=phase, cool_rv_bary=rv, cool_fit_bary=gamma - k1 * s)
)
fig, axes = plt.subplots(
    1, 3, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1.25, 1, 1]}
)
fig.subplots_adjust(left=0.065, right=0.986, bottom=0.18, top=0.765, wspace=0.28)
fig.text(
    0.049,
    0.91,
    "TIC 45918514   /   Absorption and emission through one orbit",
    weight="bold",
    fontsize=18,
)
fig.text(
    0.05,
    0.845,
    "64 Gaia RVS transits   •   The orange curve is the all-wavelength Albireo fit. Wing estimates sample a different part of each blend.",
)
a = axes[0]
p = np.linspace(0, 1, 301)
a.axhline(0, lw=0.8, color=grey)
a.plot(p, -k1 * np.sin(2 * np.pi * p), color=navy, lw=1.8)
a.scatter(phase, rv - gamma, s=20, c=navy, alpha=0.8, label="Cool star")
a.plot(
    p, 26 * np.sin(2 * np.pi * p), color=orange, ls="--", lw=1.8, label="26 km/s model"
)
a.set(
    xlim=(0, 1),
    ylim=(-96, 96),
    xlabel="Orbital phase",
    ylabel="Velocity relative to systemic (km/s)",
    title="A   Cool star and wing estimates",
)
for j, (ax, c, color) in enumerate(zip(axes[1:], ca[1:], [green, "#9668ae"])):
    v = C * (lam / c - 1) - gamma
    k = abs(v) < 345
    ok = good[:, k].all(1)
    u = v[k]

    def balance(x, row):
        return row @ (
            np.exp(-0.5 * ((u - x - 185) / 32) ** 2)
            - np.exp(-0.5 * ((u - x + 185) / 32) ** 2)
        )

    vals = []
    for row, use in zip(D[:, k], ok):
        if use and balance(-65, row) > 0 and balance(65, row) < 0:
            vals.append(brentq(balance, -65, 65, args=(row,)))
        else:
            vals.append(np.nan)
    print(c, np.sum(np.isfinite(vals)), np.nanpercentile(vals, [5, 95]))
    vout["wing%d_relative" % c] = vals
    a.scatter(
        phase,
        vals,
        c=color,
        s=16,
        marker=["o", "^"][j],
        alpha=0.69,
        label="%d nm wings" % c,
    )
    for idx in range(10):
        ix = (np.floor(phase * 10) == idx) & ok
        if not ix.any():
            continue
        line = np.average(D[ix][:, k], axis=0, weights=1 / sig[ix] ** 2)
        baseline = idx * 0.1
        ax.plot(u, baseline + 0.21 * line, color=color, lw=1.35)
        ax.plot([-310, 310], [baseline] * 2, color=grey, lw=0.45, alpha=0.5)
    ax.axvline(0, lw=0.8, c=grey)
    for x in [-185, 185]:
        ax.axvline(x, lw=0.8, c=grey, ls=":")
    ax.set(
        xlim=(-310, 310),
        ylim=(-0.03, 1.01),
        yticks=np.arange(10) / 10,
        yticklabels=["%.2f" % (i * 0.1 + 0.05) for i in range(10)],
        title="%s   %.2f nm blend" % ("BC"[j], c),
        xlabel="Relative velocity (km/s)",
    )
    if j == 0:
        ax.set_ylabel("Phase bin centre")
a.legend(
    ncol=2,
    fontsize=8,
    loc="upper center",
    bbox_to_anchor=(0.5, -0.18),
    columnspacing=0.9,
    handlelength=1.7,
)
fig.text(
    0.44,
    0.037,
    "After subtracting a scaled cool template. Dotted lines mark ±185 km/s.",
    fontsize=9,
)
fig.savefig("phase.png", dpi=150)
vout.to_csv("phase.csv", index=False, float_format="%.7f")
rows = []
for experiment in ["diff", "diffmet", "diffobs", "diff10"]:
    z = np.load(experiment + ".npz")
    for rot in [30, 100, 150, 250]:
        rows.extend([[experiment, rot, *row] for row in z[str(rot)]])
pd.DataFrame(
    rows,
    columns=[
        "experiment",
        "vsini",
        "K_in",
        "fit_p16",
        "fit_median",
        "fit_p84",
        "detection_fraction",
        "detected_and_within6_fraction",
    ],
).to_csv("injections.csv", index=False)
# Resample visit groups with replacement, keeping paired lines together.
rng = np.random.default_rng(410)
n = groups.max() + 1
counts = rng.multinomial(n, np.full(n, 1 / n), size=5000)
X = np.c_[np.ones_like(s), s, np.cos(2 * np.pi * phase)]
coefs = []
for c in ca[1:]:
    v = vout["wing%d_relative" % c].to_numpy()
    use = np.isfinite(v)
    x = X[use]
    w = np.vstack((np.ones(n), counts))[:, groups[use]] / sig[use] ** 2
    mat = (w @ (x[:, :, None] * x[:, None, :]).reshape(len(x), 9)).reshape(-1, 3, 3)
    rhs = w @ (x * v[use, None])
    coefs.append(np.linalg.solve(mat, rhs[:, :, None])[:, :, 0])
cat = np.hstack(coefs)
print(
    "constant, sine, cosine (854 then 866) and 16/84 percentiles",
    cat[0],
    np.percentile(cat[1:], [16, 84], axis=0),
)
np.savetxt(
    "wing_draws.csv",
    cat,
    delimiter=",",
    fmt="%.5f",
    header="offset854,sin854,cos854,offset866,sin866,cos866",
)
