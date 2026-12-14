"""Generate the scan diagnostics. Pass an output PNG path as the argument."""
import sys

import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np
import pandas as pd

from analyze import HERE, Q, fit, projection, trajectory, velocities


def draw(path):
    x, _ = fit()
    gap = projection(x)
    fraction = np.abs(gap) / np.linalg.norm(trajectory(x), axis=1)
    reference = Q.loc[fraction < .35, "g_mag"].median()
    peak = pd.read_csv(HERE / "peaks.csv")
    target = peak[peak["sample"] == "target"]
    np.testing.assert_allclose(Q.t, target.t)
    split = target.mult.to_numpy() >= .5
    (a, b), _, _ = velocities(gap)
    ink, teal, red, gray = "#18334e", "#006e72", "#bd4824", "#587087"
    plt.rcParams.update({"font.size": 12, "text.color": ink, "axes.labelcolor": ink,
                         "xtick.color": ink, "ytick.color": ink, "axes.edgecolor": ink})
    fig, (g, r) = plt.subplots(2, 1, figsize=(8, 7.1), sharex=True, dpi=155)
    fig.subplots_adjust(left=.143, right=.966, bottom=.119, top=.91, hspace=.36)
    for ax in [g, r]:
        ax.set_axisbelow(True)
        ax.grid(color="#e3eaf1", lw=.8)
        ax.axvline(0, color="#9aaebe", lw=1, zorder=0)
        ax.spines[["right", "top"]].set_visible(False)
        ax.set_xlim(-165, 165)
        ax.xaxis.set_major_locator(MultipleLocator(50))
        ax.tick_params(length=0, pad=7)
    g.set_title("G-band light loss", loc="left", weight="bold", pad=12)
    g.axhline(-2.5 * np.log10(1 - x[2]), color=gray, ls="--", lw=1.5, zorder=0)
    for mask, color, label in [(~split, teal, "One peak"), (split, red, "Two peaks")]:
        g.scatter(gap[mask], Q.g_mag[mask] - reference, color=color, s=49,
                  edgecolor="white", lw=.8, label=label, zorder=3)
    g.set_ylim(-.075, .69)
    g.set_ylabel("Dimming (mag)")
    g.text(0, .607, "Loss of 41% of the light", ha="center", color=gray, size=11)
    g.legend(ncol=2, loc="lower right", frameon=False, bbox_to_anchor=(1.02, 1.006),
             handletextpad=.25, columnspacing=.9, borderpad=.15, fontsize=11)
    r.set_title("Apparent radial velocity", loc="left", weight="bold", pad=12)
    r.errorbar(gap, Q.radial_velocity, yerr=Q.radial_velocity_error, fmt="none",
               ecolor="#87a2b1", elinewidth=1.3, capsize=2, zorder=1)
    for mask, color in [(~split, teal), (split, red)]:
        r.scatter(gap[mask], Q.radial_velocity[mask], s=49, color=color,
                  edgecolor="white", lw=.8, zorder=3)
    xs = np.array([-155, 155])
    r.plot(xs, a + b * xs, lw=2, color=ink, zorder=2)
    r.set_ylim(-18, 22)
    r.text(.035, .86, "+5.66 km/s per 100 mas", transform=r.transAxes, color=ink, size=11)
    r.set_ylabel("Velocity (km/s)")
    r.set_xlabel("Signed separation along Gaia’s scan (mas)", labelpad=10)
    fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    draw(sys.argv[1])
