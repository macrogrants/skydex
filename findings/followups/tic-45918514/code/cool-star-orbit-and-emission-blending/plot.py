"""Replot the RV solution, photometric phase and the moving-absorption control."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from physics import *
from phot import gaia, basis, regress, qt, qy
import phot
from scipy.ndimage import gaussian_filter1d

navy = "#173555"
blue = "#1469ae"
orange = "#c75327"
teal = "#008571"
grey = "#626e7d"
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#9aaaba",
        "axes.labelcolor": navy,
        "axes.titlecolor": navy,
        "text.color": navy,
        "xtick.color": navy,
        "ytick.color": navy,
        "legend.frameon": False,
        "legend.fontsize": 9,
    }
)


def page(title, sub):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.subplots_adjust(
        top=0.819, bottom=0.09, left=0.081, right=0.969, hspace=0.43, wspace=0.23
    )
    fig.text(0.05, 0.93, title, weight="bold", fontsize=18)
    fig.text(0.05, 0.88, sub, fontsize=11, color=grey)
    for ax in axes.flat:
        ax.grid(axis="y", alpha=0.17)
        ax.set_axisbelow(True)
    return fig, axes.flat


def save(fig, name):
    fig.savefig(name + ".webp", dpi=143, pil_kwargs={"quality": 81})
    plt.close(fig)


F = np.linspace(0, 1, 501)
T = F * b[2] + b[3]


def plot_orbit():
    fig, (a, c, d, e) = page(
        "CD−40 5673    /    A 31.109-day orbit in the cool absorption lines",
        "TIC 45918514     •     64 Gaia DR4 spectra     •     Phase zero at the downward crossing of the systemic velocity",
    )
    flags = (
        pd.read_csv("PARAMETERS_RVS_SINGLE.csv")
        .sort_values("obs_time_rv")
        .emission_lines.to_numpy()
    )
    a.axhline(b[0], color=grey, ls=":", lw=1)
    a.plot(F, model(b, T), color=navy, lw=1.6)
    for k, color, label in [
        (flags, orange, "Emission flagged"),
        (~flags, blue, "Other spectra"),
    ]:
        a.scatter(
            ph[k],
            z["rv"][k],
            color=color,
            s=27,
            edgecolor="white",
            linewidth=0.5,
            label=label,
            zorder=3,
        )
    a.set(
        title="A   Velocities measured outside the Ca II triplet",
        xlabel="Orbital phase",
        ylabel="Barycentric RV (km/s)",
        xlim=(0, 1),
        ylim=(-109, 108),
    )
    a.legend(ncol=2, loc="upper left")
    v = z["v"]
    cc = z["cc"]
    # Sort by observed phase without interpolating over empty phases
    ii = np.argsort(ph)
    c.imshow(
        cc[ii],
        aspect="auto",
        cmap="magma",
        extent=(v[0], v[-1], 64, 0),
        vmin=-0.12,
        vmax=0.55,
    )
    c.grid(False)
    c.plot(rv[ii], np.arange(64) + 0.5, color="white", lw=0.9, ls="--")
    c.set(
        title="B   Correlation with a cool-star template",
        xlabel="Trial RV (km/s)",
        ylabel="Spectrum, ordered by phase",
        xlim=(-170, 150),
    )
    for k, color, tag in [
        (rv < -55, blue, "Approaching"),
        (rv > 35, orange, "Receding"),
    ]:
        m = (lam > 867.22) & (lam < 869.8)
        d.plot(lam[m], 1 + np.nanmean(Y[k], 0)[m], color=color, lw=1.5, label=tag)
        for line in [867.725, 869.10]:
            d.axvline(line * (1 + np.mean(rv[k]) / C), color=color, ls=":", lw=1)
    d.set(
        title="C   Absorption shifts between quadratures",
        xlabel="Vacuum wavelength (nm)",
        ylabel="Mean relative flux",
        ylim=(0.80, 1.11),
    )
    d.legend(ncol=2, loc="lower left")
    for name, color in [("bp", blue), ("rp", orange), ("TESS", teal)]:
        time, y, S = gaia(name) if name != "TESS" else (qt, qy, phot.s)
        h, res, _ = regress(time, y, S, b[2])
        f = basis(T, b[2]) @ h
        e.plot(F, f, color=color, lw=1.6, label=name.upper())
        if name == "TESS":
            ix = np.floor(((time - b[3]) / b[2] % 1) * 40)
            norm = basis(time, b[2]) @ h + res
            e.scatter(
                (np.unique(ix) + 0.5) / 40,
                [np.median(norm[ix == j]) for j in np.unique(ix)],
                color=teal,
                s=12,
            )
    e.set(
        title="D   Two brightness cycles per velocity cycle",
        xlabel="Orbital phase",
        ylabel="Relative flux (%)",
        xlim=(0, 1),
        ylim=(-5.6, 6.7),
    )
    e.legend(ncol=3, loc="upper center")
    save(fig, "orbit")


def plot_control():
    D = np.load("physics.npz")
    fig, (a, c, d, e) = page(
        "Why the emission peaks do not give a second mass",
        "CD−40 5673     •     The same moving absorption component can shift the apparent center of a stationary emission line.",
    )
    for ax, arr, title in [
        (a, Y, "A   Observed Ca II / Paschen blend"),
        (c, Y - D["depth"] * D["q"], "B   After nominal cool-template subtraction"),
    ]:
        u = (lam / ca[1] - 1) * C - b[0]
        m = abs(u) < 320
        for k, color, lab in [
            (rv < -55, blue, "Cool star approaching"),
            (rv > 35, orange, "Receding"),
        ]:
            ax.plot(u[m], 1 + np.nanmean(arr[k], 0)[m], lw=1.6, color=color, label=lab)
        ax.set(
            title=title,
            xlabel="Velocity relative to systemic (km/s)",
            ylabel="Mean relative flux",
            ylim=(0.93, 1.45),
            xlim=(-315, 315),
        )
        ax.axvline(0, c=grey, lw=1, ls=":")
    a.legend(loc="upper left")
    labels = ["850.0", "854.4", "866.5"]
    for i, col, lab in [
        (0, navy, "Observed"),
        (5, orange, "Stationary + absorption"),
        (4, teal, "Subtracted"),
    ]:
        d.bar(
            np.arange(3) + {0: -0.24, 5: 0, 4: 0.24}[i],
            D["amps"][i],
            0.23,
            color=col,
            label=lab,
        )
    d.set(
        xticks=np.arange(3),
        xticklabels=labels,
        title="C   Apparent motion opposite the cool star",
        ylabel="Moment sine coefficient (km/s)",
        xlabel="Ca II wavelength (nm)",
        ylim=(0, 100),
    )
    d.legend(loc="upper left", ncol=2, fontsize=8.5)
    md = np.linspace(0.1, 5.3, 220)
    for angle, color in [(90, navy), (60, teal), (45, orange)]:
        si = np.sin(np.radians(angle))
        e.plot(
            md,
            [
                brentq(lambda x: (si * x) ** 3 / (x + v) ** 2 - fm(b), 0.01, 40)
                for v in md
            ],
            color=color,
            label=f"{angle}°",
        )
    e.scatter([0.6, 5.0822], [2.1707, 5.2047], s=38, c=navy)
    e.annotate("0.60 → 2.17", (0.6, 2.17), xytext=(1, 1.55), fontsize=9)
    e.annotate("5.08 → 5.20", (5.08, 5.205), xytext=(3.56, 3.65), fontsize=9)
    e.legend(loc="upper left", title="Inclination", ncol=1)
    e.set(
        title="D   A mass function is not a companion mass",
        xlabel="Assumed mass of RV tracer (solar masses)",
        ylabel="Required companion (solar masses)",
        xlim=(0, 5.5),
        ylim=(1, 11),
    )
    save(fig, "control")


if __name__ == "__main__":
    plot_orbit()
    plot_control()
