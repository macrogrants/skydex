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
    "Gaia DR4    /    Solar acceleration and spatial noise",
    size=18,
    weight="bold",
    color="#1a344b",
)
blue = "#25659a"
red = "#bc522f"
green = "#008477"
gray = "#7c8999"
a, h = ax.ravel()
r = pd.read_csv("correlations.csv")
for lab, f, col, sty in [
    ("Belt", "belt", red, "-"),
    ("Polar caps", "caps", blue, "-"),
    ("Bright × fainter, belt", "belt", red, "--"),
    ("Bright × fainter, caps", "caps", blue, "--"),
]:
    u = r[(r["sample"] == ("cross" if sty == "--" else "all")) & (r.region == f)]
    a.plot(
        [5, 13, 20, 29.5, 45],
        u.C,
        color=col,
        ls=sty,
        marker="o" if sty == "-" else None,
        label=lab,
    )
a.axhline(0, color=gray, lw=0.7)
a.legend(frameon=False, fontsize=9)
a.set(
    title="A   Nearby quasars share residual motion",
    xlabel="Angular separation, bin midpoint (degrees)",
    ylabel="Half-vector covariance (μas²/yr²)",
)
t = pd.read_csv("transfer.csv").set_index("model")
for idx, (key, lab) in enumerate(
    [
        ("source sandwich", "Source noise only"),
        ("5deg", "5°"),
        ("90", "9.84°"),
        ("15deg", "15°"),
        ("belt REML", "Latitude-dependent"),
    ]
):
    row = t.loc[key]
    v = row.sigma_g
    h.errorbar(
        5.833, 4 - idx, xerr=v, color=green if idx == 2 else blue, fmt="o", capsize=4
    )
    h.text(6.39, 4 - idx, "±%.3f" % v, va="center", ha="left", color="#1a344b")
h.set(
    yticks=range(5),
    yticklabels=["Latitude-dependent", "15°", "9.84°", "5°", "Source noise only"],
    xlim=(5.23, 6.66),
    ylim=(-0.5, 4.5),
    xlabel="Acceleration amplitude (μas/yr), conditional 1σ",
    title="B   Degree-10 fit, different error models",
)
for p in ax.ravel():
    p.grid(axis="y", alpha=0.13)
fig.savefig("audit.webp", dpi=140, pil_kwargs={"quality":90})
