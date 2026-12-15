from astro import *
from controls import evaluate
from post import posterior, predict
from scipy.ndimage import gaussian_filter1d

plt.rcParams.update(
    {"axes.spines.top": False, "axes.spines.right": False, "font.size": 10}
)
blue = "#145a84"
red = "#bc4319"
teal = "#008877"
grey = "#656671"
fig, axs = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")
ax, bx, cx, dx = axs.ravel()
O = ogle(10)
ax.errorbar(
    O[:, 0] - t0,
    O[:, 1] - 16.57,
    yerr=O[:, 2],
    fmt=".",
    ms=5,
    color=blue,
    alpha=0.83,
    label="OGLE I, 10 d medians",
)
t, g, eg = gaia().T
ax.errorbar(
    t - t0,
    -2.5 * np.log10(g / np.median(g[abs(t - t0) > 214])),
    yerr=1.086 * eg / g,
    color=red,
    fmt="s",
    ms=4,
    label="Gaia G",
)
x = np.arange(-350, 350)
r = (x / 61) ** 2 + 1.535**2
ax.plot(
    x,
    -2.5 * np.log10((r + 2) / np.sqrt(r * (r + 4))),
    color="k",
    lw=1.3,
    label="Nominal point lens",
)
d = O[:, 0] - t0
ax.axvspan(d[d < 0].max(), d[d > 0].min(), alpha=0.11, color=grey)
ax.set(
    xlim=(-315, 315),
    ylim=(0.059, -0.161),
    title="A   Photometric wings and the winter gap",
    xlabel="Days from HJD 2457379.59",
    ylabel="Magnitude change",
)
ax.legend(fontsize=8, frameon=False)
D = raw("strict")
score, th, r0, rl, b = evaluate(D)
t = D[:, 0] - t0
sel = abs(t) < 214
bx.errorbar(t[~sel], r0[~sel], yerr=D[~sel, 4], fmt=".", color=blue, alpha=0.6)
bx.errorbar(
    t[sel], r0[sel], yerr=D[sel, 4], fmt="o", color=red, ms=4, label="Event scans"
)
bx.scatter(
    t,
    r0 - rl,
    marker="_",
    s=82,
    color="black",
    label="Fitted change, including baseline refit",
)
bx.axhline(0, color=grey, lw=0.6)
bx.set(
    title="B   Gaia residuals after five parameters + 3ψ, 5ψ",
    xlabel="Days from peak",
    ylabel="Along-scan residual (mas)",
)
bx.legend(frameon=False, fontsize=8)
rows = list(csv.DictReader(open(root / "profiles.csv")))
for mode, style in [("parent", "-"), ("fresh", "--")]:
    selection = [r for r in rows if r["mode"] == mode]
    base = min(float(r["chi"]) for r in selection if r["kind"] == "free")
    for kind, col, label in [
        ("free", blue, "Free flux fractions"),
        ("MS", red, "Luminous MS refit"),
    ]:
        xy = np.array(
            [
                [float(r["mass"]), float(r["chi"]) - base]
                for r in selection
                if r["kind"] == kind and float(r["mass"]) > 0
            ]
        )
        cx.semilogx(
            *xy.T,
            ls=style,
            color=col,
            marker=".",
            label=label
            + " / "
            + ("parent inputs" if style == "-" else "new bins & cuts"),
        )
cx.axhline(9, ls=":", color="gray")
cx.set(
    title="C   Lens mass profiles",
    xlabel="Lens mass (solar masses)",
    ylabel="Δχ² relative to best free fit",
    ylim=(-0.8, 20),
)
cx.set_xticks(
    [0.2, 0.5, 1, 1.4, 2, 3, 5, 10, 15],
    ["0.2", "0.5", "1", "1.4", "2", "3", "5", "10", "15"],
)
cx.legend(frameon=False, fontsize=8)
M, pe, W, sep, pa = posterior("parent")
for factor, label, col in [
    (pe, "Uniform πE", teal),
    (pe * 0 + 1, "Log-uniform πE", blue),
]:
    x = np.logspace(-1, 2.5, 90)
    hist = np.histogram(M, x, weights=W * factor / (W @ factor))[0]
    dx.semilogx(
        np.sqrt(x[:-1] * x[1:]),
        gaussian_filter1d(hist, 1.2) / np.log10(x[1] / x[0]),
        color=col,
        label=label,
        lw=2,
    )
dx.axvline(3, ls="--", color=red, label="3 solar masses")
dx.set(
    xlim=(0.2, 200),
    title="D   Prior sensitivity under a dark-lens model",
    xlabel="Lens mass (solar masses)",
    ylabel="Density per dex",
)
dx.legend(frameon=False, fontsize=8)
fig.suptitle("ELG-61   /   OGLE-2016-BLG-0016", size=17)
fig.savefig(root / "ELG-61.png", dpi=165)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 5), layout="constrained")
t, s, c, X, y, err, gr = ast()
a = np.linspace(0, 2 * np.pi, 250)
ax.plot(np.sin(a) * 237, np.cos(a) * 237, ls=":", color=grey)
ax.scatter(
    237 * np.sin(np.radians(241.6)),
    237 * np.cos(np.radians(241.6)),
    color="black",
    s=64,
    marker="x",
    label="Parent PA applied to lens",
)
N = sep * np.cos(np.radians(pa))
E = sep * np.sin(np.radians(pa))
sel = np.random.default_rng(41).choice(len(N), 1500, p=W)
ax.scatter(E[sel], N[sel], s=5, alpha=0.14, color=blue)
for mass, kind, label, col in [
    ("5", "free", "5 solar masses", teal),
    ("0.8", "MS", "0.8 solar masses (MS)", red),
]:
    r = next(
        r
        for r in rows
        if r["mode"] == "parent" and r["kind"] == kind and r["mass"] == mass
    )
    dt, te, u, phi, th, pe = [float(r[k]) for k in "dt te u phi th pe".split()]
    z, p = predict(dt, te, u, np.deg2rad(phi), th, pe)
    ax.scatter(
        z * np.sin(np.deg2rad(p)),
        z * np.cos(np.deg2rad(p)),
        s=85,
        marker="*",
        color=col,
        label=label,
    )
ax.axhline(0, color=grey, lw=0.6)
ax.axvline(0, color=grey, lw=0.6)
ax.scatter(0, 0, c="k", marker="+", s=68)
ax.set(
    xlim=(320, -320),
    ylim=(-290, 290),
    aspect="equal",
    xlabel="East offset (mas)",
    ylabel="North offset (mas)",
    title="Lens relative to source, 2027.0",
)
ax.legend(loc="lower left", frameon=False, fontsize=8)
for frac, col, label in [
    ("None", blue, "Free source fractions"),
    ("1", red, "Unblended"),
]:
    angle, delta, *_ = np.loadtxt(root / f"direction{frac}.csv", delimiter=",").T
    bx.plot(angle, delta, color=col, label=label)
bx.axvline(75, color=teal, ls="--", label="Joint 5 solar mass fit")
bx.set(
    xlabel="Lens motion PA east of north (degrees)",
    ylabel="Photometry-only Δχ²",
    title="Does photometry determine the direction?",
    ylim=(-0.1, 2.1),
    xlim=(0, 360),
)
bx.legend(frameon=False, fontsize=8)
fig.savefig(root / "ELG-61-AO.png", dpi=170)
