from astro import *
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize

z = np.load("rvs.npz")
w = z["wave"]
t = z["obs_time_rv"] - ref
N = len(t)
clean = z["deblended_ccds"] == 0
vel = np.arange(-210, 41, 1.0)


def calc(temp="-0.25", sigma=11, band="full", order=2):
    u = w - 8580
    d = np.min(abs(w[:, None] - [8498.0, 8542.0, 8662.1]), axis=1)
    mask = abs(u) < 106
    if band == "Ca":
        mask &= d < 4.0
    if band == "other":
        mask &= d > 4.0
    if type(band) == int:
        mask &= abs(w - [8498.0, 8542.0, 8662.1][band]) < 5
    if temp == "Ca":
        m = sum(
            -r
            * np.exp(
                -0.5 * ((w[None, :] - l * (1 + vel[:, None] / 299792.458)) / 0.5) ** 2
            )
            for r, l in zip([0.6, 1, 0.8], [8500.36, 8544.44, 8664.52])
        )
    else:
        h = np.load("t" + temp + ".npz")
        vv = h["v"]
        g = gaussian_filter1d(
            h["f"] - 1, sigma / (299792.458 * np.diff(np.log(vv)).mean())
        )
        m = CubicSpline(vv, g)(w[None, :] / (1 + vel[:, None] / 299792.458))
    a = []
    b = []
    for y, e in zip(z["flux"], z["flux_error"]):
        ok = mask & np.isfinite(y + e) & (e > 0)
        W = 1 / e[ok]
        P = np.linalg.qr(
            np.vander((u[ok] - u[ok].mean()) / 100, order + 1) * W[:, None]
        )[0]
        Y = y[ok] * W
        M = m[:, ok] * W
        a.append(M @ (Y - P @ (P.T @ Y)))
        b.append(np.sum(M * M, axis=1) - np.sum((M @ P) ** 2, axis=1))
    return np.stack([a, b])


def interp(ab, v):
    j = np.arange(N)
    pos = v - vel[0]
    k = np.clip(pos.astype(int), 1, len(vel) - 3)
    h = pos - k
    f = ab[:, j, k]
    return f + 0.5 * h * (
        ab[:, j, k + 1]
        - ab[:, j, k - 1]
        + h * (ab[:, j, k + 1] + ab[:, j, k - 1] - 2 * f)
    )


def power(ab, v, sel=1):
    a, b = np.sum(interp(ab, v) * sel, axis=-1)
    return max(a, 0) ** 2 / b


def run(ab, P, phi, sel=1):
    c = np.cos(2 * np.pi * t / P + np.deg2rad(phi))
    s = np.sin(2 * np.pi * t / P + np.deg2rad(phi))

    def ll(x):
        return -power(
            ab,
            x[0]
            + (x[1] * c if len(x) > 1 else c * 0)
            + (x[2] * s if len(x) > 2 else 0),
            sel,
        )

    sols = []
    for j in range(3):
        seeds = [[-83, k, 0][: j + 1] for k in ([0] if not j else [-15, 0, 15])]
        ans = min(
            (
                minimize(
                    ll,
                    seed,
                    bounds=[(-120, -45), (-45, 45), (-45, 45)][: j + 1],
                    method="L-BFGS-B",
                )
                for seed in seeds
            ),
            key=lambda q: q.fun,
        )
        sols.append(ans)
    h = sols[1].x
    v = h[0] + h[1] * c
    a, b = np.sum(interp(ab, v) * sel, axis=-1)
    return np.r_[
        -sols[0].fun,
        h,
        a / b,
        sols[0].fun - sols[1].fun,
        sols[2].x,
        sols[0].fun - sols[2].fun,
    ]


if __name__ == "__main__":
    P, a, i, O, phi = fit(data(), 84, 86)[:5]
    print("power0, gamma K scale improvement, free gamma C S improvement")
    for name, sig, band in [
        ("-0.25", 11, "full"),
        ("-0.75", 11, "full"),
        ("Ca", 11, "Ca"),
        ("-0.25", 11, "Ca"),
        ("-0.25", 11, "other"),
        ("-0.25", 8, "full"),
        ("-0.25", 15, "full"),
    ] + [("-0.25", 11, k) for k in range(3)]:
        ab = calc(name, sig, band)
        print(name, sig, band, run(ab, P, phi).round(2))
        if band == "full" and sig == 11 and name == "-0.25":
            np.save("ab", ab)
            for sel in [
                clean,
                t < 0,
                t > 0,
                np.arange(N) % 2 == 0,
                np.arange(N) % 2 == 1,
            ]:
                print(sum(sel), run(ab, P, phi, sel).round(2))
