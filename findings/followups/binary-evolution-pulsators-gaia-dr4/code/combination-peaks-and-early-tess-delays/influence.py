"""Leave each spectrum out and test sensitivity to high-velocity peaks."""

import numpy as np
import pandas as pd
from extended import independent, periods


def peaks(n, t, v, w):
    f = np.arange(1 / 300, 1 / 1.5, 1 / 1900 / 6)
    p = t[:, None] * 2 * np.pi * np.array([1, 2]) / periods[n][1]
    B = np.c_[np.ones(len(t)), np.sin(p), np.cos(p)]
    Q = np.linalg.qr(w[:, None] * B)[0]
    v = v * w - Q @ (Q.T @ (v * w))
    a = 2 * np.pi * t[:, None] * f
    H = np.c_[np.cos(a), np.sin(a)] * w[:, None]
    H -= Q @ (Q.T @ H)
    c, s = np.hsplit(H, 2)
    c /= np.linalg.norm(c, axis=0)
    s -= c * (s * c).sum(0)
    s /= np.linalg.norm(s, axis=0)
    power = ((c.T @ v) ** 2 + (s.T @ v) ** 2) / (v @ v)
    k = power.argmax()
    return 1 / f[k], power[k], power[np.abs(1 / f - periods[n][0]) < 0.1].max()


def main():
    rows = []
    for n in periods:
        for bound in [160, 250]:
            t, v, w = independent(n, bound, [0, 1, 2])
            center = np.median(v)
            mad = np.median(abs(v - center)) * 1.4826
            for mode, r in [
                ("all", v),
                ("ranks", pd.Series(v).rank().to_numpy()),
                ("winsor", np.clip(v, center - 3 * mad, center + 3 * mad)),
            ]:
                for j in range(-1, len(t)):
                    hit = np.arange(len(t)) != j
                    rows.append(
                        [
                            n,
                            bound,
                            mode,
                            t[j] if j >= 0 else np.nan,
                            *peaks(n, t[hit], r[hit], w[hit]),
                        ]
                    )
    df = pd.DataFrame(
        rows, columns="target bound method removed_t peak_d power local_best".split()
    )
    df["near"] = (
        abs(df.peak_d - df.target.map({k: p[0] for k, p in periods.items()})) < 0.10
    )
    print(df[df.removed_t.isna()].round(4).to_string(index=False))
    print(df[df.removed_t.notna()].groupby(["target", "bound", "method"]).near.sum())
    df.to_csv("influence.csv", index=False, float_format="%.10g")


if __name__ == "__main__":
    main()
