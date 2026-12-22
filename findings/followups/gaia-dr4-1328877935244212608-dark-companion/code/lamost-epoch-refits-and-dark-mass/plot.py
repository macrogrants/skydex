import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as md
from datetime import date, timedelta

navy = "#173653"
blue = "#2167ab"
red = "#bd522f"
green = "#008476"
gray = "#687385"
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
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.4))
    fig.subplots_adjust(
        top=0.824, bottom=0.1, left=0.085, right=0.97, hspace=0.49, wspace=0.23
    )
    fig.text(0.055, 0.94, title, weight="bold", fontsize=19)
    fig.text(0.055, 0.895, sub, fontsize=11, color=gray)
    for a in axes.flat:
        a.grid(axis="y", alpha=0.16)
        a.set_axisbelow(True)
    return fig, axes.flat


sky = np.load("sky.npz")
mc = np.load("mc.npz")
grid = np.load("grid.npz")
r = np.load("rvs.npz")
l = np.load("rob.npz")
fig, (a, b, c, d) = page(
    "A robust orbit, an uncertain companion identity",
    "Gaia DR4 1328877935244212608    /    TIC 17564322    •    Covariance draws assume negligible companion light.",
)
a.errorbar(
    sky["orb"],
    sky["y"],
    sky["er"],
    fmt=".",
    color=blue,
    ecolor="#92b5cc",
    ms=6,
    alpha=0.86,
)
a.plot([-4, 4], [-4, 4], color=navy, lw=1)
a.set(
    xlim=(-3.6, 4.5),
    ylim=(-3.6, 4.5),
    xlabel="Fitted orbital displacement (mas)",
    ylabel="Measured displacement (mas)",
    title="A   Along-scan motion after five-parameter subtraction",
)
a.text(0.05, 0.87, "95 transits", transform=a.transAxes)
b.hist(
    mc["M"],
    bins=100,
    range=(1, 2.16),
    density=True,
    color=green,
    histtype="stepfilled",
    alpha=0.65,
    label="Corrected parallax",
)
b.hist(
    mc["raw"],
    bins=100,
    range=(1, 2.16),
    density=True,
    color=red,
    histtype="step",
    lw=1.7,
    label="Raw parallax",
)
b.axvline(1.4, color=navy, ls="--", lw=1)
b.legend(loc="upper right")
b.set(
    title="B   Dark companion mass depends on parallax",
    xlabel="Companion mass (solar masses)",
    ylabel="Probability density",
    xlim=(1.05, 2.08),
)
for j, (k, col, lab) in enumerate(
    [("zg", green, "g"), ("zr", red, "r"), ("zi", blue, "i")]
):
    q = pd.read_csv("phot.csv")
    q = q[q.filtercode == k]
    phase = ((q.mjd - 55197 - 2409.45) / 904.707) % 1
    c.scatter(phase, q.d + 0.16 * j, color=col, s=5, alpha=0.38, rasterized=True)
    c.text(1.015, j * 0.16, lab, color=col, weight="bold")
c.set(
    title="C   ZTF shows one isolated dip in g",
    xlabel="Orbital phase from periastron",
    ylabel="Magnitude residual + offsets (mag)",
    xlim=(-0.03, 1.06),
    ylim=(0.41, -0.19),
)
q = pd.read_csv("phot.csv")
out = q.iloc[q.d.argmax()]
c.scatter(
    ((out.mjd - 55197 - 2409.45) / 904.707) % 1,
    out.d,
    s=70,
    facecolors="none",
    edgecolor=navy,
)
d.axhspan(0.652, 0.837, color=green, alpha=0.17)
d.axhline(0.739, color=green, label="Gaia, corrected (68% band)")
d.scatter(grid["mg"], grid["f"], s=1, color=blue, alpha=0.2, rasterized=True)
d.axvline(grid["obs"][0], ls="--", lw=1, color=gray)
d.text(7.29, 0.12, "Allowed ordinary-star models", color=blue)
d.set(
    title="D   Dwarf models fall short of the measured orbit",
    xlabel="Combined absolute G magnitude",
    ylabel="Photocentre mass function (solar masses)",
    ylim=(-0.03, 0.92),
)
d.legend(loc="center left")
fig.savefig("orbit.webp", dpi=145, pil_kwargs={"quality": 81})
fig, (a, b, c, d) = page(
    "The radial-velocity test is still open",
    "LAMOST DR11 and Gaia RVS    •    The two orbital orientations reverse the sign of the predicted velocities.",
)
for i, col in enumerate([blue, red]):
    y = l["chi"][i]
    a.plot(l["v"], y - y.min(), color=col, label=["April 2015", "April 2017"][i])
a.set(
    title="A   Robust fits to the two LAMOST spectra",
    xlabel="Heliocentric velocity (km/s)",
    ylabel="Increase in robust loss",
    ylim=(-0.5, 42),
    xlim=(-122, -10),
)
a.legend()
v = l["vals"]
b.hist(v[1] - v[0], bins=np.arange(-47, 50, 2), color="#abc5db", density=True)
for x, col, lab in [
    (4.97, blue, "+ branch"),
    (-4.97, red, "− branch"),
    (0, gray, "Constant"),
]:
    b.axvline(x, color=col, label=lab, lw=1.8, ls="--" if x == 0 else "-")
b.set(
    title="B   Resampling 13 spectral regions",
    xlabel="2017 minus 2015 velocity (km/s)",
    ylabel="Density (display truncated)",
    xlim=(-44, 46),
)
b.legend(loc="upper left")
for z, col, lab in zip(r["z"], [red, gray, blue], ["− branch", "Constant", "+ branch"]):
    c.plot(r["g"], z, color=col, label=lab, lw=1.5)
c.axhline(np.percentile(r["null"], 95), color=navy, lw=1, ls="--")
c.axvspan(-80, -50, alpha=0.10, color=navy)
c.set(
    title="C   No secure blind RVS detection",
    xlabel="Systemic velocity (km/s)",
    ylabel="Matched-filter score",
    ylim=(-5, 7.8),
)
c.text(-394, 5.95, "95% blind-search threshold", fontsize=9)
c.legend(ncol=3, loc="lower center")
dates = [date(2010, 1, 1) + timedelta(days=int(u)) for u in mc["dates"]]
for sign, col in [(1, blue), (-1, red)]:
    lo, med, hi = sign * mc["rv"]
    d.fill_between(dates, lo, hi, color=col, alpha=0.17)
    d.plot(dates, med, color=col)
d.axhline(0, lw=0.8, color=gray)
for day in [date(2027, 2, 15), date(2028, 5, 15), date(2029, 2, 15)]:
    d.axvline(day, color=gray, lw=0.9, ls=":")
d.set(
    title="D   Predicted velocities with 68% intervals",
    ylabel="Velocity relative to systemic (km/s)",
    xlabel="Dotted lines mark proposed observing dates",
)
d.xaxis.set_major_locator(md.MonthLocator(bymonth=[2, 8]))
d.xaxis.set_major_formatter(md.DateFormatter("%b %y"))
fig.savefig("velocities.webp", dpi=145, pil_kwargs={"quality": 81})
