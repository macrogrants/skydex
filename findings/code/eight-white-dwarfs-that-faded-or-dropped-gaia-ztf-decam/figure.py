"""Draws the two figures of the note from the tables beside this file.  python3 figure.py  ->  figure1.png, figure2.png
Needs numpy, pandas, matplotlib."""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
INK, MUTED, RULE, BAND, DOT = "#1B1F2A", "#5B5F6B", "#C9CCD4", "#E7EAF0", "#8F97A6"
GAIA, ZG, ZR, DECAM, FIND = "#12151C", "#0F5FA3", "#E0641A", "#5B4BB5", "#C8102E"
RANGE = {1: (87, 106), 2: (89.5, 104.5), 3: (87, 107), 4: (64, 122), 5: (87, 110), 6: (89, 108), 7: (85, 109), 8: (85, 108)}
PLACE = ((0.36, 0.12), (0.42, 0.02))  # of the two small legends
CREDIT = "Candidates until others confirm them. The note says who reported what before. Danielius Stasiulis, 25 December 2026."


def year(mjd):
    return 2015 + (np.asarray(mjd, float) - 57023) / 365.25


def head(ax, tag, text, shift):
    ax.annotate(tag, (0, 1), xytext=(0, 3), textcoords="offset points", xycoords="axes fraction", fontsize=9, weight="bold", va="bottom")
    ax.annotate(text, (0, 1), xytext=(shift, 3), textcoords="offset points", xycoords="axes fraction", fontsize=8, va="bottom", color=INK)


def means(t, y, e, days):
    """Means over windows of the given length, weighted by the errors."""
    b = np.floor(t / days); out = []
    for u in np.unique(b):
        k = b == u; w = 1 / e[k] ** 2
        out.append(((t[k] * w).sum() / w.sum(), (y[k] * w).sum() / w.sum(), 1 / np.sqrt(w.sum())))
    return np.array(out).T


def curves(fig):
    st, ga, zt = pd.read_csv(HERE / "stars.csv"), pd.read_csv(HERE / "gaia_dr4_epochs.csv"), pd.read_csv(HERE / "ztf_nights.csv")
    de, ev = pd.read_csv(HERE / "decam_pictures.csv"), pd.read_csv(HERE / "events.csv")
    tg, tz = pd.read_csv(HERE / "neighbours_test_gaia.csv"), pd.read_csv(HERE / "neighbours_test_ztf.csv")
    gs = fig.add_gridspec(4, 2, left=.071, right=.988, top=.945, bottom=.318, hspace=.36, wspace=.12)
    gt = fig.add_gridspec(1, 2, left=.071, right=.988, top=.248, bottom=.083, wspace=.12, width_ratios=[11, 16]); names = {}
    for k, s in enumerate(st.itertuples()):
        ax = fig.add_subplot(gs[k // 2, k % 2]); n = s.no; lo, hi = RANGE[n]; ax.axhline(100, color=RULE, lw=.7, zorder=1)
        for w in ev[ev.no == n].after:
            a, b = map(float, w.split("-")); ax.axvspan(year(a), year(b), color=BAND, lw=0, zorder=0)
        for band, c, m, lab in (("g", ZG, "s", "ZTF, green"), ("r", ZR, "o", "ZTF, red")):
            z = zt[(zt.no == n) & (zt.band == band)]; q = (100 * z.light_share).between(lo, hi)
            ax.plot(year(z.mjd_utc[q]), 100 * z.light_share[q], m, ms=1.1, mew=0, color=c, alpha=.22, zorder=2, rasterized=True)
            t, y, e = means(z.mjd_utc.values, 100 * z.light_share.values, 100 * z.err.values, 60 if n == 4 else 30); q = (e < (9 if n == 4 else 2.2)) & (y > lo) & (y < hi)
            ax.errorbar(year(t[q]), y[q], e[q], fmt=m, ms=2.9, mew=.35, mec="white", color=c, ecolor=c, elinewidth=.6, zorder=3, label=lab)
        d = de[(de.no == n) & de.band.isin(["g", "r", "i"])]
        if len(d):
            ax.errorbar(year(d.mjd_utc), 100 * d.light_share, 100 * d.err, fmt="D", ms=2.7, mew=0, color=DECAM, elinewidth=.6, zorder=4, label="DECam (g, r, i)")
            for r in d[d.light_share < .952].itertuples():
                ax.annotate(r.band, (year(r.mjd_utc), 100 * r.light_share), xytext=(-4, -1), textcoords="offset points", fontsize=7, color=DECAM, va="center", ha="right")
        g = ga[(ga.no == n) & (ga.used == 1)]; q = (100 * g.g_light_share).between(lo, hi)
        ax.errorbar(year(g.mjd_tdb[q]), 100 * g.g_light_share[q], 100 * g.g_err[q], fmt="^", ms=2.7, mew=0, color=GAIA, ecolor=GAIA, elinewidth=.45, alpha=.8, zorder=5, label="Gaia DR4, single visits")
        for a, b in sorted(set(ev[(ev.no == n) & (ev.counted == "yes") & ev.fell_from_mjd.notna()][["fell_from_mjd", "fell_to_mjd"]].itertuples(index=False, name=None))):
            if b - a <= 30:  # day known to about two weeks
                x = (a + b) / 2; ax.annotate("", (year(x), hi - .24 * (hi - lo)), xytext=(year(x), hi), arrowprops=dict(arrowstyle="-|>", color=FIND, lw=.9, mutation_scale=6, shrinkA=0, shrinkB=0), zorder=6)
            else:  # hidden in a gap or range
                ax.plot(year([a, b]), [hi - .035 * (hi - lo)] * 2, color=FIND, lw=2.6, solid_capstyle="butt", zorder=6)
        ax.set_xlim(2013.6 if n == 3 else 2014.4, 2026.0); ax.set_ylim(lo, hi); ax.set_xticks(range(2015, 2027)); ax.set_xticklabels([str(y) if y % 2 else "" for y in range(2015, 2027)])
        step = 10 if n == 4 else 5; ax.set_yticks(np.arange(np.ceil(lo / step) * step, hi, step)); head(ax, str(n), s.figure_title, 10)
        if k % 2 == 0:
            ax.set_ylabel("Normal light (%)")
        for h, lab in zip(*ax.get_legend_handles_labels()):
            names.setdefault(lab, h)
    order = [x for x in ("Gaia DR4, single visits", "ZTF, green", "ZTF, red", "DECam (g, r, i)") if x in names]
    names["fall, day known"] = plt.Line2D([], [], color=FIND, marker=r"$\downarrow$", ls="", ms=7, mew=0); names["fall in this gap"] = plt.Line2D([], [], color=FIND, lw=2.6, solid_capstyle="butt"); order += ["fall, day known", "fall in this gap"]
    fig.legend([names[x] for x in order], order, loc="upper left", bbox_to_anchor=(.064, .996), ncols=6, frameon=False, fontsize=8, handletextpad=.3, columnspacing=1.1, handlelength=1.1)
    rng = np.random.default_rng(1); share = lambda v: 100 * (10 ** (-.4 * v) - 1)
    tests = (("Gaia", tg, "Test 1", "Gaia: other white dwarfs, same weeks", 2.2, .24, (-20.5, 11)), ("ZTF", tz, "Test 2", "ZTF: up to 12 other stars in the same pictures", 3.4, .2, (-24, 14.5)))
    for i, (survey, table, tag, text, size, wide, lim) in enumerate(tests):
        ax = fig.add_subplot(gt[i]); ax.axhline(0, color=RULE, lw=.7, zorder=0); lab = []
        for v in ev[ev.survey == survey].itertuples():
            q = table[(table.no == v.no) & (table.event == v.event)]; o, s = q[q.which != "the star"], q[q.which == "the star"]
            if not len(o):
                continue  # star 2 has no comparison stars in the ZTF table
            s = s.iloc[0]; x = len(lab); lab.append(f"{v.no}\n\u2019{str(v.year)[2:]}")
            y, y0, e0 = (100 * o.change_of_light, 100 * s.change_of_light, 100 * s.err) if survey == "Gaia" else (share(o.fainter_by_mag), share(s.fainter_by_mag), 92.1 * s.err * 10 ** (-.4 * s.fainter_by_mag))
            ax.plot(x + rng.uniform(-wide, wide, len(o)), y, ".", ms=size, mew=0, color=DOT, rasterized=True, label="other stars" if x == 0 else None)
            yes = v.counted == "yes"; ax.errorbar(x, y0, e0, fmt="D", ms=4.2 if yes else 3.8, mew=0 if yes else .9, mec=FIND, mfc=FIND if yes else "white", color=FIND, elinewidth=.8, label="the star" if x == 0 else None, zorder=4)
        ax.set_xlim(-.55, len(lab) - .45); ax.set_xticks(range(len(lab))); ax.set_xticklabels(lab); ax.set_ylim(*lim); ax.set_yticks([-20, -10, 0, 10]); ax.set_xlabel("Star and year", labelpad=1); ax._cv_zoom = i == 0  # some of the other white dwarfs in test 1 rose by more than 11% and lie outside the panel
        ax.legend(loc="lower left", bbox_to_anchor=PLACE[i], ncols=2, frameon=False, fontsize=8, handletextpad=.2, columnspacing=1., borderaxespad=0); head(ax, tag, text, 34)
        if i == 0:
            ax.set_ylabel("Change of light (%)")
    fig.text(.071, .012, CREDIT, fontsize=7, color=MUTED)


def spectra(fig):
    sp, li = pd.read_csv(HERE / "sdss_spectra_parts.csv"), pd.read_csv(HERE / "sdss_line_strengths.csv")
    gs = fig.add_gridspec(1, 2, left=.071, right=.988, top=.90, bottom=.225, wspace=.17, width_ratios=[1.25, 1]); ax = fig.add_subplot(gs[0])
    rows = [("star 5", "Star 5", FIND, 1.0), ("star 8", "Star 8", FIND, .55), ("hydrogen white dwarfs, 45,000 to 78,000 K", "Hydrogen white dwarfs,\n45,000 to 78,000 K", INK, .10),
            ("hydrogen white dwarfs, 15,700 to 17,200 K", "Hydrogen white dwarfs,\n15,700 to 17,200 K", INK, -.42)]
    for name, label, c, up in rows:
        q = sp[sp.spectrum == name]
        for _, p in q.groupby("part"):
            ax.plot(p.wavelength_A_vacuum, p.light_against_neighbourhood + up, color=c, lw=.9)
        ax.annotate(label, (4603, 1.0 + up), fontsize=8, color=c, ha="center", va="center", linespacing=1.15)
    for x, t in ((4102.9, "Hδ"), (4341.7, "Hγ"), (4862.7, "Hβ")):
        ax.axvline(x, color=RULE, lw=.7, zorder=0); ax.annotate(t, (x, 1), xycoords=("data", "axes fraction"), xytext=(2, -1), textcoords="offset points", fontsize=8, va="top", color=MUTED)
    ax.set_xlim(4020, 4960); ax.set_ylim(-.05, 2.42); ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.set_xlabel("Wavelength (ångström, vacuum)"); ax.set_ylabel("Light (shifted)")
    head(ax, "a", "Public SDSS-V spectra around three hydrogen lines", 10)
    ax = fig.add_subplot(gs[1]); h, e = li[li.kind == "hydrogen white dwarf"], li[li.kind == "helium white dwarf"]; ax.set_xscale("log")
    ax.errorbar(h.teff_catalogue_K / 1000, h.three_hydrogen_lines_A, h.three_hydrogen_lines_err, h.teff_err_K / 1000, fmt="o", ms=3.4, mew=0, color=MUTED, ecolor=DOT, elinewidth=.5, label="hydrogen white dwarfs")
    ax.errorbar(e.teff_catalogue_K / 1000, e.three_hydrogen_lines_A, None, e.teff_err_K / 1000, fmt="o", ms=4, mfc="white", mec=MUTED, mew=.8, ecolor=DOT, elinewidth=.5, label="helium white dwarfs")
    for n in ("star 5", "star 8"):
        r = li[li.kind == n].iloc[0]; y = r.three_hydrogen_lines_A
        ax.errorbar(r.teff_catalogue_K / 1000, y, r.three_hydrogen_lines_err, r.teff_err_K / 1000, fmt="D", ms=4.6, mew=0, color=FIND, elinewidth=.8, zorder=5)
        ax.errorbar(r.teff_second_catalogue_K / 1000, y, None, r.teff_second_err_K / 1000, fmt="D", ms=4.2, mfc="white", mec=FIND, mew=.9, color=FIND, elinewidth=.8, zorder=5)
        ax.annotate("S" + n[1:], (np.sqrt(r.teff_catalogue_K * r.teff_second_catalogue_K) / 1000, y), xytext=(0, 4), textcoords="offset points", fontsize=8, color=FIND, va="bottom", ha="center")
    ax.set_xlim(10, 135); ax.set_ylim(-12, 50); ax.set_xticks([10, 20, 40, 80]); ax.set_xticklabels(["10", "20", "40", "80"]); ax.minorticks_off()
    ax.set_xlabel("Published temperature (1,000 K)"); ax.set_ylabel("Strength of the three lines (Å)"); ax.legend(loc="upper right", frameon=False, fontsize=8, handletextpad=.2, borderaxespad=0)
    head(ax, "b", "Strength of these lines against temperature", 10); fig.text(.071, .035, CREDIT, fontsize=7, color=MUTED)


STYLE = {"font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.linewidth": .6, "xtick.major.width": .6, "ytick.major.width": .6, "axes.spines.top": False, "axes.spines.right": False,
         "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": INK, "ytick.labelcolor": INK}
SIZE = {"figure1": (183 / 25.4, 236 / 25.4), "figure2": (183 / 25.4, 80 / 25.4)}

if __name__ == "__main__":
    plt.rcParams.update(STYLE)
    for name, draw in (("figure1", curves), ("figure2", spectra)):
        F = plt.figure(figsize=SIZE[name]); draw(F); F.savefig(HERE / f"{name}.png", dpi=300); plt.close(F); print(f"{name}.png")
