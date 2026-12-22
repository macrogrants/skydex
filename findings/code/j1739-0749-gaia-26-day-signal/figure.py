"""Visualize the candidate and the five later observing days."""

import sys
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from analyze import run, arrays, extra

ink, muted, blue, rust, grid = "#142d45", "#455d72", "#007478", "#b64914", "#d7e3e8"
plt.rcParams.update(
    {
        "font.size": 11,
        "font.family": "DejaVu Sans",
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": muted,
        "ytick.color": muted,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": grid,
        "axes.titleweight": "bold",
        "axes.titlepad": 10,
    }
)
u, p, po, pe, days = run(False)
fig, axes = plt.subplots(
    2, 1, figsize=(10.3, 7.7), gridspec_kw={"height_ratios": [1.12, 1]}
)
fig.subplots_adjust(left=0.106, right=0.967, top=0.823, bottom=0.101, hspace=0.6)
fig.text(
    0.036,
    0.935,
    "J1739+0749     /     A candidate signal near 26 days",
    weight="bold",
    size=18,
)
fig.text(
    0.036,
    0.891,
    "Gaia DR4   •   68 training visits, then 7 later visits on 5 days. Positive gain favours the orbit.",
    color=muted,
    size=11.5,
)
for ax in axes:
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=grid, lw=0.9)
top, below = axes
top.set_title("Predictions from the early visits", loc="left", size=13)
t, a, y, w, m = arrays(u)
base = m[0] @ p["coeff"][0]
signal = np.c_[m[0], extra(t, a, [p["P"], 0, 0])] @ p["coeff"][5] - base
top.plot([-2.6, 2.6], [-2.6, 2.6], color=muted, lw=1, ls="--")
for sel, key, tone, mark in [
    (~u.test, "Training", blue, "o"),
    (u.test, "Later", rust, "D"),
]:
    top.errorbar(
        signal[sel],
        (y - base)[sel],
        yerr=u.sigma[sel],
        fmt=mark,
        ms=5 if key == "Training" else 7,
        color=tone,
        ecolor=tone,
        elinewidth=0.8,
        alpha=0.85,
        label=key,
    )
top.set(
    xlabel="Predicted change from five-parameter model (mas)",
    ylabel="Observed residual (mas)",
    xlim=(-2.4, 2.4),
)
top.legend(loc="upper left", frameon=False)
below.set_title("Later gain by visit day and detector split", size=13, loc="left")
for i, (lab, tone) in enumerate(
    [("All detectors", ink), ("Odd to even", blue), ("Even to odd", rust)]
):
    below.bar(
        1 + np.arange(5) + 0.22 * (i - 1), days[i], width=0.195, color=tone, label=lab
    )
below.axhline(0, lw=0.9, c=muted)
below.set(
    xticks=np.arange(1, 6),
    xlabel="Later day in chronological order",
    ylabel="Daily loss reduction",
    ylim=(-12, 15),
)
below.legend(frameon=False, loc="upper right", ncol=1)
fig.savefig(
    sys.argv[1], dpi=145, format="webp", pil_kwargs={"quality": 90, "method": 6}
)
