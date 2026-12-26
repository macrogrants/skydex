"""Draws figure 1 of the note from the tables beside this file.  python3 figure.py  ->  figure1.png
Needs numpy, pandas, matplotlib."""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
INK, MUTED, TESS, GAIA, DECAM, TRUE = "#1B1F2A", "#5B5F6B", "#7A8494", "#12151C", "#5B4BB5", "#C8102E"


def draw(fig):
    st, gaia = pd.read_csv(HERE / "stars.csv"), pd.read_csv(HERE / "gaia_dr4_epochs.csv")
    pic, fold, test = pd.read_csv(HERE / "pictures.csv"), pd.read_csv(HERE / "tess_folded.csv"), pd.read_csv(HERE / "orbit_test.csv")
    gs = fig.add_gridspec(4, 4, left=.068, right=.985, top=.945, bottom=.318, hspace=.47, wspace=.13)
    gt = fig.add_gridspec(1, 1, left=.068, right=.985, top=.247, bottom=.083)
    for k, s in enumerate(st.itertuples()):
        ax = fig.add_subplot(gs[k // 4, k % 4]); f = fold[fold.no == s.no]; w = f.minutes_from_mid_eclipse.abs().max() + .6
        lo, hi = (52, 114) if s.no == 10 else (-38, 178) if s.no < 5 else (-38, 156)
        ax.axhline(100, color="#C9CCD4", lw=.7, zorder=0)
        if s.no != 10:
            ax.axhline(0, color="#C9CCD4", lw=.7, zorder=0)
        ax.errorbar(f.minutes_from_mid_eclipse, 100 * f.light_share, 100 * f.err, fmt="o", ms=2.3, mew=0, color=TESS, elinewidth=.6, zorder=2, label="TESS, all eclipses added")
        p = pic[(pic.no == s.no) & (pic.minutes_from_mid_eclipse.abs() < w)]
        ax.errorbar(p.minutes_from_mid_eclipse, 100 * p.light_left, 100 * p.light_left_err, fmt="s", ms=3.4, mew=0, color=DECAM, elinewidth=.7, zorder=3, label="DECam, single pictures (letter: filter)")
        g = gaia[(gaia.no == s.no) & (gaia.minutes_from_mid_eclipse.abs() < w)]
        ax.errorbar(g.minutes_from_mid_eclipse, 100 * g.g_light_share, 100 * g.g_err, fmt="^", ms=4, mew=0, color=GAIA, elinewidth=.7, zorder=4, label="Gaia DR4, single visits (G)")
        shift = {"c4d_131219_065259_z_cat": -4, "c4d_131028_065449": -5, "c4d_131112_060339": 4, "c4d_140113_025600": -5, "c4d_170826_081910": 4, "c4d_181106_080757": -4, "c4d_140916_011824": -4, "c4d_170912_022520": 3}  # letters that would touch each other
        for q in p[(p.light_left < .93) & (p.minutes_from_mid_eclipse.abs() < s.eclipse_length_min / 2 + 1.6)].itertuples():
            right = q.minutes_from_mid_eclipse >= 0 or s.no == 1; dy = shift.get(q.picture, 0)
            ax.annotate(q.band, (q.minutes_from_mid_eclipse, 100 * q.light_left), xytext=(4 if right else -4, dy), textcoords="offset points", ha="left" if right else "right", va="center", fontsize=7, color=DECAM, zorder=5)
        ax.set_xlim(-w, w); ax.set_ylim(lo, hi); ax.set_yticks([60, 80, 100] if s.no == 10 else [0, 50, 100])
        if k % 4 and s.no != 10:
            ax.set_yticklabels([])
        if k % 4 == 0:
            ax.set_ylabel("Normal light (%)")
        if k // 4 == 3:
            ax.set_xlabel("Minutes from mid-eclipse")
        P = s.period_minutes
        ax.annotate(str(s.no), (0, 1), xytext=(0, 3), textcoords="offset points", xycoords="axes fraction", fontsize=9, weight="bold", va="bottom")
        ax.annotate(f"orbit {P:.1f} min" if P < 120 else f"orbit {P / 60:.2f} h", (0, 1), xytext=(13, 3), textcoords="offset points", xycoords="axes fraction", fontsize=8, va="bottom", color=INK)
        if k == 0:
            h = ax.get_legend_handles_labels()
    order = [h[1].index(x) for x in ("TESS, all eclipses added", "Gaia DR4, single visits (G)", "DECam, single pictures (letter: filter)")]
    fig.legend([h[0][i] for i in order], [h[1][i] for i in order], loc="upper left", bbox_to_anchor=(.06, .995), ncols=3, frameon=False, fontsize=8, handletextpad=.4, columnspacing=1.6)
    ax = fig.add_subplot(gt[0]); rng = np.random.default_rng(1)
    for n in st.no:
        t = test[test.no == n]; w = t[t.orbit == "wrong"].strength.values
        ax.plot(n + rng.uniform(-.17, .17, len(w)), w, ".", ms=2.4, mew=0, color="#9AA1AE", label="400 wrong orbits" if n == 1 else None, rasterized=True)
        ax.plot(n, t[t.orbit == "true"].strength.values[0], "D", ms=5, mew=0, color=TRUE, label="the orbit of this note" if n == 1 else None)
    ax.set_yscale("log"); ax.set_ylim(1, 420); ax.set_yticks([2, 5, 10, 20, 50, 100, 200]); ax.set_yticklabels(["2", "5", "10", "20", "50", "100", "200"]); ax.minorticks_off()
    ax.set_xlim(.4, 16.6); ax.set_xticks(range(1, 17)); ax.set_xlabel("Star number"); ax.set_ylabel("Eclipse strength in TESS")
    ax.annotate("Test", (0, 1), xytext=(0, 3), textcoords="offset points", xycoords="axes fraction", fontsize=9, weight="bold", va="bottom")
    ax.annotate("strongest eclipse that the same program finds with a wrong orbit", (0, 1), xytext=(25, 3), textcoords="offset points", xycoords="axes fraction", fontsize=8, va="bottom", color=INK)
    ax.legend(loc="upper right", ncols=2, frameon=False, fontsize=8, handletextpad=.3, bbox_to_anchor=(1, 1.0), markerscale=1.0)
    fig.text(.068, .012, "Candidates until others confirm them. Table 2 of the note says who reported what before. Danielius Stasiulis, 25 December 2026.", fontsize=7, color=MUTED)


if __name__ == "__main__":
    plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .6,
                         "xtick.major.width": .6, "ytick.major.width": .6, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                         "xtick.labelcolor": INK, "ytick.labelcolor": INK})
    F = plt.figure(figsize=(183 / 25.4, 232 / 25.4)); draw(F); F.savefig(HERE / "figure1.png", dpi=300); print("figure1.png")
