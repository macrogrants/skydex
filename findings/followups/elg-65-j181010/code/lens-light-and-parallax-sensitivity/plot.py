from post import *
from astro import test
from matplotlib import pyplot as plt

plt.rcParams.update(
    {
        "axes.spines.right": False,
        "axes.spines.top": False,
        "font.size": 10,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlecolor": "#193953",
        "axes.labelcolor": "#193953",
    }
)
fig, ((a, b), (c, h)) = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")
fig.suptitle(
    "ELG-65    /    Astrometric signal and lens-mass uncertainty",
    fontsize=17,
    fontweight="bold",
    color="#193953",
)
red, blue, green = "#c44f2c", "#225e94", "#008674"
D = raw("paper")
D = D[abs(D[:, 0] - 2669.521) > 0.02]
for j, (title, col) in enumerate(
    [
        ("No additional noise", blue),
        ("0.10 mas per visit group", green),
        ("0.20 mas per visit group", red),
    ]
):
    t = [test(D, k, 0.1 * j)[1] for k in ["5", "35", "all", "27"]]
    a.plot(range(4), t, "o-", color=col, label=title)
a.set(
    title="A   Deflection vs baseline astrometry",
    xticks=range(4),
    xticklabels=["None", "3, 5", "2–5", "2–7"],
    xlabel="Scan-angle harmonics included",
    ylabel="Improvement in χ²",
    ylim=(0, 50),
)
a.legend(frameon=False, fontsize=9)
R = pd.read_csv("color.csv")
for mode, lab, col in [
    ("parent", "Submitted bins", blue),
    ("pysis", "New pySIS bins", green),
    ("diapl", "DIA reduction", red),
]:
    k = R[(R["mode"] == mode) & (R.kind == "dark") & (R.mass > 0) & (R.mass < 50)]
    b.plot(k.M, k.delta, "o-", color=col, label=lab)
b.set(
    xscale="log",
    xlabel="Assumed dark lens mass (solar masses)",
    ylabel="Δχ² from each reduction’s minimum",
    title="B   Mass profiles with a separate blend",
    ylim=(-0.35, 10),
)
b.set_xticks(
    [0.75, 1, 1.5, 2, 3, 5, 10], labels=["0.75", "1", "1.5", "2", "3", "5", "10"]
)
b.legend(frameon=False, fontsize=9)
F = pd.read_csv("field.csv")
c.scatter(
    F.bp_rp,
    F.phot_g_mean_mag,
    s=5,
    c="#8796a7",
    alpha=0.36,
    label="Gaia field within 2 arcmin",
)
for j, (k, m, lab, col) in enumerate(
    [
        ("dark", 0, "Dark, submitted bins", blue),
        ("ms1", 1.15, "1.15 solar masses, luminous", red),
        ("dark", 1.5, "Dark, rebinned pySIS", green),
    ]
):
    r = R[
        (R["mode"] == ("pysis" if j == 2 else "parent")) & (R.kind == k) & (R.mass == m)
    ].iloc[0]
    c.scatter(
        [r.src, r.blend],
        [16.87 - 2.5 * np.log10(r.fs), r.blendG],
        marker="o",
        c=col,
        s=55,
        edgecolor="white",
        label=lab,
    )
c.set(
    xlim=(0.4, 3.8),
    ylim=(19.55, 15.2),
    title="C   Inferred blend (left) and source (right)",
    xlabel="Gaia BP − RP (mag)",
    ylabel="Gaia G (mag)",
)
c.legend(fontsize=8, loc="upper left", framealpha=0.90)
p = pd.read_csv("cdf.csv")
for j, (lab, col) in enumerate(
    [
        ("Uniform in log πE", blue),
        ("Uniform in πE", green),
        ("Uniform in parallax-vector area", red),
    ]
):
    h.plot(p["M" + str(j)], p["prob"], label=lab, color=col, lw=2)
h.set(
    title="D   Prior sensitivity within the dark model",
    xlim=(0.5, 60),
    xscale="log",
    ylim=(0, 1.03),
    ylabel="Cumulative weight",
    xlabel="Lens mass (solar masses)",
)
h.set_xticks(
    [0.5, 1, 2, 3, 5, 10, 20, 50], labels=["0.5", "1", "2", "3", "5", "10", "20", "50"]
)
h.legend(frameon=False, fontsize=9, loc="lower right")
for ax in [a, b, h]:
    ax.grid(axis="y", alpha=0.18)
fig.savefig("audit.webp", dpi=138, pil_kwargs={"quality": 78})
