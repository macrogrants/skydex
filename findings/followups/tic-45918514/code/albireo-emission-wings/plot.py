from pathlib import Path
from templates import *
from width import roche
import pandas as pd
import matplotlib as mpl

navy = "#163856"
blue = "#2368ac"
orange = "#bf4c28"
green = "#008470"
grey = "#6c7687"
mpl.rcParams.update(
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
        top=0.824, bottom=0.094, left=0.081, right=0.967, hspace=0.47, wspace=0.24
    )
    fig.text(0.05, 0.93, title, weight="bold", fontsize=18)
    fig.text(0.05, 0.882, sub, fontsize=10.5, color=grey)
    for ax in axes.flat:
        ax.grid(axis="y", alpha=0.17)
        ax.set_axisbelow(True)
    return fig, axes.flat


def plot():
    a = np.load("arAll.npz")
    m = np.load("arMask.npz")
    w = a["wave"]
    inside = (w > 846.1) & (w < 869.9)
    keep = inside & (np.min(abs(w[:, None] - ca), axis=1) > 1.15)
    out = pd.DataFrame(dict(vacuum_nm=w[inside]))
    for name, R, i in [("full", a, inside), ("masked", m, keep)]:
        for j, part in enumerate(["p", "h"]):
            frac = [0.4, 0.6][j]
            out[name + ["_cool", "_other"][j]] = np.where(i, frac * R[part], np.nan)[
                inside
            ]
            out[name + ["_cool_sd", "_other_sd"][j]] = np.where(
                i, frac * R["std"][j], np.nan
            )[inside]
    out.to_csv("components.csv", index=False, float_format="%.8f")
    profiles = pd.DataFrame({"K_kms": a["k"]})
    for f in sorted(Path(".").glob("ar*.npz")):
        q = np.load(f)
        profiles[f.stem] = q["D"] - q["D"].max()
    profiles.to_csv("profiles.csv", index=False, float_format="%.6g")
    fig, (u, v, h, g) = page(
        "TIC 45918514   /   What moves opposite the cool star?",
        "Albireo fit to 64 Gaia DR4 spectra   •   Only the emission blends give a strong second velocity signal.",
    )
    for j, f, col, lab in [
        (0, "arAll", navy, "All epochs"),
        (1, "arGas0", blue, "First 32"),
        (2, "arGas1", orange, "Last 32"),
    ]:
        u.plot(a["k"], profiles[f], color=col, label=lab, lw=1.8)
    u.set(
        xlim=(0, 64),
        ylim=(-155, 10),
        xlabel="Trial opposing semiamplitude (km/s)",
        ylabel="2 Δ log marginal likelihood",
        title="A   With Ca II and Paschen emission",
    )
    u.legend(loc="upper right", fontsize=8, frameon=True, framealpha=0.94, edgecolor="none")
    for f, col, lab in [
        ("arMask", navy, "Triplet masked"),
        ("arMore", green, "Wider mask"),
        ("arNoP", orange, "Additional H masks"),
        ("arFast", blue, "Faster donor"),
    ]:
        v.plot(a["k"], profiles[f], color=col, label=lab, lw=1.8)
    v.set(
        xlim=(0, 50),
        ylim=(-22, 1.5),
        ylabel="2 Δ log marginal likelihood",
        xlabel="Trial opposing semiamplitude (km/s)",
        title="B   Without the emission triplet",
    )
    v.legend(loc="lower left")
    for j, name, col, label in [
        (1, "h", orange, "Opposing component"),
        (0, "p", blue, "Cool component"),
    ]:
        y0 = a[name] * [0.4, 0.6][j]
        unc = a["std"][j] * [0.4, 0.6][j]
        h.fill_between(w, y0 - unc, y0 + unc, color=col, alpha=0.16)
        h.plot(w, y0, color=col, label=label, lw=1.5)
    h.set(
        xlim=(853.55, 855.37),
        ylim=(-0.26, 0.31),
        title="C   Full fit near the 854.44 nm blend",
        xlabel="Rest wavelength (nm)",
        ylabel="Flux contribution above continuum",
    )
    h.legend(loc="upper right", ncol=2, fontsize=8.3)
    y0 = 0.60 * m["h"]
    unc = 0.60 * m["std"][1]
    g.fill_between(w, y0 - unc, y0 + unc, color=orange, alpha=0.2)
    g.plot(w, y0, color=orange, label="Residual component", lw=1.6)
    g.plot(
        w,
        0.6 * build(16000, 150)(w),
        color=navy,
        ls="--",
        label="16,000 K illustration",
    )
    g.set(
        xlim=(858.5, 861.6),
        ylim=(-0.092, 0.064),
        title="D   Masked fit near Paschen 14",
        xlabel="Rest wavelength (nm)",
        ylabel="Flux contribution above continuum",
    )
    g.legend(loc="lower right", fontsize=8.6)
    fig.savefig("scan.png", dpi=162)
    fig, (u, v, h, g) = page(
        "Velocity sensitivity and the conditional mass ratio",
        "The injection test assumes a 16,000 K star contributing 60% of the RVS light. Rotation and line filling are uncertain.",
    )
    df = pd.read_csv("wings.csv")
    for name, col, lab in [
        ("sin850", green, "850.0 nm"),
        ("sin854", blue, "854.4 nm"),
        ("sin866", orange, "866.5 nm"),
    ]:
        sub = df[df.offset == 185]
        u.plot(sub["# scale"], sub[name], color=col, label=lab, marker="o", ms=5)
    u.axvline(0.335, color=grey, lw=1, ls=":")
    u.set(
        ylim=(-1, 52),
        xlabel="Scale of subtracted cool-star template",
        ylabel="Apparent wing motion (km/s)",
        title="A   Line wings depend on donor subtraction",
    )
    u.legend(loc="upper right")
    r = np.load("diff.npz")
    for w0, col in [(30, blue), (100, orange), (150, green), (250, grey)]:
        a0 = r[str(w0)]
        v.plot(
            a0[:, 0],
            100 * a0[:, 4],
            color=col,
            lw=1.5,
            marker="o",
            ms=3,
            label=str(w0) + " km/s",
        )
    v.axhline(5, color=navy, ls=":", lw=1)
    v.set(
        title="B   Power to detect motion at a 5% threshold",
        xlim=(0, 60),
        ylim=(0, 85),
        xlabel="Injected semiamplitude (km/s)",
        ylabel="Trials above threshold (%)",
    )
    v.legend(title="Projected rotation", loc="upper left", ncol=2, fontsize=8.5)
    p = np.linspace(0, 1, 300)
    for k, col, label in [
        (-k1, blue, "Cool star"),
        (0.10 * k1, green, "If q = 0.10"),
        (26, orange, "Emission fit"),
    ]:
        h.plot(p, k * np.sin(2 * np.pi * p), color=col, label=label, lw=1.6)
    h.scatter(phase, rv - gamma, color=blue, s=10, alpha=0.75)
    h.set(
        title="C   Illustrative companion curve",
        xlim=(0, 1),
        ylim=(-90, 117),
        xlabel="Orbital phase",
        ylabel="RV relative to systemic (km/s)",
    )
    h.legend(loc="upper center", ncol=3, fontsize=8.4)
    q = np.linspace(0.001, 0.42, 240)
    g.plot(q, k1 * (1 + q) * roche(q), color=navy, label="Synchronous, Roche filling")
    g.axhspan(13, 19, color=green, alpha=0.17, label="13–19 km/s examples")
    g.axvline(
        26 / k1, color=orange, lw=1.3, ls="--", label="If the gas traced the star"
    )
    g.set(
        xlim=(0, 0.42),
        ylim=(0, 36),
        title="D   A rotation check on the gas interpretation",
        xlabel="q = cool mass / hot mass",
        ylabel="Projected rotation (km/s)",
    )
    g.legend(loc="lower right", fontsize=8)
    fig.savefig("tests.png", dpi=162)


if __name__ == "__main__":
    plot()
