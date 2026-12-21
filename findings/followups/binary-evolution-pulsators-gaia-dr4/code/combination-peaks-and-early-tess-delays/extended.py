"""Repeat the parent search span and test grouped sign flips of the residuals."""

import numpy as np
import pandas as pd
from ca import cleaned, mask, periods


def independent(n, bound, ids):
    t, w, obs, e = cleaned(n)
    axis = np.arange(-bound, bound + 1, 2.0)
    T = mask(w, axis, 0.048, ids)
    CC = obs @ T.T / np.sqrt((T * T).sum(1))
    rv = axis[CC.argmax(1)]
    return t, rv, 1 / np.hypot(e, 0.06)


def run(n, ids, bound, N):
    t, v, w = independent(n, bound, ids)
    f = np.arange(1 / 300, 1 / 1.5, 1 / 1900 / 6)
    p = t[:, None] * 2 * np.pi * np.array([1, 2]) / periods[n][1]
    B = np.c_[np.ones(len(t)), np.sin(p), np.cos(p)]
    Q = np.linalg.qr(w[:, None] * B)[0]
    v = v * w - Q @ (Q.T @ (v * w))
    a = 2 * np.pi * t[:, None] * f
    Z = np.c_[np.cos(a), np.sin(a)] * w[:, None]
    Z -= Q @ (Q.T @ Z)
    c, s = np.hsplit(Z, 2)
    c /= np.linalg.norm(c, axis=0)
    s -= c * (s * c).sum(0)
    s /= np.linalg.norm(s, axis=0)

    def power(y):
        u = y - Q @ (Q.T @ y)
        return ((c.T @ u) ** 2 + (s.T @ u) ** 2) / (u * u).sum(0)

    S = power(v)
    k = S.argmax()
    rng = np.random.default_rng(168)
    groups = np.unique(np.floor((t + 1000) / 5), return_inverse=True)[1]
    count = 0
    for _ in range(N // 100):
        R = rng.choice([-1.0, 1.0], (groups.max() + 1, 100))
        count += np.sum(power(R[groups] * v[:, None]).max(0) >= S.max() - 1e-9)
    return [
        n,
        "".join(str(i + 1) for i in ids),
        bound,
        len(v),
        1 / f[k],
        S[k],
        groups.max() + 1,
        N,
        count,
    ]


if __name__ == "__main__":
    rows = []
    for n in periods:
        for ids in [[0, 1, 2], [0], [1], [2]]:
            for bound in [160, 250]:
                rows.append(run(n, ids, bound, 3000 if len(ids) == 3 else 0))
    df = pd.DataFrame(
        rows, columns="target lines bound n peak_d power groups trials exceed".split()
    )
    df.to_csv("wide.csv", index=False, float_format="%.10g")
    print(df.round(6).to_string(index=False))
