from basis import *
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams.update(
    {
        "font.size": 10.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelcolor": "#243d53",
        "axes.titlecolor": "#1a344b",
        "figure.facecolor": "white",
    }
)
fig, ax = plt.subplots(1, 2, figsize=(12.3, 4.7), layout="constrained")
fig.suptitle(
    "Gaia DR4    /    Is the quadrupole confined to the ecliptic belt?",
    size=18,
    weight="bold",
    color="#1a344b",
)
blue = "#25659a"
red = "#bc522f"
green = "#008477"
gray = "#7c8999"
b, c = ax.ravel()
for i, (file, lab) in enumerate(
    [
        ("bright", "G* ≤ 19.1"),
        ("medium", "19.1 < G* ≤ 19.65"),
        ("faint", "19.65 < G* ≤ 20.5"),
        ("all", "All selected"),
    ]
):
    d = np.load(file + "_split.npz")
    for j, col, name in [(3, red, "Belt"), (8, blue, "Outside")]:
        b.errorbar(
            d["coef"][j],
            3 - i + (0.12 if j == 3 else -0.12),
            xerr=d["C"][j, j] ** 0.5,
            fmt="o",
            color=col,
            capsize=3,
            label=name if i == 0 else None,
        )
b.axvline(0, color=gray, ls=":")
b.set(
    yticks=[0, 1, 2, 3],
    yticklabels=["All selected", "19.65 < G* ≤ 20.5", "19.1 < G* ≤ 19.65", "G* ≤ 19.1"],
    xlabel="Ecliptic √2 Re(s₂₂)  (μas/yr)",
    title="A   Regional fits by magnitude",
    ylim=(-0.95, 3.45),
)
b.legend(frameon=False, ncol=2, loc="lower left")
dat = load(690)
C = kernel(*dat)
u, e, n, y, s, beta = dat
X = vsh(u, e, n, 2, E).reshape(len(y), -1)
cuts = np.arange(15, 46, 5)
for j, col, lab in [
    (0, red, "Belt vs zero"),
    (1, blue, "Outside vs zero"),
    (2, green, "Belt vs outside"),
]:
    ps = []
    for cut in cuts:
        m = fit(X, y, C, beta < cut)
        k = fit(X, y, C, beta >= cut)
        ps.append(stat([m, k, m - k][j][11:16], y, C)[-1])
    c.semilogy(cuts, ps, label=lab, color=col, marker="o")
c.axhline(0.05, color=gray, ls="--")
c.set(
    xticks=cuts,
    xlabel="Belt half-width (degrees)",
    ylabel="Nominal five-component p-value",
    title="B   Direct contrast on the 690 submitted cells",
    ylim=(0.001, 1.3),
)
c.legend(frameon=False, fontsize=9, loc="lower left")
for p in ax.ravel():
    p.grid(axis="y", alpha=0.13)
fig.savefig("audit.webp", dpi=140, pil_kwargs={"quality":90})
