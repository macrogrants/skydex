import numpy as np
from pathlib import Path
from scipy.optimize import least_squares, minimize_scalar, brentq
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
out = root.parents[1] / "assets" / root.name if root.parent.name == "code" else root
out.mkdir(parents=True, exist_ok=True)


def load(f):
    return np.loadtxt(root / (f + ".csv"), delimiter=",")


blue, red = "#166794", "#b84325"
fig, axs = plt.subplots(2, 2, figsize=(10, 7), layout="constrained")
a, b, c, d = axs.flat
data = load("lines")
ca = np.array([8500.35, 8544.44, 8664.52])


def cut(exp, fiber, low, high):
    e, i, w, y, v = data.T
    m = (i == fiber) & (e == exp) & (w >= low) & (w <= high) & (v > 0)
    return w[m], y[m], v[m]


def lines(w, y, v, centers=ca, width=15, deg=1):
    # Simultaneous continuum covariance plus independent pixel noise
    X = np.vander((w - w.mean()) / np.ptp(w), deg + 1)
    q = np.abs(w[None, :] - np.array(centers)[:, None])
    use = (q.min(0) > max(17, width)) & (v > 0)
    Q = X[use]
    cov = np.linalg.inv((Q.T * v[use]) @ Q)
    coef = cov @ (Q.T @ (y * v)[use])
    W = ((q <= width) & (v > 0)) * 0.8
    M = W @ X
    C = M @ cov @ M.T + np.diag(W**2 @ (1 / np.maximum(v, 1e-30)))
    F = W @ (y - X @ coef)
    return F, C, F.sum() / np.sqrt(C.sum()), y - X @ coef


def profile(ds, same=False, fixed=False):
    # 2 Gaussians. Independent baseline, slope and amplitude per line per night
    def residual(p):
        mid, sep, s1, s2, ratio = p
        if fixed:
            mid = 0
        if same:
            s2 = s1
            ratio = 1
        res = []
        for x, y, v in ds:
            model = np.exp(-0.5 * ((x - mid + sep) / s1) ** 2) + ratio * np.exp(
                -0.5 * ((x - mid - sep) / s2) ** 2
            )
            D = np.c_[model, x / 1000, np.ones(len(x))] * np.sqrt(v[:, None])
            z = y * np.sqrt(v)
            res.extend(z - D @ np.linalg.lstsq(D, z, rcond=None)[0])
        return np.array(res)

    fit = least_squares(
        residual,
        [-30, 160, 90, 50, 1.4],
        bounds=([-180, 40, 20, 20, 0.15], [180, 300, 230, 230, 6]),
    )
    return np.r_[fit.x, fit.fun @ fit.fun].round(2)


ds = []
full = []
sky = []
for j, exp in enumerate([107867, 109541]):
    x, y, v = cut(exp, 4394, 8340, 8800)
    full.append((x, y, v))
    F, C, S, r = lines(x, y, v)
    print(exp, "F", F, "line S/N", F / np.sqrt(C.diagonal()), "sum S/N", S)
    for f in (4393, 4395):
        print("neighbor", f, lines(*cut(exp, f, 8340, 8800))[2])
    D = load("sky" + str(exp))
    m = (D[:, 0] >= 8340) & (D[:, 0] <= 8800)
    X = D[m, 0]
    Y, V = np.split(D[m, 1:], 2, axis=1)
    scores = np.array([lines(X, p, q)[2] for p, q in zip(Y.T, V.T)])
    sky.extend(scores)
    print("sky", len(scores), np.median(scores), scores.std(ddof=1), scores.max())
    for h in ca:
        vel = (x / h - 1) * 299792.458
        mk = abs(vel) < 630
        ds.append((vel[mk], y[mk], v[mk]))
    for h in [5168, 6564.6]:
        w, z, iv = cut(exp, 4394, h - 60, h + 60)
        print(
            "line",
            h,
            [round(lines(w, z, iv, [h], width)[2], 2) for width in [5, 10, 15]],
        )
        if h == 5168:
            c.plot(w, z, lw=0.8, color=[blue, red][j], label=f"Night {j + 1}")
    vx = np.arange(-540, 541, 40)

    def stack(d):
        w, y, v = np.hstack(d)
        return np.array(
            [
                np.sum((abs(w - u) < 20) * v * y)
                / max(1e-10, np.sum((abs(w - u) < 20) * v))
                for u in vx
            ]
        )

    b.plot(vx, stack(ds[-3:]), color=[blue, red][j], label=f"Night {j + 1}")
    for h in ca:
        ok = abs(x - h) < 16
        if j == 0:
            a.plot(x[ok], r[ok], lw=1, label=f"{h:.0f} Å")
for wid in [8, 12, 15, 18]:
    for deg in [1, 2]:
        ff, cc = zip(*[lines(*p, width=wid, deg=deg)[:2] for p in full])
        C = np.linalg.inv(sum(np.linalg.inv(x) for x in cc))
        F = C @ sum(np.linalg.solve(z, y) for z, y in zip(cc, ff))
        print(
            "width degree",
            wid,
            deg,
            "coadd",
            F.round(2),
            "sum S/N",
            round(F.sum() / np.sqrt(C.sum()), 2),
        )
        if wid == 15 and deg == 1:
            for template in [[0.11, 1, 0.56], [1, 1, 1]]:
                T = np.array(template)
                z = F - T * (T @ np.linalg.solve(C, F)) / (T @ np.linalg.solve(C, T))
                print("template", T, "chi2", z @ np.linalg.solve(C, z))
for k in [ds[:3], ds[3:], ds] + [ds[i::3] for i in range(3)]:
    print(
        "midpoint half-separation blue/red widths height ratio chi2",
        profile(k),
        "symmetric chi2",
        profile(k, True)[-1],
    )
print(
    "max inclination outer",
    np.degrees(np.arcsin(160 * np.sqrt(1.18 * 695700 / (0.65 * 1.3271244e11)))),
)
a.set(
    title="A   Continuum-subtracted Ca II, first night",
    xlabel="Vacuum wavelength (Å)",
    ylabel="Excess flux density (DESI units)",
)
b.set(
    title="B   Triplet in 40 km/s bins",
    xlabel="Velocity from line rest wavelength (km/s)",
    ylabel="Weighted flux density",
)
b.axvline(0, ls=":", color="0.5")
c.set(
    title="C   Candidate blue feature",
    xlabel="Vacuum wavelength (Å)",
    ylabel="Flux density",
)
c.axvspan(5163, 5173, color="orange", alpha=0.2)
for ax in [a, b, c]:
    ax.legend(fontsize=8)
d.hist(sky, bins=np.arange(-5, 6, 0.5), color=blue)
d.set(
    title="D   Sky control measurements",
    xlabel="Summed triplet signal / propagated error",
    ylabel="Sky fiber exposures",
)
fig.suptitle("ELG-54   |   DESI DR1, fiber 4394, November 2021", weight="bold")
fig.savefig(out / "audit.webp", dpi=120, pil_kwargs={"quality": 86})
