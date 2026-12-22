from orbit import *
from scipy.optimize import brentq

z = np.load("rv.npz")
b = z["b"]
rv = model(b)
ph = (t - b[-1]) / b[2] % 1
s = np.sin(2 * np.pi * ph)
X = np.c_[s, np.cos(2 * np.pi * ph), np.ones_like(s)]


def rotation(j, R, region):
    # Gaussian resolving power plus linear limb-darkened rotation
    step = C * np.median(np.diff(np.log(x)))
    flux = gaussian_filter1d(
        grid[j] - 1, C * np.sqrt(R**-2 - 20000.0**-2) / 2.35482 / step
    )
    D = hp(Y)[:, region]
    l = np.arange(-24, 25) * step
    depths = []
    loss = []
    for w in np.arange(0, 46, 1):
        u = np.maximum(1 - (l / max(w, 0.1)) ** 2, 0)
        ker = 0.8 * np.sqrt(u) + 0.3 * np.pi * u
        template = CubicSpline(x, np.convolve(flux, ker / ker.sum(), mode="same"))
        a = hp(template(lam / (1 + rv[:, None] / C)))[:, region] * np.isfinite(
            Y[:, region]
        )
        scale = np.sum(D * a) / np.sum(a * a)
        depths.append(scale)
        loss.append(np.sum((D - scale * a) ** 2, axis=1))
    return np.array(loss), np.array(depths)


def moment(data, width=240):
    # Linear first-moment proxy using mean line area (not a velocity estimator for a star).
    out = []
    for c in ca:
        u = (lam / c - 1) * C - b[0]
        k = abs(u) < width
        r = data[:, k]
        out.append(np.nansum(r * u[k], axis=1) / np.nanmean(np.nansum(r, axis=1)))
    return np.array(out).T


def roche(q):
    return 0.49 * q ** (2 / 3) / (0.6 * q ** (2 / 3) + np.log1p(q ** (1 / 3)))


def run():
    rng = np.random.default_rng(320)
    mask = (dist > 1.1) & (abs(lam - 859.84) > 0.45)
    for j, R, m in [
        (1, 11500, mask),
        (0, 11500, mask),
        (2, 11500, mask),
        (1, 10000, mask),
        (1, 13000, mask),
        (1, 11500, mask & (lam < 858)),
        (1, 11500, mask & (lam >= 858)),
    ]:
        loss, d = rotation(j, R, m)
        k = loss.sum(1).argmin()
        if j == 1 and R == 11500 and m.sum() == mask.sum():
            best = k
            depth = d[k]
            wt = rng.multinomial(
                groups.max() + 1,
                np.ones(groups.max() + 1) / (groups.max() + 1),
                size=3000,
            )[:, groups]
            print(
                "width conditional bootstrap",
                np.percentile((wt @ loss.T).argmin(1), [2.5, 16, 50, 84, 97.5]),
            )
        print("model,R,Nbin,rotation,scale", j, R, m.sum(), k, round(d[k], 3))
    q = tpl(1, best)(lam / (1 + rv[:, None] / C))
    # Synthetic stationary profile plus moving absorption, no imposed emission motion
    amps = []
    for f in [0, 0.2, depth, 0.5]:
        residual = Y - f * q
        mock = np.nanmean(residual, axis=0)[None, :] + f * q
        mock[~np.isfinite(Y)] = np.nan
        for d in [residual, mock]:
            A = np.linalg.lstsq(X, moment(d), rcond=None)[0][0]
            amps.append(A)
            print(
                "scale, sine coefficients",
                round(f, 3),
                "corrected" if d is residual else "fixed+absorption",
                A.round(2),
            )
    print(
        "e proxy",
        np.linalg.lstsq(
            np.c_[X, np.sin(4 * np.pi * ph), np.cos(4 * np.pi * ph)],
            z["rv"],
            rcond=None,
        )[0],
    )
    print("f, asini", fm(b), b[1] * b[2] * 86400 / 2 / np.pi / 695700)
    for md in [0.4, 0.6, 1.0, 5.0822]:
        print(
            "donor,Mmin", md, brentq(lambda a: a**3 / (a + md) ** 2 - fm(b), 0.01, 30)
        )
    for w in [14, best, 22]:
        ratio = brentq(lambda a: (1 + a) * roche(a) - w / b[1], 0.001, 3)
        hot = 5
        si = (fm(b) * (1 + ratio) ** 2 / hot) ** (1 / 3)
        print(
            "sync w q M_d if 5, i, R",
            w,
            ratio,
            ratio * hot,
            np.degrees(np.arcsin(si)),
            w * b[2] * 86400 / 2 / np.pi / 695700 / si,
        )
        print(
            "intrinsic A2 leading; x0.4",
            1.3 * roche(ratio) ** 3 / ratio * si**2 * 100,
            1.3 * roche(ratio) ** 3 / ratio * si**2 * 40,
        )
    print(
        "A2 upper for fixed XP mass/radius and arbitrary point mass, alpha=2",
        2 * (5.3552 / (4.2083 * b[2] ** (2 / 3))) ** 3 / 5.0822 * 100,
    )
    np.savez("physics.npz", depth=depth, best=best, amps=amps, q=q)


if __name__ == "__main__":
    run()
