from physical import *
from boot import ecc, kep
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt

blue = "#185682"
teal = "#03887e"
red = "#be4925"
grey = "#646b73"
plt.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 10,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 10,
    }
)


def rvbins():
    phase = ((t / P) + (phi + 180) / 360) % 1
    points = []
    for j in range(6):
        sel = (phase >= j / 6) & (phase < (j + 1) / 6)
        v = np.arange(-130, -29.9, 0.25)
        h = ab[:, sel].sum(axis=1)
        a, b = CubicSpline(vel, h, axis=1)(v)
        l = np.maximum(a, 0) ** 2 / b
        u = np.argmax(l)
        lo = hi = u
        while lo > 0 and l[lo] > l[u] - 1:
            lo -= 1
        while hi < len(v) - 1 and l[hi] > l[u] - 1:
            hi += 1
        points.append([np.mean(phase[sel]), sel.sum(), v[u], v[lo], v[hi]])
    np.savetxt("bins.csv", points, delimiter=",", header="phase,n,RV,lo,hi")
    return np.array(points).T


def profile():
    z = []
    for e in np.arange(0.0, 0.751, 0.025):

        def f(p):
            return kep(D, p[0], e, p[1])[0]

        q = min(
            [
                least_squares(f, [P, p], bounds=([84, -15], [86, 15]))
                for p in np.arange(-3, 3.1, 0.8)
            ],
            key=lambda a: a.cost,
        )
        z.append([e, q.x[0], q.cost * 2])
    np.savetxt("ecc.csv", z, delimiter=",", header="e,P,chi")
    print("ecc", np.round(np.array(z)[::4], 2))


def plot():
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.3), layout="constrained")
    ax, b, c, d = axes.flat
    p, powerA = np.loadtxt("scan.csv", delimiter=",").T
    ax.plot(p, powerA, color=blue, lw=0.9)
    ax.set(
        xscale="log",
        xlabel="Trial period (days)",
        ylabel="Astrometric improvement in χ²",
        title="A   Blind search with a circular orbit",
        xlim=(2, 1000),
        ylim=(0, 322),
    )
    ax.axvline(P, color=red, ls=":", lw=1)
    ax.text(96, 290, "85.13 d", color=red)
    u, v = np.loadtxt("rvscan.csv", delimiter=",").T
    c.plot(u, v, color=grey, lw=0.8)
    c.axvline(P, color=red, ls=":")
    c.scatter(P, run(ab, P, phi)[-1], s=42, color=red, zorder=10)
    c.set(
        xscale="log",
        xlabel="Trial period (days)",
        ylabel="Approximate pixel Δχ²",
        title="C   RVS alone has multiple competing peaks",
        xlim=(2, 1000),
        ylim=(0, 33),
    )
    c.text(95, 17, "85.13 d", color=red)
    chi, bb, r = linear(D, P)
    T, d0, h, pf, y, err, n, F = D
    q = 2 * np.pi * T / P
    orbit = y - r - design(D) @ bb[:5]
    for j, col in [(1, blue), (2, teal)]:
        ii = F == j
        b.scatter(
            orbit[ii], (orbit + r)[ii], s=16, color=col, alpha=0.7, label=f"Field {j}"
        )
    b.plot([-0.13, 0.13], [-0.13, 0.13], color=grey, lw=1, ls="--")
    b.set(
        title="B   Projected photocenter motion",
        xlabel="Along-scan orbit prediction (mas)",
        ylabel="Position after baseline subtraction (mas)",
    )
    b.legend(frameon=False, loc="upper left", fontsize=9)
    phase, count, V, L, U = rvbins()
    print("phase bins", np.c_[phase, count, V, L, U])
    g, k = fitK(ab)
    ph = np.linspace(0, 1, 401)
    for amp, center, col, ls, label in [
        (k, g, blue, "-", "RVS at astrometric phase"),
        (12.77, -76.63, teal, "--", "Dark, astrometric scale"),
        (16.57, -74.8, red, ":", "TESS timing scale"),
    ]:
        d.plot(
            ph,
            center + amp * np.cos(2 * np.pi * ph),
            color=col,
            ls=ls,
            lw=1.8,
            label=label,
        )
    good = (L > -130) & (U < -30)
    d.errorbar(
        phase[good],
        V[good],
        yerr=[(V - L)[good], (U - V)[good]],
        fmt="o",
        capsize=3,
        color="#292f36",
        ms=4,
    )
    d.set(
        ylim=(-110, -52),
        xlim=(0, 1),
        title="D   Five constrained phase bins",
        xlabel="Phase from predicted maximum receding velocity",
        ylabel="Barycentric RV (km/s)",
    )
    d.legend(loc="lower left", fontsize=8, frameon=False)
    fig.suptitle(
        "BPS CS 22959-0126   /   Gaia DR4 epoch refit", fontsize=16, fontweight="bold"
    )
    fig.savefig("BPS-orbit.png", dpi=165)
    fig.savefig("orbit.webp", dpi=125, pil_kwargs={"quality": 83})


if __name__ == "__main__":
    profile()
    plot()
