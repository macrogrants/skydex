"""Create the light-curve atlas and reusable native-cadence data for the shortlist."""

import sys

import h5py
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator

from binning import hours, mjd, out, root
from refit import getmodel

ink = "#142f46"
teal = "#00756e"
red = "#c04822"
pale = "#9faebf"
muted = "#4a6379"
plt.rcParams.update(
    {
        "font.size": 11,
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": muted,
        "ytick.color": muted,
        "pdf.fonttype": 42,
    }
)
table = pd.read_csv(out / "shortlist.csv").set_index("label")
show_radii = "--radii" in sys.argv
if show_radii:
    sizes = pd.read_csv(out / "transit_radii.csv").set_index("label")
    assert sizes.index.equals(table.index)
d = np.load(out / "difference.npz")
images = {(int(l), str(k)): im for l, k, im in zip(d["label"], d["kind"], d["images"])}
raw = h5py.File(root / "lmc.h5")
g = h5py.File(root / "screen.h5")
b = h5py.File(out / "roman_f146_30min.h5")


def values(l):
    q = table.loc[l]
    times = [q.t1] if np.isnan(q.t2) else [q.t1, q.t2]
    p = [q.offset, q.trend / 20, q.amplitude, q.duration, q.ingress_frac, *times]
    return q, p


def page(ids, title, tag):
    n = len(ids)
    fig = plt.figure(figsize=(12.1, 2.12 * n + 1.95))
    a = fig.add_gridspec(
        n,
        2,
        width_ratios=[5.65, 1],
        left=0.078,
        right=0.975,
        top=1 - 1.42 / (2.12 * n + 1.95),
        bottom=(0.87 if show_radii else 0.70) / (2.12 * n + 1.95),
        wspace=0.06,
        hspace=0.5,
    )
    fig.text(0.039, 1 - 0.43 / (2.12 * n + 1.95), title, fontsize=19, fontweight="bold")
    fig.text(0.04, 1 - 0.75 / (2.12 * n + 1.95), tag, fontsize=11, color=muted)
    handles = [
        Line2D(
            [],
            [],
            marker="o",
            color=pale,
            ls="none",
            ms=4,
            label="Individual exposures",
        ),
        Line2D([], [], marker="o", color=teal, ls="none", ms=6, label="30-minute bins"),
        Line2D([], [], color=red, lw=2, label="Trapezoid fit"),
    ]
    fig.legend(
        handles=handles,
        frameon=False,
        loc="center left",
        bbox_to_anchor=(0.065, 1 - 1.03 / (2.12 * n + 1.95)),
        ncol=3,
        fontsize=10,
    )
    fig.text(
        0.904,
        1 - 1.08 / (2.12 * n + 1.95),
        "Missing light",
        ha="center",
        weight="bold",
        size=11,
    )
    for j, label in enumerate(ids):
        ax = fig.add_subplot(a[j, 0])
        px = fig.add_subplot(a[j, 1])
        q, p = values(label)
        i = int(q.row)
        scale = q.baseline * (1 + q.offset)
        y = 100 * (g["flux"][i] / scale - 1)
        ax.scatter(hours, y, s=7, alpha=0.6, linewidths=0, color=pale, rasterized=True)
        x = np.linspace(0, hours[-1], 1300)
        ax.plot(
            x, 100 * (getmodel(x, p) - q.offset) / (1 + q.offset), color=red, lw=2.1
        )
        ax.scatter(
            b["clean/hours"][i],
            100 * (b["clean/flux"][i] / scale - 1),
            s=24,
            ec="white",
            lw=0.55,
            c=teal,
            zorder=5,
        )
        ax.set_xlim(-0.25, 21.47)
        ax.set_xticks(np.arange(0, 22, 3))
        ax.set_facecolor("#f5f8fb")
        ax.grid(axis="x", color="#dfebf3", lw=0.7)
        ax.axhline(0, color="#c5d3dd", lw=0.8, zorder=-1)
        ax.yaxis.set_major_locator(MaxNLocator(4, steps=[1, 2, 2.5, 5, 10]))
        ax.tick_params(length=0, pad=4)
        if j != n - 1:
            ax.tick_params(labelbottom=False)
        for z in ax.spines.values():
            z.set_visible(False)
        if j == n - 1:
            ax.set_xlabel("Hours since the first exposure", labelpad=7)
        name = "L4  " + str(label)
        if np.isfinite(q.t2):
            name += f"    •    {q.t2 - q.t1:.2f} h apart"
        if show_radii:
            r = sizes.loc[label]
            name = f"L4 {label}   /   F146 {r.F146_AB:.2f} AB"
            if q.kind == "pair":
                name += f"   /   Δt {q.t2 - q.t1:.2f} h"
            duration = f"{q.duration:.2f} h"
            right = (
                f"{100 * q.depth:.2f}%   •   {duration}    |    Star {r.Rstar_MS_Rsun:.2f} "
                + r"$R_{\odot}$"
                + f"    Companion {r.Rocc_MS_Rjup:.2f} "
                + r"$R_{\rm J}$"
            )
        else:
            right = f"{100 * q.depth:.2f}% depth    /    {q.duration:.2f} h duration"
        left_title = ax.set_title(name, loc="left", fontsize=12.4, pad=6, weight="bold")
        right_title = ax.set_title(
            right,
            loc="right",
            pad=6,
            color=teal,
            fontsize=11,
        )
        if show_radii:
            renderer = fig.canvas.get_renderer()
            assert (
                right_title.get_window_extent(renderer).x0
                - left_title.get_window_extent(renderer).x1
                > 10
            ), label
        if (label, q.kind) in images:
            im = images[(label, q.kind)]
            vm = np.nanmax(abs(im))
            px.imshow(
                im,
                cmap="RdBu_r",
                vmin=-vm,
                vmax=vm,
                origin="lower",
                interpolation="nearest",
            )
            px.scatter([3], [3], marker="+", s=100, lw=1.35, c=ink)
            px.set_title(f"Offset  {q.px_offset:.2f} px", size=10, color=muted, pad=7)
        px.set_axis_off()
    fig.text(
        0.019,
        0.465,
        "Relative flux (%)",
        ha="center",
        va="center",
        rotation=90,
        size=12,
    )
    if show_radii:
        fig.text(
            0.04,
            0.12 / (2.12 * n + 1.95),
            "Radii assume a single main-sequence star at 49.59 kpc, zero extinction and a dark companion. Red pixels show lost light.",
            size=10,
            color=muted,
        )
    return fig


ids = [20404, 21931, 43223, 70273]
fig = page(
    ids,
    "Roman transit candidates   /   Brightness and estimated radii"
    if show_radii
    else "Three single dips and a possible repeat",
    "First-exposure catalog magnitudes   /   Fitted depth and duration   /   L4 70273 is flagged as extended."
    if show_radii
    else "Roman WFI01  /  F146     •     The cross marks the target. Red shows where light was lost. L4 70273 is flagged as extended.",
)
fig.savefig(out / ("highlights_radii.png" if show_radii else "highlights.png"), dpi=165)
plt.close(fig)
with PdfPages(out / ("atlas_radii.pdf" if show_radii else "atlas.pdf")) as pdf:
    for kind in ["single", "pair"]:
        ids = table[table.kind == kind].index.tolist()
        for i in range(0, len(ids), 5):
            title = "Single dips" if kind == "single" else "Paired dips"
            fig = page(
                ids[i : i + 5],
                title + " in the Roman LMC field",
                "F146 magnitudes from the first exposure. Panel headers give fitted depth, duration and estimated radii."
                if show_radii
                else "F146    /    Candidate light curves     •     Red pixels show lost light. The cross marks the target. Each cutout has its own scale.",
            )
            pdf.savefig(fig, dpi=170)
            plt.close(fig)
if show_radii:
    raw.close()
    g.close()
    b.close()
    sys.exit(0)
csv = []
for l in table.index:
    q, p = values(l)
    i = int(q.row)
    csv.append(
        pd.DataFrame(
            {
                "label": l,
                "mjd_utc": mjd,
                "hours": hours,
                "raw": raw["phot/flux"][i],
                "raw_err": raw["phot/err"][i],
                "clean": g["flux"][i],
                "sigma": g["sigma"][i],
                "model_dn_s": q.baseline * (1 + getmodel(hours, p)),
            }
        )
    )
pd.concat(csv).to_csv(
    out / "shortlist_lightcurves.csv", index=False, float_format="%.13g"
)
raw.close()
g.close()
b.close()
