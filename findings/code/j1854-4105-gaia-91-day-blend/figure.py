"""Render the published figure from the offline tables."""

from analyze import run, scene, arrays, fit
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np
import sys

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
        "axes.titlepad": 12,
    }
)
f, p, peaks, d, resid, multi, c, rot, projected = run()
fig = plt.figure(figsize=(10.8, 8.1), facecolor="white")
axes = fig.add_gridspec(
    2,
    2,
    left=0.087,
    right=0.977,
    bottom=0.10,
    top=0.865,
    wspace=0.255,
    hspace=0.56,
    height_ratios=[1.13, 1],
)
top = fig.add_subplot(axes[0, :])
left = fig.add_subplot(axes[1, 0])
right = fig.add_subplot(axes[1, 1])
for ax in [top, left, right]:
    ax.grid(axis="y", color=grid, lw=0.8)
    ax.set_axisbelow(True)
fig.text(
    0.025,
    0.947,
    "J1854+4105     /     One peak, two explanations",
    weight="bold",
    size=19,
)
fig.text(
    0.025,
    0.902,
    "Circular fits at 71 Gaia scan times and directions. The synthetic pair has no short-period orbit.",
    size=12,
    color=muted,
)
for j, (tone, key, ls) in enumerate(
    [
        (ink, "Observed", "-"),
        (rust, "Blend, 45 mas", "--"),
        (blue, "Blend, 55 mas", ":"),
    ]
):
    top.plot(1 / f, p[:, j], ls, color=tone, lw=2.2, label=f"{key}   {peaks[j]:.3f} d")
top.set(
    xlim=(30, 155),
    ylim=(0, 1.02),
    ylabel="Residual power explained",
    xlabel="Trial period (days)",
)
top.axvline(365.25 / 4, lw=1, color=muted, alpha=0.5)
top.legend(frameon=False, loc="upper right", fontsize=11)
top.set_xticks(
    [30, 45, 60, 75, 91.31, 105, 120, 135, 150],
    ["30", "45", "60", "75", "91.31", "105", "120", "135", "150"],
)
left.set_title("Gaia   /   87 visits", loc="left", size=14)
left.axhline(0, lw=0.85, color=muted)
left.axvline(0, lw=0.85, color=grid)
for bit, key, tone, mark in [
    (False, "One peak", ink, "o"),
    (True, "Multiple", rust, "^"),
]:
    sel = multi == bit
    left.scatter(
        d[sel], resid[sel], s=27, alpha=0.86, color=tone, marker=mark, label=key
    )
left.set(
    xlim=(-254, 254),
    ylim=(-8, 10),
    yticks=[-6, -3, 0, 3, 6],
    xlabel="Projected separation (mas)",
    ylabel="Position residual (mas)",
)
left.legend(
    ncol=2, frameon=False, loc="upper center", handletextpad=0.4, columnspacing=0.7
)
right.set_title("Pan-STARRS1   /   76 detections", loc="left", size=14)
base = c[c.band == "g"]
for j, k in enumerate("grizy"):
    sub = c[c.band == k]

    def shift(omit):
        return (projected(sub, omit) - projected(base, omit)) @ rot

    points = np.array([shift(i) for i in set(sub.night) | set(base.night)])
    for m, tone, label, shiftx in [
        (0, blue, "Along", -0.08),
        (1, rust, "Across", 0.08),
    ]:
        right.plot(
            [j + shiftx] * 2,
            [points[:, m].min(), points[:, m].max()],
            lw=1.6,
            color=tone,
        )
        right.scatter(
            j + shiftx, shift(-1)[m], color=tone, s=46, label=label if j == 0 else None
        )
right.set(
    xlim=(-0.46, 4.46),
    ylim=(-66, 183),
    xticks=range(5),
    xticklabels=list("grizy"),
    ylabel="Offset from g (mas)",
    xlabel="Filter, from blue to red",
)
right.axhline(0, lw=0.85, color=muted, zorder=-1)
right.legend(frameon=False, loc="upper left", handletextpad=0.3)
fig.savefig(
    sys.argv[1], dpi=150, format="webp", pil_kwargs={"quality": 92, "method": 6}
)
