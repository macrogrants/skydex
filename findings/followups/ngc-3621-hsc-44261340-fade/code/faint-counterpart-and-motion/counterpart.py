"""Figures prepared from the reduction outputs in the working directory."""

from register import *
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FixedFormatter


ink = "#122943"
teal = "#00776e"
secondary = "#496479"
blue = "#396bba"
rust = "#bc472b"
gold = "#ffc048"
paper = "#f7f9fc"
cmap = LinearSegmentedColormap.from_list(
    "night", ["#071326", "#10273e", "#285171", "#5895a7", "#9dd4d2", "#f8fafb"]
)


def lab(fig, x, y, s, size=11, c=ink, bold=False, **kw):
    fig.text(
        x,
        y,
        s,
        fontsize=size,
        color=c,
        weight="bold" if bold else "normal",
        va="center",
        **kw,
    )


def panel(ax, z, gmax, scale, unit=0.25):
    ax.imshow(
        np.arcsinh(z[:, ::-1] / scale),
        origin="lower",
        cmap=cmap,
        extent=[-gmax, gmax, -gmax, gmax],
        vmin=-0.55,
        vmax=3.15,
        interpolation="bilinear",
    )
    ax.set_axis_off()
    for s in [-1, 1]:
        t = np.array([0.15, 0.26]) * s * gmax
        ax.plot(t, [0, 0], lw=1.6, c=gold)
        ax.plot([0, 0], t, lw=1.6, c=gold)
    a = -0.87 * gmax
    ax.plot([a, a + unit], [a, a], color="white", lw=2)
    ax.text(a, a + 0.084 * gmax, f"{unit:g}″", color="white", size=9)


def sources():
    fig = plt.figure(figsize=(12, 9), facecolor=paper)
    lab(fig, 0.045, 0.945, "What remains at the original position?", 22, ink, True)
    lab(
        fig,
        0.045,
        0.894,
        "HSC 44261340    /    NGC 3621      •      Gold ticks mark the 2003 position. North is up and east is left.",
        12,
        secondary,
    )
    a = np.load("central_long.npz")["group"]
    ks = np.load("ks02.npz")
    early = np.load("deep_I03.npy")[463:498, 463:498]
    panels = [
        ("Hubble   /   2003", early - np.median(early), 0.70, 0.025, 0.25),
        ("Hubble   /   2023 visit 1", a[0], 0.71, 0.007, 0.25),
        ("Hubble   /   2023 visit 2", a[1], 0.71, 0.007, 0.25),
    ]
    for j, (title, z, gmax, scale, u) in enumerate(panels):
        x = 0.045 + j * 0.225
        lab(fig, x, 0.837, title, 11, ink, True)
        panel(fig.add_axes([x, 0.539, 0.211, 0.2813]), z, gmax, scale, u)
    lab(fig, 0.738, 0.783, "A faint peak persists", 14, teal, True)
    lab(
        fig,
        0.738,
        0.658,
        "Both long exposures show a\nsmall peak near the old position.\nAperture measurements recover\nabout 3% of the original light.\nThe 2023 views filter out broad\nbackground structure and use\na brighter display scale.",
        11,
        linespacing=1.46,
    )
    lab(fig, 0.045, 0.482, "SOFI   /   2002 minus 2013", 11, ink, True)
    panel(
        fig.add_axes([0.045, 0.181, 0.211, 0.2813]),
        (ks["z"] - ks["pred13"])[174:225, 174:225],
        2.55,
        0.048,
        1.0,
    )
    for j, (b, offs, sca) in enumerate(
        [(770, [-0.06728, -0.00725], 0.075), (2100, [-0.07121, -0.01143], 0.062)]
    ):
        f = folder(f"jw*_f{b}w*fits")[0]
        h = fits.open(f)
        w = WCS(h[1].header).celestial
        d, o = cut(h[1].data, topix(w)[0], 50)
        d *= h[1].header["PIXAR_SR"] * 1e12
        g = grid(85, 0.03)
        z = sample(d, topix(w, g.reshape(-1, 2) + offs).reshape(g.shape) - o)
        ax = fig.add_axes([0.270 + j * 0.225, 0.181, 0.211, 0.2813])
        panel(ax, z - np.median(z), 2.565, sca, 1.0)
        ax.scatter(0.0643, 0.2774, marker="x", s=42, lw=1.6, color="#fa657b")
        lab(
            fig,
            0.270 + j * 0.225,
            0.482,
            "Webb   /   " + ("7.7" if j == 0 else "21") + " μm, 2024",
            11,
            ink,
            True,
        )
    lab(fig, 0.738, 0.425, "Infrared evidence", 14, teal, True)
    lab(
        fig,
        0.738,
        0.305,
        "A compact source was brighter\nin 2002 than in 2013 at 2.2 μm.\nAt 7.7 μm, Webb favors the old\nposition over the northern star\nmarked by the pink cross. The\n21 μm image blends a wider\nregion of the galaxy.",
        11,
        linespacing=1.46,
    )
    lab(
        fig,
        0.045,
        0.11,
        "Top row spans about 1.4″ per panel. Bottom row spans 5.1″. Intensity scales vary across instruments and epochs.",
        10,
        secondary,
    )
    lab(
        fig,
        0.045,
        0.072,
        "Archival images from Hubble ACS, ESO NTT/SOFI and VLT/ISAAC, and JWST MIRI. All measurements use the original FITS data.",
        10,
        secondary,
    )
    fig.savefig("counterpart.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    sources()
