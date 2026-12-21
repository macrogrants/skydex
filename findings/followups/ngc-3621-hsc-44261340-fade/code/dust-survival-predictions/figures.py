"""Figures prepared from the reduction outputs in the working directory."""

from register import *
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FixedFormatter
from equilibrium import *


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


def forecasts():
    df = pd.read_csv("equilibrium.csv")
    direct = pd.read_csv("residual_models.csv")
    sel = lambda q: q[
        (q.Lstar == 45000) & (q.event == 2008) & (q.p == 1.0) & (q.F77 == 8.18)
    ].iloc[0]
    dim = sel(df[df.Av == 20])
    thin = sel(direct)
    fig = plt.figure(figsize=(11.5, 7), facecolor=paper)
    lab(
        fig,
        0.055,
        0.936,
        "Two Webb measurements leave room for a survivor",
        20,
        ink,
        True,
    )
    lab(
        fig,
        0.055,
        0.872,
        "Three illustrative spectra match the same 2024 measurements. Their predictions diverge in the near infrared.",
        11.5,
        secondary,
    )
    ax = fig.add_axes([0.094, 0.224, 0.565, 0.57], facecolor="white")
    x = np.geomspace(1.4, 32, 350)
    tt, l = solve2([8.18, 23.75])

    def spectrum(row):
        tau = row.Av / 1.086
        q = np.exp(-tau * (0.55 / x) ** row.p)
        return np.exp(-mw * (0.55 / x) ** 1.5) * (
            bb(x, row.Tstar, row.Lstar) * q
            + bb(x, row.Tdust, row.Ldust / row.emissivity) * (1 - q)
        )

    for z, c1 in [(bb(x, tt, l), blue), (spectrum(dim), teal), (spectrum(thin), rust)]:
        ax.plot(x, z, lw=2.6, c=c1)
    ax.scatter(
        [7.64, 20.8], [8.18, 23.75], color=ink, s=65, edgecolors="white", zorder=4
    )
    for xx, label in [(2.0, "F200W"), (4.44, "F444W")]:
        ax.axvline(xx, c="#879aae", lw=0.9, ls="--")
        ax.text(xx, 43, label, color=secondary, ha="center", fontsize=10)
    ax.set(xscale="log", yscale="log", xlim=(1.4, 32), ylim=(0.003, 80))
    for axis, vals in [
        (ax.xaxis, [1.5, 2, 3, 4, 6, 8, 10, 15, 20, 30]),
        (ax.yaxis, [0.01, 0.1, 1, 10]),
    ]:
        axis.set_major_locator(FixedLocator(vals))
        axis.set_major_formatter(FixedFormatter([str(v) for v in vals]))
    ax.set_axisbelow(True)
    ax.grid(color="#dce6ed", lw=0.7)
    ax.spines[:].set_visible(False)
    ax.tick_params(colors=secondary, which="both", length=0, pad=5)
    ax.set_ylabel("Flux density (μJy)", color=ink, labelpad=6)
    ax.set_xlabel("Wavelength (μm)", color=ink, labelpad=7)
    lab(fig, 0.698, 0.757, "Predicted 2024 fluxes in μJy", 12, ink, True)
    for y, clr, name, u in [
        (
            0.652,
            blue,
            "Warm dust only",
            f"F200W  <0.001     F444W  {band(11, tt, l):.2f}",
        ),
        (
            0.515,
            teal,
            "Deeply obscured survivor",
            f"F200W  {dim.F200:.3f}      F444W  {dim.F444:.2f}",
        ),
        (
            0.378,
            rust,
            "Survivor supplying 3.1% in I",
            f"F200W  {thin.F200:.2f}        F444W  {thin.F444:.2f}",
        ),
    ]:
        lab(fig, 0.698, y, name, 11.6, clr, True)
        lab(fig, 0.698, y - 0.052, u, 10.3)
    lab(
        fig,
        0.698,
        0.23,
        "Black dots show aperture fluxes.\nCurves show continuous spectra.\nModel fits integrate each filter.",
        10,
        secondary,
        linespacing=1.4,
    )
    lab(
        fig,
        0.055,
        0.069,
        "Examples assume 6.64 Mpc. Both survivor models use 45,000 solar luminosities, a 2,450 K color temperature and a 2008 ejection.",
        10,
        secondary,
    )
    fig.savefig("models_deep.png", dpi=155)


if __name__ == "__main__":
    forecasts()
