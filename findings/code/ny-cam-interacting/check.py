import numpy as np
import pandas as pd


def triples(b, kind="ap3", dt=2, lo=0.02, hi=0.09):
    d = b[np.isfinite(b[kind])].copy()
    out = []
    for i, r in d.iterrows():
        sub = d[
            (d.name == r["name"]) & (d.epoch == r.epoch) & (abs(d.mjd - r.mjd) < dt)
        ]
        x = sub.wave - r.wave
        a = sub[(x < -lo) & (x > -hi)]
        c = sub[(x > lo) & (x < hi)]
        if not len(a) or not len(c):
            continue
        j = a.wave.idxmax()
        k = c.wave.idxmin()
        p = (r.wave - b.wave[j]) / (b.wave[k] - b.wave[j])
        y = b[kind]
        excess = 100 * (y[i] / ((1 - p) * y[j] + p * y[k]) - 1)
        out.append([i, j, k, p, r["name"], r.obs, r.wave, r.mjd, excess])
    return pd.DataFrame(
        out, columns="i j k p star obs wave mjd excess".split()
    ).sort_values("excess", ascending=False)
