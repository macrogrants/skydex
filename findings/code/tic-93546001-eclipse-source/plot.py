"""Plot the measured shifts and out-of-mission tests, with no model curves."""

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

INK = "#142740"
MUTED = "#455e71"
TEAL = "#00796f"
RUST = "#c64a23"
GRID = "#dce5e8"


def draw(events, trials, g, w, output):
    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "text.color": INK,
            "axes.labelcolor": MUTED,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
            "ytick.major.size": 0,
            "xtick.major.size": 0,
            "pdf.fonttype": 42,
        }
    )
    fig = plt.figure(figsize=(10, 8), facecolor="white")
    fig.text(0.078, 0.94, "Which star fades?", fontsize=22, weight="bold")
    fig.text(
        0.08,
        0.895,
        "A is the brighter TIC 93545990. B is the fainter TIC 93546001, 10.6″ away.",
        fontsize=12,
    )
    fig.text(
        0.079,
        0.823,
        "01    Where the light disappears in TESS images",
        fontsize=14,
        weight="bold",
    )
    ax = fig.add_axes([0.115, 0.49, 0.83, 0.24])
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.axvline(0, color=INK, lw=1)
    ax.set(
        xlim=(-0.35, 0.30),
        ylim=(6.62, -0.62),
        yticks=range(7),
        yticklabels=[f"S{s}" for s in sorted(events.sector.unique())],
    )
    ax.set_xlabel("Projected shift from the blended center (pixels)", labelpad=7)
    labels = []
    for source, offset, color, label, marker in [
        ("A", 0, RUST, "Injected at A", "s"),
        ("B", -0.16, TEAL, "Injected at B", "o"),
        ("real", 0.16, INK, "Observed", "D"),
    ]:
        q = trials[(trials.source == source) & (trials.offset_px == 0)]
        for i, (_, z) in enumerate(q.groupby("sector")):
            x = z.shift115
            ax.plot(
                [x.min(), x.max()],
                [i + offset] * 2,
                lw=2.6,
                color=color,
                solid_capstyle="round",
            )
            ax.scatter(
                x.median(),
                i + offset,
                c=color,
                s=36,
                edgecolors="white",
                lw=0.55,
                zorder=4,
                marker=marker,
            )
        labels.append(Line2D([], [], color=color, marker=marker, lw=1.7, label=label))
    ax.legend(
        handles=labels,
        loc="lower left",
        bbox_to_anchor=(-0.05, 1.018),
        fontsize=10,
        ncol=3,
        frameon=False,
        borderaxespad=0,
        columnspacing=1.7,
    )
    ax.text(
        0.995,
        1.065,
        "Median and full range",
        ha="right",
        transform=ax.transAxes,
        color=MUTED,
        fontsize=10,
    )
    fig.text(
        0.079,
        0.355,
        "02    Brightness near the times predicted by TESS",
        fontsize=14,
        weight="bold",
    )
    for i, (data, key, title) in enumerate(
        [(g, "g_mag", "Gaia G"), (w, "W1", "NEOWISE W1")]
    ):
        ax = fig.add_axes([0.115 + 0.456 * i, 0.115, 0.375, 0.165])
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.axvline(0, color=MUTED, lw=0.9, ls="--")
        ax.set_title(title, loc="left", fontsize=12, weight="bold", pad=9)
        for lab, c, m in [("A", RUST, "s"), ("B", TEAL, "o")]:
            d = data[data.star == lab].dropna(subset=[key])
            ref = d[key].median() if i == 0 else d.loc[abs(d.dt) > 150, key].median()
            near = d[abs(d.dt) <= 240]
            ax.scatter(
                near.dt / 60,
                near[key] - ref,
                s=38 if i == 0 else 13,
                marker=m,
                color=c,
                edgecolors="white",
                lw=0.4,
                alpha=0.93 if i == 0 else 0.82,
                label=lab,
            )
        ax.set(
            xlim=(-4.05, 4.05),
            xticks=[-4, -2, 0, 2, 4],
            ylim=(0.22, -0.085),
            yticks=[0, 0.1, 0.2],
            xlabel="Hours from predicted center",
        )
        if i == 0:
            ax.set_ylabel("Dimming (mag)")
            ax.legend(
                loc="lower right",
                ncol=2,
                frameon=False,
                borderaxespad=0.3,
                columnspacing=0.6,
                handletextpad=0.1,
            )
    fig.text(
        0.08,
        0.017,
        "All seven sectors favor B. The lower panels show individual measurements within four hours of eclipse.",
        fontsize=10,
        color=MUTED,
    )
    options = (
        {"pil_kwargs": {"quality": 89, "method": 6}} if output.suffix == ".webp" else {}
    )
    fig.savefig(output, dpi=145, **options)
    plt.close(fig)
