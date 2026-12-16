from fit import *
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelcolor": "#253d50",
        "axes.titlecolor": "#15334b",
    }
)
fig, ax = plt.subplots(2, 2, figsize=(12.5, 8), layout="constrained")
fig.suptitle(
    "BPS CS 22959-0126    /    Timing the 11.15-minute pulsation",
    fontsize=17,
    fontweight="bold",
    color="#15334b",
)
blue = "#235d99"
teal = "#008678"
red = "#c44d2d"
gray = "#627583"
a, b, c, h = ax.ravel()
s, t, q, r, e = np.loadtxt("clocks.csv", delimiter=",").T
for k in (101, 103, 104):
    i = s == k
    for y, col, lab in [
        (q, red, "QLP TIME minus spacecraft time"),
        (r, blue, "Target correction from JPL"),
    ]:
        a.plot(t[i], y[i], color=col, lw=2, label=lab if k == 101 else None)
    a.text(np.mean(t[i]), -415, "S%d" % k, ha="center")
a.set(
    ylim=(-450, 460), xlabel="Spacecraft TDB − 2457000 (days)", ylabel="Correction (s)"
)
a.legend(loc="upper left", frameon=False, fontsize=9)
a.set_title("A   The 2026 timestamps")
cases = [
    ("QLP time / shared frequency", "correct", 0, False),
    ("Re-timed / shared frequency", "correct", 1, False),
    ("Re-timed / per season", "correct", 1, True),
    ("Pixel mean sky / per season", "mean", 0, True),
    ("Pixel median sky / per season", "phot", 0, True),
]
b.axvspan(64.72 - 4.97, 64.72 + 4.97, color=red, alpha=0.1)
b.axvline(64.72, color=red, ls="--")
for j, (name, src, clk, se) in enumerate(cases):
    v = fit(make(src=src, clock=clk), season=se)[0]
    b.errorbar(
        v[1],
        4 - j,
        xerr=v[2],
        color=[red, gray, blue, teal, teal][j],
        fmt="o",
        capsize=4,
    )
b.set(
    yticks=range(5),
    yticklabels=[x[0] for x in cases[::-1]],
    ylim=(-0.6, 4.6),
    xlabel="Delay semiamplitude (s), formal errors",
)
b.set_title("B   Sensitivity to the pulsation model")
d = make(src="correct", clock=1)
v = fit(d, season=True)[0]
pred = fit(d, season=True, ret=True, start=v[5:])
t, j, x, y, w = d.T
phase = ((t - ref) / P) % 1


def tau(z):
    return v[6] * np.sin(tw * z) + v[7] * np.cos(tw * z)


rows = []
for l in np.unique(np.floor(t / 4)):
    i = np.floor(t / 4) == l
    if sum(i) < 5:
        continue
    m = pred[i] * np.exp(-1j * tw * f0 / 86400 * tau(phase[i]))
    z = np.sum((x[i] + 1j * y[i]) * m.conj() * w[i] ** 2)
    delay = np.angle(z) * 86400 / (tw * f0)
    err = 86400 / (tw * f0 * np.linalg.norm(abs(m) * w[i]))
    p = np.average(t[i], weights=w[i] ** 2)
    rows.append([p, ((p - ref) / P) % 1, delay, err, int(min(j[i].mean() // 2, 2))])
np.savetxt(
    "delays.csv",
    rows,
    delimiter=",",
    header="BTJD,phase,seconds,formal_err,season_index",
)
for k, col in enumerate([gray, teal, blue]):
    u = np.array([r for r in rows if r[-1] == k])
    c.errorbar(
        u[:, 1],
        u[:, 2],
        yerr=u[:, 3],
        fmt=".",
        color=col,
        alpha=0.7,
        label=str([2023, 2025, 2026][k]),
    )
z = np.linspace(0, 1, 400)
c.plot(z, tau(z), color="#122938", lw=2, label="TESS")
c.plot(
    z,
    49.86 * np.sin(tw * z + np.deg2rad(-78.235)),
    color=red,
    ls="--",
    label="Gaia photocenter",
)
c.set(
    xlim=(0, 1),
    xlabel="Cycles since BTJD 3800 at 85.11286 days",
    ylabel="Pulse delay (s)",
)
c.set_title("C   Re-timed QLP with seasonal frequencies")
c.legend(ncol=3, fontsize=8, frameon=False)
R = np.loadtxt("profile.csv", delimiter=",")
for u, col, lab in zip(
    np.split(R, 2), [blue, teal], ["No companion light", "5.2% in G, 8% in RVS"]
):
    h.plot(u[:, 1], u[:, 2] - R[:, 2].min(), color=col, lw=2.5, label=lab)
h.axvline(0.82, color=gray, ls=":")
h.set(
    ylim=(0, 12),
    xlabel="Companion mass (solar masses)",
    ylabel="Relative fit statistic",
)
h.legend(frameon=False)
h.set_title("D   Gaia scans + RVS pixels + TESS")
for aa in ax.ravel():
    aa.grid(axis="y", alpha=0.12)
fig.savefig("timing.png", dpi=165)
fig.savefig("timing.webp", dpi=145, pil_kwargs={"quality": 85})
