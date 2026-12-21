from ks import *
from sed import bb, solve
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import brentq
from matplotlib.ticker import ScalarFormatter

mpl.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 11,
        "text.color": "#162943",
        "axes.labelcolor": "#223b56",
        "axes.titlecolor": "#162943",
        "xtick.color": "#46627b",
        "ytick.color": "#46627b",
    }
)


def frame(
    ax, a, s, half, lo, hi, title, bar, cm="gray", blur=0, span=0.11, offset=(0, 0)
):
    a = a[:, ::-1]
    if blur:
        a = gf(a, blur)
    L = len(a) * s / 2
    ax.imshow(
        a,
        origin="lower",
        cmap=cm,
        extent=[-L, L, -L, L],
        vmin=lo,
        vmax=hi,
        interpolation="bilinear",
    )
    ax.axis("off")
    ax.set_title(title, fontsize=11, pad=8, loc="left", weight="bold")
    for j in [-1, 1]:
        ax.plot(
            -offset[0] + j * half * np.array([span, span + 0.125]),
            [offset[1], offset[1]],
            color="#ffbb4c",
            lw=1.7,
        )
    ax.plot([-0.92 * half, -0.92 * half + bar], [-0.91 * half] * 2, color="white", lw=2)
    ax.text(
        -0.92 * half, -0.84 * half, f"{bar}″", fontsize=9, color="white", weight="bold"
    )
    ax.set(xlim=(-half, half), ylim=(-half, half))


def images():
    fig, ax = plt.subplots(2, 4, figsize=(13.7, 8))
    fig.subplots_adjust(
        left=0.025, bottom=0.138, right=0.975, top=0.811, hspace=0.27, wspace=0.045
    )
    fig.text(
        0.053,
        0.938,
        "NGC 3621    /    HSC 44261340",
        color="#13776f",
        fontsize=12,
        weight="bold",
    )
    fig.text(
        0.053,
        0.882,
        "The optical and near-infrared source faded",
        fontsize=22,
        weight="bold",
    )
    for j, pat in enumerate(["j8d*flc.npy", "jez*flc.npy"]):
        d = np.median([np.load(f) for f in folder(pat)], axis=0)
        frame(
            ax[0, j],
            d,
            0.024,
            1.35,
            -0.025,
            0.39,
            "Hubble  ·  F814W  ·  " + ["2003", "2023"][j],
            0.5,
            blur=0.65,
            span=0.14,
        )
    for j, date in enumerate(["2004-01-13", "2013-01-02"]):
        d = img(folder("stack_" + date + "_Ks_1*.npz")[0])
        d -= gf(np.nan_to_num(d), 10)
        frame(
            ax[0, j + 2],
            d,
            0.12,
            2.85,
            -1.0,
            6.7,
            "VLT  ·  Kₛ  ·  " + date[:4],
            1,
            blur=0.5,
            span=0.16,
        )
    for j, band in enumerate([1, 2]):
        a = np.load("irac" + str(band) + ".npz")["diff"][:2].mean(axis=0)
        a -= np.median(a[80:111, 80:111])
        frame(
            ax[1, j],
            a,
            0.6,
            9.0,
            -0.46,
            0.72,
            "Spitzer  ·  " + ["3.6", "4.5"][j] + " μm difference",
            3,
            cm="gray",
            span=0.18,
        )
    for j, band in enumerate([770, 2100]):
        a = np.load("miri" + str(band) + ".npy")
        frame(
            ax[1, j + 2],
            a,
            0.055,
            2.85,
            *[(1.65, 2.49), (69.32, 69.96)][j],
            "Webb  ·  F" + str(band) + "W  ·  2024",
            1,
            blur=[0.45, 1.25][j],
            span=0.21,
            offset=[(-0.072, -0.025), (-0.064, -0.02)][j],
        )
    fig.text(
        0.053,
        0.085,
        "Gold marks bracket the target. North is up and east is left. Each Hubble and VLT pair shares a display scale. The two Webb bands have separate scales.",
        fontsize=10,
    )
    fig.text(
        0.053,
        0.055,
        "Spitzer shows the mean of two 2004 visits minus the 2014–2019 median. A bright spot means the field was brighter in 2004.",
        fontsize=10,
    )
    fig.text(
        0.053,
        0.022,
        "NASA / ESA HST ACS    •    ESO VLT ISAAC    •    NASA Spitzer IRAC    •    NASA / ESA / CSA JWST MIRI     |     Independent archival measurements, 18 December 2026",
        fontsize=8.6,
        color="#49647b",
    )
    fig.savefig("images.png", dpi=175)


def sed():
    fig = plt.figure(figsize=(10.8, 6.35))
    ax = fig.add_axes([0.10, 0.216, 0.855, 0.60])
    fig.text(
        0.065,
        0.91,
        "Two Webb measurements allow different total luminosities",
        fontsize=18,
        weight="bold",
    )
    fig.text(
        0.065,
        0.85,
        "Illustrative blackbodies at 6.64 Mpc, using the reported fluxes at the nominal filter wavelengths",
        fontsize=11,
        color="#46627b",
    )
    t, l, _ = solve(8.2, 24.2)

    def rest(l):
        return solve(*(np.array([8.2, 24.2]) - bb([7.7, 21.0], 60, l)))

    lc = brentq(lambda lum: lum + rest(lum)[1] - 39000, 0, 39000)
    tw, lw, _ = rest(lc)
    wave = np.geomspace(3.4, 180, 900)

    def power(w, f):
        return (
            4
            * np.pi
            * (6.64e6 * 3.0856775815e16) ** 2
            * 2.99792458e14
            / np.array(w)
            * np.array(f)
            * 1e-32
            / 3.828e26
        )

    ax.set(xscale="log", yscale="log", xlim=(3.5, 175), ylim=(92, 67000))
    ax.set_xticks(
        [4, 7.7, 12, 21, 40, 70, 100, 160],
        ["4", "7.7", "12", "21", "40", "70", "100", "160"],
    )
    ax.set_yticks([100, 1000, 10000, 50000], ["100", "1,000", "10,000", "50,000"])
    ax.tick_params(which="minor", length=0)
    ax.grid(axis="y", lw=0.6, alpha=0.27)
    ax.axvspan(21, 175, facecolor="#f0f4f7", zorder=-1)
    ax.plot(
        wave,
        power(wave, bb(wave, t, l)),
        color="#087671",
        lw=2.5,
        label="297 K   ·   9,855 L☉",
    )
    ax.plot(
        wave,
        power(wave, bb(wave, tw, lw) + bb(wave, 60, lc)),
        color="#bd5528",
        lw=2.5,
        ls="--",
        label="314 K + 60 K   ·   39,000 L☉",
    )
    ax.errorbar(
        [7.7, 21],
        power([7.7, 21], [8.2, 24.2]),
        yerr=power([7.7, 21], [1.5, 3.3]),
        color="#162943",
        fmt="o",
        elinewidth=2,
        ms=6,
        capsize=4,
        label="Webb data in the follow-up",
    )
    ax.set_xlabel("Wavelength (μm)")
    ax.set_ylabel("Power per log wavelength interval (L☉)")
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(0.10, 0.002),
        frameon=False,
        fontsize=10,
        handlelength=3,
    )
    ax.text(
        65,
        3900,
        "Beyond the last\nmeasurement",
        ha="center",
        va="center",
        color="#46627b",
        fontsize=10,
    )
    fig.text(
        0.065,
        0.075,
        "Both curves pass through the same two points. The second illustrates how much light could lie beyond 21 μm.",
        fontsize=10,
    )
    fig.text(
        0.065,
        0.039,
        "A new shell that cold would require a large radius and a separate test of the expansion speed and dust mass.",
        fontsize=10,
    )
    fig.savefig("models.png", dpi=160)


if __name__ == "__main__":
    images()
    sed()
