from forecast import *
from io import BytesIO
from PIL import Image

fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.2), layout="constrained")
rng = np.random.default_rng(37)
m = rng.normal(m1, 0.04, len(aa))
bins = np.arange(0.5, 5, 0.04)
for p, s, col, label in [
    (pp, aa, "#17698a", "Published covariance (+0.807)"),
    (None, None, "#c44525", "Parent amendment (−0.641)"),
]:
    if p is None:
        u = rng.normal(size=(2, len(aa)))
        s = axis + u[0] * float(o["semi_major_axis_error"])
        p = P + float(o["period_error"]) * (
            -0.641 * u[0] + np.sqrt(1 - 0.641**2) * u[1]
        )
        px = rng.normal(plx, float(o["parallax_error"]), len(aa))
    else:
        px = pi
    mass_draw = mass((s / px) ** 3 / (p / 365.25) ** 2, m)
    h = np.histogram(mass_draw, bins)[0] / len(mass_draw) / 0.04
    from scipy.ndimage import gaussian_filter1d

    left.plot(bins[:-1] + 0.02, gaussian_filter1d(h, 1), color=col, label=label, lw=2)
left.axvline(1.38, ls="--", color="#49545c", lw=1, label="1.38 solar masses")
left.set(
    xlim=(0.6, 4.2),
    xlabel="Dark mass (solar masses)",
    ylabel="Probability density",
    title="Mass sensitivity to covariance",
)
left.legend(fontsize=8, frameon=False)
x = np.arange(2, len(V))
d = np.percentile(abs(np.array(V[2:]) - V[1]), [16, 50, 84], axis=1)
right.errorbar(
    x, d[1], yerr=[d[1] - d[0], d[2] - d[1]], fmt="o", capsize=4, color="#17698a"
)
right.set_xticks(x, [k[2:7] for k in dates[2:]], rotation=45)
right.set(
    title="Change from 15 April 2027",
    xlabel="Second visit (YY-MM, day 15)",
    ylabel="Absolute RV change (km/s)",
    ylim=(0, 24),
)
right.axhline(10, color="#c44525", ls="--", lw=1)
for ax in [left, right]:
    ax.grid(alpha=0.14)
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle("ELG-37   /   Dark-companion mass and RV forecasts", fontsize=15)
buf = BytesIO()
fig.savefig(buf, format="png", dpi=160)
Image.open(buf).convert("RGB").save(root / "ELG-37-RV.webp", quality=90)
