import numpy as np, pandas as pd
from astropy.time import Time
from astropy.timeseries import LombScargle
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares


def bt(t):
    return Time(np.asarray(t) + 2455197.5, format="jd", scale="tcb").tdb.jd - 2457000


t0 = 2306.0382
p0 = 31.108907
C = 299792.458
lam = 846 + 0.025 * np.arange(961)
ca = np.array([850.035, 854.444, 866.452])
dist = abs(lam[:, None] - ca).min(1)
data = np.loadtxt("spectra.csv", delimiter=",")
t = bt(data[:, 0])
Y = data[:, 1:] * 0.0001
Y[Y < -1] = np.nan
groups = np.cumsum(np.r_[0, np.diff(t) > 1.5])
x, *grid = np.loadtxt("models.csv", delimiter=",").T


def tpl(j=1, rot=28, eps=0.6):
    step = C * np.median(np.diff(np.log(x)))
    s = gaussian_filter1d(
        grid[j] - 1, C * np.sqrt(11500.0**-2 - 20000.0**-2) / 2.35482 / step
    )
    if rot > 0:
        q = np.arange(-24, 25) * step / rot
        z = np.maximum(1 - q * q, 0)
        kern = 2 * (1 - eps) * np.sqrt(z) + np.pi / 2 * eps * z
        s = np.convolve(s, kern / kern.sum(), mode="same")
    return CubicSpline(x, s)


def hp(a):
    finite = np.isfinite(a)
    b = np.where(finite, a, 0.0)
    return np.where(
        finite,
        b
        - gaussian_filter1d(b, 15, axis=1)
        / np.maximum(gaussian_filter1d(finite.astype(float), 15, axis=1), 1e-6),
        0,
    )


def xcorr(j=1, rot=28, mask=dist > 1.1):
    # Each spectrum is searched freely. No photometric phases enter this step.
    v = np.arange(-225, 226, 1.0)
    T = hp(tpl(j, rot)(lam / (1 + v[:, None] / C)))[:, mask]
    M = hp(Y)[:, mask]
    cc = (M @ T.T) / np.sqrt((np.isfinite(Y[:, mask]) * 1.0) @ (T * T).T)
    k = cc.argmax(1)
    r = np.arange(len(t))
    l, m, h = (
        cc[r, np.maximum(k - 1, 0)],
        cc[r, k],
        cc[r, np.minimum(k + 1, len(v) - 1)],
    )
    return v[k] + 0.5 * (l - h) / (l - 2 * m + h), cc, v


def model(b, t=t):
    g, K, P, tcon = b
    return g - K * np.sin(2 * np.pi * (t - tcon) / P)


def fit(rv, idx=slice(None), start=None):
    if start is None:
        start = [-12, 75, p0, t0]
    return least_squares(
        lambda b: (rv - model(b))[idx], start, loss="soft_l1", f_scale=5
    ).x


def fm(b):
    return 1.036149e-7 * b[..., 2] * b[..., 1] ** 3


def run():
    rv, cc, v = xcorr()
    f, p = LombScargle(t, rv).autopower(
        minimum_frequency=1 / 1000, maximum_frequency=2, samples_per_peak=30
    )
    pp = 1 / f[p.argmax()]
    X = np.c_[
        np.ones(len(t)),
        np.sin(2 * np.pi * (t - t0) / pp),
        np.cos(2 * np.pi * (t - t0) / pp),
    ]
    g, u, w = np.linalg.lstsq(X, rv, rcond=None)[0]
    b = fit(
        rv, start=[g, np.hypot(u, w), pp, t0 + np.arctan2(w, -u) * pp / (2 * np.pi)]
    )
    print(
        "epochs,groups,peak,power",
        len(t),
        groups.max() + 1,
        pp,
        p.max(),
        "fit gamma K P Tcon f rms",
        b,
        fm(b),
        np.std(rv - model(b)),
    )
    print("RV min,max,max residual", min(rv), max(rv), max(abs(rv - model(b))))
    for per in [p0, p0 / 2]:
        print("period LS power", per, LombScargle(t, rv).power(1 / per))
    for j in range(5):
        vs = xcorr(j)[0]
        sol = fit(vs)
        print("template", j, sol, np.std(vs - model(sol)))
    for k in [
        (dist > 1.1) & (lam < 858),
        (dist > 1.1) & (lam >= 858),
        dist > 1.4,
        (dist > 1.1) & (abs(lam - 860) < 4) & (abs(lam - 860) > 0.6),
    ]:
        vs = xcorr(mask=k)[0]
        sol = fit(vs)
        print(
            "subset",
            k.sum(),
            sol,
            "median abs residual",
            np.median(abs(vs - model(sol))),
        )
    for k in [t < np.median(t), t > np.median(t), np.isfinite(Y).sum(1) > 900]:
        print("time/coverage", k.sum(), fit(rv, k))
    rng = np.random.default_rng(349)
    ix = [np.where(groups == j)[0] for j in np.unique(groups)]
    boots = np.array(
        [
            fit(
                rv,
                np.concatenate([ix[j] for j in rng.integers(len(ix), size=len(ix))]),
                b,
            )
            for _ in range(1500)
        ]
    )
    print(
        "boot P,gamma,K,T and mass by visits (gamma K P T f)",
        np.percentile(np.c_[boots, fm(boots)], [2.5, 16, 50, 84, 97.5], axis=0),
    )
    print(
        "Tcon near Gaia mid-epoch BTJD",
        np.percentile(boots[:, 3] - 46 * boots[:, 2], [16, 50, 84]),
    )
    np.savetxt(
        "rv.csv",
        np.c_[t, rv, model(b), rv - model(b), groups],
        delimiter=",",
        fmt="%.7f",
        header="BTJD,metal_RV,circular_model,residual,group",
    )
    np.savez("rv.npz", rv=rv, b=b, cc=cc, v=v, boots=boots, f=f, p=p)


if __name__ == "__main__":
    run()
