"""Search for three calcium absorption lines moving in antiphase.
These template tests are conditional on the primary-star alignment.
"""

import numpy as np
import pandas as pd
from ca import C, cleaned, curves, lines, periods
from scipy.ndimage import gaussian_filter1d


def search(n):
    t, X, p, _, weights, *_ = curves(n)
    rv1 = X @ p
    gamma = p[0]
    orbital = X[:, -2:] @ p[-2:]
    norm = np.linalg.norm(p[-2:])
    t, w, data, err = cleaned(n)
    move = orbital / norm
    keep = np.min(abs(w[:, None] - lines), axis=1) < 0.84
    wave = w[keep]
    y = np.array(
        [np.interp(wave * (1 + v / C), w, z) for v, z in zip(rv1, data, strict=True)]
    )
    rows = []
    for h in [2, 0]:
        phi = 2 * np.pi * t[:, None] / periods[n][1] * np.arange(1, h + 1)
        B = np.c_[np.ones(len(t)), np.cos(phi), np.sin(phi)]
        wt = np.sqrt(weights[:, None])
        Q = np.linalg.qr(wt * B)[0]

        def proj(F, Q=Q):
            F = F * wt
            return F - Q @ (Q.T @ F)

        obs = proj(y)
        # Allow the primary's line depths and centroid errors to change on every visit.
        mean = np.average(y, axis=0, weights=weights)
        modes = np.linalg.qr(np.c_[mean, np.gradient(mean), np.ones_like(mean)])[0]
        for width in [0.04, 0.08]:
            for speed in np.arange(0, 82, 2):
                rv2 = gamma - speed * move
                x = w[None, :] * ((1 + rv1[:, None] / C) / (1 + rv2[:, None] / C))
                pat = np.stack(
                    [np.exp(-0.5 * ((x - line) / width) ** 2) for line in lines]
                )
                pat -= gaussian_filter1d(pat, 12, axis=2)
                pat = pat[:, :, keep]
                for label, tm in zip(
                    ["all", "850", "854", "866"],
                    [np.einsum("i,ijk->jk", np.array([0.6, 1, 1]), pat), *pat],
                    strict=True,
                ):
                    sig = proj(tm)
                    sig -= (sig @ modes) @ modes.T
                    v = (sig * obs).sum(1)
                    d = (sig * sig).sum(1)
                    depth = v.sum() / d.sum()
                    r = v - d * depth
                    clusters = np.unique(np.floor((t + 1000) / 5), return_inverse=True)[
                        1
                    ]
                    error = np.linalg.norm(np.bincount(clusters, weights=r)) / d.sum()
                    rows.append(
                        [n, h, width, speed, label, depth, error, depth / error]
                    )
    return rows


if __name__ == "__main__":
    df = pd.DataFrame(
        search("cas") + search("pup"),
        columns="star pulse_h sigma_nm K2 line depth error z".split(),
    )
    df.to_csv("secondary.csv", index=False, float_format="%.9g")
    q = df[df.line == "all"]
    print(
        q.loc[q.groupby(["star", "pulse_h", "sigma_nm"]).z.idxmax()]
        .round(4)
        .to_string(index=False)
    )
    print(
        df[(df.pulse_h == 2) & (df.sigma_nm == 0.04) & (df.K2.isin([20, 40]))]
        .round(4)
        .to_string(index=False)
    )
