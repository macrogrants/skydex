"""Free period search of per-visit Ca II velocities and controls."""

import numpy as np
import pandas as pd
from ca import curves, periods
from scipy.signal import find_peaks


def scan(t, r, w, P, seed=47, ntrial=0):
    freq = np.arange(1 / 40, 1 / 5, 1 / (12 * np.ptp(t)))
    a = t[:, None] * 2 * np.pi / P * np.array([1, 2])
    B = np.c_[np.ones(len(t)), np.cos(a), np.sin(a)]
    Q = np.linalg.qr(B * w[:, None])[0]
    phi = t[:, None] * 2 * np.pi * freq
    H = np.c_[np.cos(phi), np.sin(phi)] * w[:, None]
    H -= Q @ (Q.T @ H)
    c, s = np.hsplit(H, 2)
    c /= np.linalg.norm(c, axis=0)
    s -= c * (c * s).sum(0)
    s /= np.linalg.norm(s, axis=0)
    residual = r * w - Q @ (Q.T @ (r * w))

    def power(Y):
        V = Y - Q @ (Q.T @ Y)
        return ((c.T @ V) ** 2 + (s.T @ V) ** 2) / (V**2).sum(0)

    A = power(residual)
    k = find_peaks(A)[0]
    k = k[np.argsort(-A[k])][:4]
    rng = np.random.default_rng(seed)
    n = 0
    for j in range(0, ntrial, 100):
        test = np.stack(
            [rng.permutation(residual) for _ in range(min(100, ntrial - j))], 1
        )
        n += np.sum(power(test).max(axis=0) >= A.max())
    return [(1 / freq[i], A[i]) for i in k], n


def main():
    out = []
    visits = []
    for name, (P, pulse) in periods.items():
        for sigma in [0.048, 0.032, 0.065]:
            t, X, p, _, wt, CC, axis, _ = curves(name, sigma)
            for bound in [160, 250]:
                choices = abs(axis) <= bound
                imax = np.argmax(CC[:, choices], axis=1) + np.where(choices)[0][0]
                r = axis[imax]
                if sigma == 0.048 and bound == 160:
                    visits.extend(
                        [
                            [name, u, z, v, w]
                            for u, z, v, w in zip(t, r, X @ p, wt, strict=True)
                        ]
                    )
                for use in ["noise", "equal"]:
                    w = np.sqrt(wt) if use == "noise" else np.ones(len(t))
                    N = (
                        2000
                        if sigma == 0.048 and bound == 160 and use == "noise"
                        else 0
                    )
                    found, c = scan(t, r, w, pulse, ntrial=N)
                    out.append([name, sigma, bound, use, N, c, *np.ravel(found)])
    df = pd.DataFrame(
        out,
        columns="target sigma bound weighting trials exceed peak1 pow1 peak2 pow2 peak3 pow3 peak4 pow4".split(),
    )
    df.to_csv("scan.csv", index=False, float_format="%.9g")
    pd.DataFrame(
        visits, columns="target t_day velocity_peak velocity_fit weight".split()
    ).to_csv("velocities_new.csv", index=False, float_format="%.10g")
    print(df.iloc[:, :10].round(5).to_string(index=False))


if __name__ == "__main__":
    main()
