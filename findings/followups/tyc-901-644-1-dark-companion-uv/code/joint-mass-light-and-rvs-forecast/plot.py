from joint import *
from matplotlib import pyplot as plt
from matplotlib.dates import DateFormatter, MonthLocator
import matplotlib as mpl

mpl.rcParams.update(
    {
        "font.size": 10.4,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlelocation": "left",
        "axes.titleweight": "bold",
        "axes.titlecolor": "#1a3754",
        "axes.labelcolor": "#1a3754",
        "legend.frameon": False,
    }
)
fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12.6, 8.4), layout="constrained")
fig.suptitle(
    "TYC 901-644-1    /    What the orbit and ultraviolet light allow",
    fontsize=17,
    fontweight="bold",
    color="#1a3754",
)
green, blue, red, gray = "#008371", "#20629b", "#ba492c", "#65778a"
z = np.loadtxt("solution.csv")
P, e, T = z[:3]
h = z[3:12]
w = elements(h)[2]
t, psi, pf, y, s = along()
X = coeff(t, psi, pf, P, e, T)
k = np.argsort(t)
phase = ((t - T) / P + 0.5) % 1 - 0.5
a.errorbar(
    phase,
    y - X[:, :5] @ h[:5],
    yerr=np.hypot(s, 0.1),
    fmt="o",
    mfc="white",
    mec=blue,
    ms=6,
    zorder=2,
    label="Gaia AL minus five astrometric terms",
)
a.scatter(
    phase,
    X[:, 5:] @ h[5:],
    s=13,
    color=red,
    zorder=4,
    marker="x",
    label="Projected orbit at each scan angle",
)
a.axhline(0, color=gray, alpha=0.4, lw=0.7)
a.legend(fontsize=8.7, loc="lower center")
a.set(
    title="A   Photocentre orbit, 57 transits",
    xlabel="Phase from periastron",
    ylabel="Along-scan displacement (mas)",
    ylim=(-37, 30),
)
t, v, s = np.loadtxt("velocities.csv", delimiter=",", skiprows=1, usecols=(0, 1, 2)).T
tt = np.linspace(1680, 3710, 900)
b.plot(tt, z[12] + z[13] * wave(tt, P, e, T, w), color=blue, label="Joint refit")
b.errorbar(
    t,
    v,
    yerr=s * np.sqrt(42.97 / 29),
    fmt="o",
    color=green,
    ms=4,
    capsize=2,
    label="31 spectrum fits",
)
b.legend(fontsize=9, loc="upper left")
b.set(
    title="B   Velocities from Gaia RVS spectra",
    xlabel="Barycentric JD − 2455197.5 (TCB)",
    ylabel="Velocity (km/s)",
)
rng = np.random.default_rng(644)
n = 120000
m, light, _ = parent(n, rng, rng.normal(0.628, 0.013, n))
c.hexbin(
    m,
    100 * light,
    gridsize=76,
    mincnt=1,
    bins="log",
    cmap="Blues",
    extent=(0.96, 1.25, -4.9, 3.4),
    linewidths=0,
)
for name, col, lab in [
    ("pair", red, "Two equal-mass DA stars"),
    ("single", green, "Single DA from far-UV"),
]:
    q = np.loadtxt(name + ".csv", delimiter=",")
    c.plot(q[:, 0], 100 * q[:, 1], color=col, lw=2, label=lab)
c.scatter([1.063], [1.878], color=red, marker="x", s=60, zorder=5)
c.annotate(
    "Fixed mass",
    xy=(1.063, 1.878),
    xytext=(0.985, 2.56),
    color=red,
    arrowprops=dict(arrowstyle="->", color=red),
    fontsize=9,
)
c.axhline(0, color=gray, ls=":", lw=1)
c.legend(fontsize=8.8, loc="lower right")
c.set(
    xlim=(0.965, 1.245),
    ylim=(-4.7, 3.25),
    title="C   Gaia catalogue draws and UV models",
    xlabel="Total companion mass (solar masses)",
    ylabel="Companion fraction of G light (%)",
)
q = np.genfromtxt("forecast.csv", delimiter=",", skip_header=1, usecols=(1, 2, 3, 4))
x = [date(j) for j in q[:, 0]]
d.fill_between(
    x, q[:, 1], q[:, 3], alpha=0.18, color=blue, label="Central 68% of model curves"
)
d.plot(x, q[:, 2], color=blue)
d.axvline(date(T + 2 * P), color=red, ls="--", label="Periastron")
for label in ["2028-12-02", "2029-03-27"]:
    t = day(label)
    d.scatter(date(t), np.interp(t, q[:, 0], q[:, 2]), color=green, zorder=5)
d.set(
    title="D   When to measure the velocity extrema",
    ylabel="Predicted velocity (km/s)",
    xlabel="November 2028 to April 2029",
    ylim=(-11, 39),
)
d.xaxis.set_major_locator(MonthLocator())
d.xaxis.set_major_formatter(DateFormatter("%b"))
d.legend(fontsize=8.6, loc="upper right")
for ax in (a, b, c, d):
    ax.grid(axis="y", alpha=0.13)
fig.savefig("audit.webp", dpi=134, pil_kwargs={"quality": 80})
