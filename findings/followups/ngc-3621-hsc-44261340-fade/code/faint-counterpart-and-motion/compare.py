"""Registered Hubble views of the target and a control whose peak shifted."""

from motion import *
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D


def stack(frames, center):
    offset = grid(90, 0.0075) + center
    images = []
    for d, o, w, loc, A, factor in frames:
        pix = topix(w, offset.reshape(-1, 2) @ A[:2] + A[2]).reshape(offset.shape) - o
        vals = sample(np.nan_to_num(d, nan=np.nanmedian(d)), pix, order=1)
        vals[sample(np.isfinite(d).astype(float), pix, order=1) < 0.8] = np.nan
        images.append(vals * factor)
    a = np.nanmedian(images, axis=0)
    return np.nan_to_num(a - np.nanmedian(a), nan=0)[:, ::-1]


fig = plt.figure(figsize=(10, 7.6), facecolor="#f8fafc")
navy = "#11263a"
accent = "#116d71"
gold = "#ffba37"
cm = LinearSegmentedColormap.from_list(
    "stars", ["#061321", "#1a2e45", "#457087", "#94bace", "#effaff", "#ffffff"]
)


def label(x, y, txt, fs=11, w="normal", color=navy, **kw):
    fig.text(x, y, txt, fontsize=fs, color=color, weight=w, va="center", **kw)


label(0.043, 0.94, "Did the star fade or move?", 21, "bold")
label(
    0.043,
    0.888,
    "Hubble  /  ACS F814W     •     Gold marks the 2003 position in both epochs.",
    12,
)
for x, y in zip([0.183, 0.48], ["2003", "2023"]):
    label(x, 0.824, y, 13, "bold", ha="center")
for j, idx in enumerate([26, 3]):
    center = df.loc[idx, ["x", "y"]].values
    base = 0.482 if j == 0 else 0.135
    for i, frames in enumerate([early, late]):
        z = stack(frames, center)
        ax = fig.add_axes([0.043 + 0.297 * i, base, 0.28, 0.323])
        ax.imshow(
            np.arcsinh(z / 0.032),
            vmin=-0.2,
            vmax=np.arcsinh(2.7 / 0.032),
            origin="lower",
            cmap=cm,
            extent=[-0.679, 0.679, -0.679, 0.679],
            aspect="equal",
        )
        ax.set_xlim(-0.679, 0.679)
        ax.set_ylim(-0.596, 0.596)
        ax.set_axis_off()
        for sign in [1, -1]:
            ticks = np.array([0.12, 0.19]) * sign
            ax.plot([0, 0], ticks, c=gold, lw=1.5)
            ax.plot(ticks, [0, 0], c=gold, lw=1.5)
        if i == 0:
            ax.plot([-0.6, -0.35], [-0.51, -0.51], lw=2, color="white")
            ax.text(-0.475, -0.45, "0.25″", color="white", ha="center", fontsize=9)
    x = 0.659
    if j == 0:
        label(x, base + 0.261, "HSC 44261340", 15, "bold")
        label(x, base + 0.198, "3.1% of original flux", 14, "bold", accent)
        label(
            x,
            base + 0.091,
            "No peak within 3″ reached half\nthe original brightness. The star\njust above the mark was already\nvisible in 2003.",
            11,
            linespacing=1.5,
        )
    else:
        label(x, base + 0.261, "Nearby comparison star", 14, "bold")
        label(x, base + 0.198, "3.5% at its old position", 13, "bold", accent)
        label(
            x,
            base + 0.094,
            "The bright peak shifted by 0.22″.\nCentering the aperture on that\npeak recovers 96% of the original\nflux, consistent with motion.",
            11,
            linespacing=1.5,
        )
label(
    0.043,
    0.081,
    "North is up. East is left. All panels use the same intensity scale and show only the central 1.36″ × 1.19″.",
    10,
)
label(
    0.043,
    0.045,
    "Median of four aligned exposures per epoch. Aperture measurements use the original detector pixels.",
    10,
)
fig.savefig("motion.png", dpi=170)
