from audit import *
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

blue = "#145486"
teal = "#008375"
red = "#b34925"
grey = "#687580"
plt.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 10,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 11,
    }
)


def stack(x, y, lines):
    v = np.arange(-65, 66, 1)
    z = np.array([np.interp(l * (1 + v / C), x, y) for l in lines])
    return v, np.median(z, axis=0)


def export():
    curves = {}
    x, y, e, f, m = gal(A[0]["sobject_id"])
    curves["BPS"] = stack(x, y, nd[:4])
    curves["model"] = stack(x, f, nd[:4])
    curves["control"] = stack(*gal("171207004601331")[:2], nd[:4])
    for j in (2, 7, 10):
        h = np.load("uv" + str(j) + ".npz")
        curves["uv" + str(j)] = stack(h["w"], h["y"], un + pr)
    for j in (0, 1, 4):
        _, w, y, e, flags = next(irspec(j))
        m = (
            (abs(w - 15963) < 10)
            & (flags == 0)
            & (y > 0)
            & np.isfinite(y + e)
            & (e > 0)
        )
        co = np.percentile(
            y[m & (abs(w - 15961.157) > 1.1) & (abs(w - 15964.65) > 1.1)], 85
        )
        curves["ir" + str(j)] = w[m], y[m] / co
    for j in (3, 13, 19):
        k = B[j]["sobject_id"]
        x, y, e, f, m = gal(k + "allstar_fit")
        keep = abs(x - 6645.094) < 1.1
        curves[k] = [v[keep] for v in (x, y, e, f)]
    Path("curves.json").write_text(
        json.dumps(curves, default=lambda x: x.tolist(), allow_nan=False)
    )


def draw():
    fig, ax = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")
    a, b, c, d = ax.ravel()
    curves = json.loads(Path("curves.json").read_text())
    for k, col, n, fmt in [
        ("BPS", blue, "BPS CS 22959-0126", "-"),
        ("model", grey, "GALAH model", "-"),
        ("control", teal, "HD 69013 (roAp)", "--"),
    ]:
        a.plot(*curves[k], color=col, label=n, lw=2 if k != "control" else 1.5, ls=fmt)
    a.set(
        title="A   Four blue Nd III features in GALAH",
        xlabel="Velocity from line center (km/s)",
        ylabel="Median normalized flux",
    )
    a.legend(fontsize=8, frameon=False, loc="lower left")
    for i, col, n in [
        (2, blue, "UCAC4 243-181189"),
        (7, teal, "TYC 503-1614-1"),
        (10, red, "HD 182178"),
    ]:
        b.plot(*curves["uv" + str(i)], color=col, label=n)
    b.set(
        title="B   UVES outside the GALAH bands",
        xlabel="Velocity from line center (km/s)",
        ylabel="Median flux across 21 Nd III / Pr III positions",
    )
    b.legend(frameon=False, fontsize=8, loc="lower left")
    for j, col in [(0, blue), (1, red), (4, teal)]:
        c.plot(*curves["ir" + str(j)], label=H[j]["simbad_id"], color=col, lw=1.5)
    for l, t in [(15961.157, "Ce III + Al II"), (15964.65, "Ce III + Si I")]:
        c.axvline(l, color=grey, ls=":", lw=1)
        c.text(l, 1.058, t, ha="center", fontsize=9)
    c.set(
        xlim=(15958, 15968),
        ylim=(0.56, 1.10),
        xlabel="Vacuum wavelength (Å)",
        ylabel="Local normalized flux",
        title="C   APOGEE line ratios separate candidates",
    )
    c.ticklabel_format(useOffset=False, axis="x")
    c.legend(frameon=False, fontsize=8, loc="lower right")
    t = pd.read_csv("ratio.csv")
    t = t[t.p == 85]
    for j, r in enumerate(H):
        q = t[t.star == r["simbad_id"]]
        m = q[q.visit]
        d.scatter(m.depthRatio, np.full(len(m), j), s=19, alpha=0.58, color=grey)
        d.scatter(q[~q.visit].depthRatio, [j], color=blue, marker="D", s=40)
    d.axvline(1, ls="--", lw=1, color=red)
    d.set_yticks(
        range(6),
        ["BD+60 805", "HD 55015", "TYC 4239", "J210207", "BD+46 892A", "TYC 503"],
    )
    d.set(
        ylim=(5.7, -0.7),
        xlim=(0.55, 3.5),
        title="D   APOGEE depth ratio by observation",
        xlabel="15961 / 15965 depth ratio",
    )
    d.legend(
        [
            Line2D([], [], marker="D", color=blue, ls=""),
            Line2D([], [], marker="o", color=grey, ls=""),
        ],
        ["Star product", "Usable visits"],
        frameon=False,
        fontsize=8,
        loc="lower right",
    )
    fig.savefig("REE.png", dpi=175)
    fig, ax = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")
    a, b, c, d = ax.ravel()
    for j, col in [(3, blue), (13, teal), (19, red)]:
        k = B[j]["sobject_id"]
        x, y, e, f = np.array(curves[k])
        mask = abs(x - 6645.094) < 0.85
        a.plot(x[mask], y[mask], ".-", label=k, color=col, ms=4)
    a.set(
        xlabel="Rest wavelength in air (Å)",
        ylabel="Normalized flux",
        title="A   Eu II region in GALAH DR4 allstar",
    )
    a.axvline(6645.094, lw=1, ls=":", color=grey)
    a.legend(fontsize=8, frameon=False, loc="lower right")
    a.ticklabel_format(useOffset=False, axis="x")
    q = pd.read_csv("eu.csv")
    g = pd.read_csv("korgcontrol.csv")
    for t, col, n in [
        (g, grey, "41 comparison giants"),
        (q, blue, "20 submitted spectra"),
    ]:
        b.scatter(t.fit, t.dropZ, color=col, label=n, s=25, alpha=0.85)
    b.axhline(5, ls="--", color=red, lw=1)
    b.set(
        xlabel="Local profile area (mÅ)",
        ylabel="Worst single-pixel deletion score",
        title="B   A strong line alone cannot assign r-II",
    )
    b.legend(frameon=False, fontsize=8)
    z = q[q.DR4.notna()].sort_values("DR4")
    c.errorbar(
        z.DR4,
        np.arange(len(z)),
        xerr=z.err,
        fmt="o",
        color=blue,
        ms=4,
        label="DR4 allstar ± catalog error",
    )
    c.scatter(
        z.Korg,
        np.arange(len(z)),
        color=red,
        marker="D",
        s=25,
        label="Eu VAC (Korg)",
        zorder=4,
    )
    c.axvline(0.7, ls="--", lw=1, color=grey)
    c.set_yticks(np.arange(len(z)), z.id.astype(str), fontsize=7)
    c.set(
        title="C   Fourteen DR4-based selections",
        xlabel="[Eu/Fe] (dex)",
        ylim=(-0.7, 16.4),
    )
    c.legend(frameon=False, ncol=2, fontsize=8, loc="upper left")
    k = B[19]["sobject_id"]
    x, y, e, f = np.array(curves[k])
    g = abs(x - 6645.094) < 1.05
    d.errorbar(
        x[g], y[g], e[g], color=blue, fmt=".-", ms=4, lw=1, label="Allstar observations"
    )
    d.plot(x[g], f[g], color=red, lw=1.7, label="Allstar model")
    d.set(
        title="D   210726003001125 has a real, weak feature",
        xlabel="Rest wavelength in air (Å)",
        ylabel="Normalized flux",
    )
    d.legend(frameon=False, fontsize=8, loc="lower right")
    d.ticklabel_format(useOffset=False, axis="x")
    fig.savefig("Eu.png", dpi=175)


if __name__ == "__main__":
    import sys

    if "--export" in sys.argv:
        export()
    draw()
