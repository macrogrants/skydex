"""Search TESS pulse timings for short periodic delays, leaving phase and amplitude free."""

from itertools import product

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.signal import find_peaks

from qlp import load
from timing import estimate, stars


def project(t, X):
    u = t - t.mean()
    return X - X.mean(axis=0) - np.outer(u, u @ X / (u @ u))


def search(data, width, reference):
    span = np.ptp(np.concatenate([t for t, z in data.values()]))

    def terms(freq):
        pairs = []
        for t, z in data.values():
            ang = 2 * np.pi * t[:, None] * freq
            a = project(t, np.cos(ang))
            b = project(t, np.sin(ang))
            pairs.append(
                np.array([(a * a).sum(0), (a * b).sum(0), (b * b).sum(0), z @ a, z @ b])
            )
        return np.array(pairs)

    def solve(arr):
        aa, ab, bb, ac, bc = arr
        det = aa * bb - ab * ab
        c = (bb * ac - ab * bc) / det
        s = (aa * bc - ab * ac) / det
        return c * ac + s * bc, c, s

    def full(f):
        return solve(terms(np.atleast_1d(f)).sum(0))

    freq = np.linspace(1 / 40, 1 / 5, int(np.ceil(0.175 * 20 * span)) + 1)
    grid = terms(freq)
    rss = sum(z @ z for _, z in data.values())

    def optimize(i):
        if i == 0 or i == len(freq) - 1:
            return freq[i]
        return minimize_scalar(
            lambda f: -float(full(f)[0][0]),
            bounds=(freq[i - 1], freq[i + 1]),
            method="bounded",
            options={"xatol": 1e-13},
        ).x

    pow = solve(grid.sum(0))[0]
    peaks = np.unique(np.r_[find_peaks(pow)[0], pow.argmax()])
    peaks = peaks[np.argsort(-pow[peaks])]
    fits = [(str(j + 1), optimize(i)) for j, i in enumerate(peaks[:6])]
    if reference is not None:
        fits.append(("reference", 1 / reference))
    count = 0
    for v in product([-1, 1], repeat=len(data) - 1):
        y = grid.sum(0)
        y[3:] = np.einsum("i,ijk->jk", [1, *v], grid[:, 3:])
        count += int(solve(y)[0].max() >= pow.max() - 1e-6)
    print("sign flips", count, 2 ** (len(data) - 1))
    out = []
    for rank, f in fits:
        power, c, s = full(f)
        sinc = np.sinc(f * width)
        amp = np.hypot(c[0], s[0]) / sinc
        K = amp * 2 * np.pi * 299792.458 * f / 86400
        mass = 1.03615e-7 * K**3 / f
        out.append(
            [
                rank,
                1 / f,
                power[0] / rss,
                amp,
                K,
                mass,
                c[0],
                s[0],
                count,
                2 ** (len(data) - 1),
            ]
        )
    for i, sec in enumerate(data):
        score = solve(grid.sum(0) - grid[i])[0]
        f = freq[score.argmax()]
        val = terms(np.array([f]))
        _, c, s = solve(np.delete(val, i, axis=0).sum(0))
        t, z = data[sec]
        a = 2 * np.pi * t * f
        pred = project(t, (c * np.cos(a) + s * np.sin(a))[:, None]).ravel()
        out.append(
            [
                f"omit_{sec}",
                1 / f,
                1 - np.sum((z - pred) ** 2) / (z @ z),
                np.hypot(c[0], s[0]) / np.sinc(f * width),
                np.nan,
                np.nan,
                c[0],
                s[0],
                np.nan,
                np.nan,
            ]
        )
    return out


def main():
    results = []
    delays = []
    for tic in stars:
        ref = {"445132977": 12.0871, "131251909": 20.2328}.get(tic)
        sid, P, secs = stars[tic]
        for width in [1, 1.5]:
            data = {}
            for sec in secs:
                t, y = load(int(tic), sec)
                t -= 936.875
                u, z = estimate(t, y, P, width).T
                if len(u) < 6:
                    continue
                data[sec] = u, project(u, z[:, None]).ravel()
                delays.extend(
                    [
                        [tic, width, sec, r, h, j]
                        for r, h, j in zip(u, z, data[sec][1], strict=True)
                    ]
                )
            if len(data) < 2:
                continue
            rows = search(data, width, ref)
            print(tic, width, len(data), np.round(rows[0][1:4], 4), flush=True)
            results.extend([[tic, width, *row] for row in rows])
    pd.DataFrame(
        results,
        columns="tic chunk_days rank period_days fraction_removed amplitude_s K_kms mass_func_Msun cos_s sin_s sign_ge sign_total".split(),
    ).to_csv("peaks.csv", index=False, float_format="%.10g")
    pd.DataFrame(
        delays,
        columns="tic chunk_days sector day_from_2017p5 shift_s detrended_s".split(),
    ).to_csv("chunks.csv", index=False, float_format="%.11g")


if __name__ == "__main__":
    main()
