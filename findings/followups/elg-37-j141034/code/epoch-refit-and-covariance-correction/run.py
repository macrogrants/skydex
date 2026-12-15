from refit import work
from epoch import *
from scipy.optimize import brentq
from scipy.integrate import cumulative_trapezoid
from io import BytesIO
from PIL import Image


def recoil(ax):
    mt = m1 + m2
    ain = (mt * (P / 365.25) ** 2) ** (1 / 3)
    rp = ain * (1 - e)
    vp = np.sqrt(G * mt * (1 + e) / rp)

    def systemic(dm):
        pre = np.sqrt(G * (mt + dm) / rp)
        wk = vp - pre
        return wk, (wk * m2 - dm * m1 * pre / (mt + dm)) / mt

    dm0 = brentq(lambda x: systemic(x)[1], 0, e * mt)
    print(
        "a,periastron,vp",
        ain,
        rp,
        vp,
        "zero-kick mass lost and recoil",
        e * mt,
        systemic(e * mt),
        "cancel",
        dm0,
        systemic(dm0),
    )
    dm = np.linspace(0, 1.3, 501)
    w, vs = systemic(dm)
    ax.plot(dm, w, label="Tangential natal kick", color="#186283")
    ax.plot(dm, vs, label="Inner systemic recoil", color="#c34323")
    ax.axhspan(-0.709, 0.709, alpha=0.11, color="grey", label="± present escape scale")
    ax.axhline(0, color="k", lw=0.6)
    ax.legend(fontsize=8)
    ax.set(
        title="D   Circular progenitor at periastron",
        xlabel="Instantaneous mass lost (solar masses)",
        ylabel="Signed velocity (km/s)",
    )
    # Follow the parent outer-orbit selection, improving Kepler convergence.
    for lo, hi in [(500, 20000), (50, 50000)]:
        rng = np.random.default_rng(371)
        N = 180000

        def un():
            return rng.random(N)

        def phase(ec, M):
            E = np.full_like(M, np.pi)
            for _ in range(14):
                E -= (E - ec * np.sin(E) - M) / (1 - ec * np.cos(E))
            return 1 - ec * np.cos(E)

        mu = G * (mt + 0.65)
        A = lo * (hi / lo) ** un()
        ec = 0.7 * un()
        r = A * phase(ec, 2 * np.pi * un())
        vt = np.sqrt(mu * A * (1 - ec**2)) / r
        vr = np.sqrt(np.maximum(0, mu * (2 / r - 1 / A) - vt * vt))
        co = 2 * un() - 1
        az = 2 * np.pi * un()
        ux = np.sqrt(1 - co**2) * np.cos(az)
        uy = np.sqrt(1 - co**2) * np.sin(az)
        M = 2 * np.pi * un()
        proj = np.sqrt(1 - (2 * un() - 1) ** 2)
        vk = np.arange(0, 15.01, 0.25)
        L = []
        for k in vk:
            s = k * m2 / mt
            h2 = r * r * ((vt + s * uy) ** 2 + (s * co) ** 2)
            inv = 2 / r - ((vr + s * ux) ** 2 + h2 / r**2) / mu
            mask = inv > 1e-5
            af = 1 / inv[mask]
            ef = np.sqrt(np.clip(1 - h2[mask] * inv[mask] / mu, 0, 1))
            sepnow = af * phase(ef, M[mask]) * proj[mask]
            L.append(
                np.mean(
                    (af * (1 - ef) > lo / 2)
                    & (sepnow > 0.7 * 11399)
                    & (sepnow < 1.4 * 11399)
                )
                * mask.mean()
                if mask.any()
                else 0
            )
        print("outer only", lo)
        for prior in [
            vk * 0 + 1,
            vk**2 * np.exp(-0.5 * (vk / 3) ** 2),
            vk**2 * np.exp(-0.5 * (vk / 10) ** 2),
        ]:
            cdf = cumulative_trapezoid(prior * L, vk, initial=0)
            print("90,95", np.interp([0.90, 0.95], cdf / cdf[-1], vk))
        np.savetxt(
            root / f"outer{lo}.csv",
            np.c_[vk, L],
            delimiter=",",
            header="kick_kms,selection_fraction",
        )


def blind():
    D = get("A")
    fit, opt, design = solve(D)
    periods = np.geomspace(150, 6000, 500)
    p = min(periods, key=lambda x: np.sum(fit([x, 0, 0])[1] ** 2))
    sol = [opt([p, h, 0.25]) for h in np.arange(0, p, p / 12)]
    vv, (bt, rr) = min(sol, key=lambda z: z[1][1] @ z[1][1])
    print("blind", params(bt, vv), rr @ rr)
    # Equal-weight per transit after binning
    means = np.array([np.mean(D[D[:, -1] == j], axis=0) for j in np.unique(D[:, -1])])
    means[:, 5] = 1
    vv, (bt, rr) = solve(means)[1](vv)
    print("transit", params(bt, vv))
    # Photocenter mass function using interpolated parent approximation
    grid = np.arange(0.30, 0.7801, 0.002)
    lum = 10 ** (
        -0.4
        * (
            np.interp(
                grid,
                [0.30, 0.40, 0.50, 0.55, 0.60, 0.65, 0.70, 0.74, 0.78],
                [10.6, 9.6, 8.5, 7.8, 7.2, 6.6, 6, 5.55, 4.5],
            )
            - (float(a["phot_g_mean_mag"]) - 5 * np.log10(100 / plx) - 0.0036 * 2.74)
        )
    )
    pair = grid[:, None] + grid
    ell = lum[:, None] + lum
    for frac in [ell / (1 + ell), ell]:
        f = (m1 + pair) * abs(pair / (m1 + pair) - frac) ** 3
        f[ell > 1] = 0
        ind = np.unravel_index(f.argmax(), f.shape)
        print("MS fmax", f.max(), grid[list(ind)])
    print("measured f", (axis / plx) ** 3 / (P / 365.25) ** 2)


if __name__ == "__main__":
    blind()
    fig, axs = plt.subplots(2, 2, figsize=(10, 8), layout="constrained")
    work(*axs[0])
    compare(axs[1, 0])
    recoil(axs[1, 1])
    fig.suptitle("ELG-37   /   Gaia DR4 astrometry and formation tests", fontsize=16)
    buf = BytesIO()
    fig.savefig(buf, dpi=160, format="png")
    Image.open(buf).convert("RGB").save(root / "ELG-37.webp", quality=90)
