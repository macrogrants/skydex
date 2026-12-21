import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.signal import find_peaks

F = 0.7918853
secs = [6, 7, 33, 87, 110]


def basis(t, nh=6):
    a = 2 * np.pi * F * t[:, None] * np.arange(1, nh + 1)
    return np.c_[np.cos(a), np.sin(a)]


def fit(one, ap=1, win=3, nh=6, trim=0.25):
    d = fits.getdata(f"pm_s{one}.fits")
    t = d["TIME"]
    fl = d["FLUX"].astype(float)
    q = d["QUALITY"]
    k = (q == 0) & np.isfinite(t) & np.isfinite(fl).all((1, 2))
    t = t[k]
    fl = fl[k]
    bkg = np.nanpercentile(fl.reshape(len(t), -1), 20, axis=1)
    y = (
        fl[:, 6 - ap : 7 + ap, 6 - ap : 7 + ap].sum(axis=(1, 2))
        - (2 * ap + 1) ** 2 * bkg
    )
    k = np.ones(len(t), bool)
    for gap in np.r_[t[0], t[1:][np.diff(t) > 0.5]]:
        k &= ~((t >= gap) & (t < gap + trim))
    y = y[k]
    t = t[k]
    x = basis(t, nh)
    z = []
    for b in np.array_split(np.arange(len(t)), np.where(np.diff(t) > 0.5)[0] + 1):
        for r in np.array_split(b, max(1, int(np.round(np.ptp(t[b]) / win)))):
            for p in range(3):
                v = np.zeros(len(t))
                v[r] = ((t[r] - np.mean(t[r])) / win) ** p
                z.append(v)
    A = np.c_[x, np.array(z).T]
    keep = np.isfinite(y)
    for _ in range(4):
        b = np.linalg.lstsq(A[keep], y[keep], rcond=None)[0]
        resid = y - A @ b
        keep = abs(resid) < 5 * 1.4826 * np.median(abs(resid[keep]))
    b = b[: 2 * nh]
    phase = np.arange(20000) / 20000
    m = basis(phase / F, nh) @ b
    v = find_peaks(-np.tile(m, 3), distance=6000)[0]
    v = v[(v >= len(m)) & (v < 2 * len(m))] - len(m)
    v = v[np.argsort(m[v])[:2]]
    return (
        np.mean(t),
        b[:nh] + 1j * b[nh:],
        phase[v],
        np.asarray(m[v]),
        np.std(resid[keep]),
        t[keep],
        y[keep],
        A[keep],
    )


def resample(result, rng, N=2000):
    # One random sign per nominal orbital cycle within a sector. Use the
    # fitted residuals, retaining correlation within blocks and across harmonics.
    _, _, dip, _, _, t, y, A = result
    groups = np.floor((t - t.min()) * F).astype(int)
    inverse = np.linalg.pinv(A)
    best = inverse @ y
    r = y - A @ best
    influence = np.zeros((groups.max() + 1, 12))
    np.add.at(influence, groups, inverse[:12].T * r[:, None])
    beta = best[:12] + rng.choice([-1, 1], size=(N, len(influence))) @ influence
    z = beta[:, :6] + 1j * beta[:, 6:]
    # Track each local minimum starting at its own nominal phase.
    phi = np.broadcast_to(dip, (N, 2)).copy()
    k = np.arange(1, 7) * 2 * np.pi
    for _ in range(6):
        value = z[:, None, :] * np.exp(-1j * phi[:, :, None] * k)
        first = (value * (-1j * k)).real.sum(2)
        second = -(value * k**2).real.sum(2)
        phi -= np.clip(first / second, -0.015, 0.015)
    if (second <= 0).any() or (abs(phi - dip) > 0.10).any():
        raise ValueError("lost minimum")
    return z, phi


def run(ap, win, nh, trim):
    a = [fit(i, ap, win, nh, trim) for i in secs]
    t = np.array([j[0] for j in a])
    x = (t - t.mean()) / 365.25
    c = np.array([j[1] for j in a])
    dips = np.array([j[2] for j in a])

    def measures(c, dips):
        delay = (
            np.angle(c[..., :2] / c[:1, ..., :2])
            / (2 * np.pi * F * np.arange(1, 3))
            * 1440
        )
        diptime = ((dips - dips[:1] + 0.5) % 1 - 0.5) * 1440 / F
        return np.concatenate([delay, diptime], axis=-1)

    D = measures(c, dips)
    q = np.polyfit(x, D, 2)[0]
    rows = []
    series = []
    pct = np.full((3, 4), np.nan)
    if (ap, win, nh, trim) == (1, 3, 6, 0.25):
        rng = np.random.default_rng(1729)
        z, d = zip(*[resample(j, rng) for j in a], strict=True)
        sample = measures(np.array(z), np.array(d))
        Q = np.tensordot(
            np.linalg.pinv(np.c_[x * x, x, np.ones_like(x)])[0], sample, axes=(0, 0)
        )
        pct = np.percentile(Q, [2.5, 50, 97.5], axis=0)
        print(
            "paired difference q percentiles",
            np.percentile(Q[:, 2] - Q[:, 3], [2.5, 50, 97.5]),
        )
        for i, s in enumerate(secs):
            series.append([s, t[i], *D[i], *np.std(sample[i], axis=0), *abs(c[i, :2])])
    for i, what in enumerate(["f", "2f", "deep", "shallow"]):
        rows.append([2 * ap + 1, win, nh, trim, what, q[i], *pct[:, i]])
    return rows, series


if __name__ == "__main__":
    rows = []
    series = []
    for params in [
        (1, 3, 6, 0.25),
        (0, 3, 6, 0.25),
        (2, 3, 6, 0.25),
        (1, 5, 6, 0.5),
        (1, 3, 4, 0.25),
        (1, 4, 8, 0),
    ]:
        r, s = run(*params)
        rows += r
        series += s
    df = pd.DataFrame(
        rows,
        columns="width_px days harmonics trim marker q_min_yr2 p025 p50 p975".split(),
    )
    df.to_csv("markers.csv", index=False, float_format="%.9g")
    print(df.round(3).to_string(index=False))
    pd.DataFrame(
        series,
        columns="sector btjd f_min f2_min deep_min shallow_min f_err f2_err deep_err shallow_err f_amp f2_amp".split(),
    ).to_csv("marker_times.csv", index=False, float_format="%.10g")
