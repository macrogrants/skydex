"""Insert lost flux before detrending with fixed comparison modes and measurement masks."""

import sys
from itertools import product

import h5py
import numpy as np
import pandas as pd

from binning import binflux, hours, out, root
from refit import profile
from scan import search

sys.path.insert(0, str(root))
from search import correct

rng = np.random.default_rng(1661)
trials = []
s = pd.read_csv(root / "sources.csv")
for lo, hi in [(50, 100), (100, 300), (300, 1000)]:
    mask = (
        (s.baseline >= lo)
        & (s.baseline < hi)
        & (s.nobs >= 520)
        & (s.nn_distance > 4)
        & (s.psf_flags == 0)
        & ~s.is_extended
    )
    ids = iter(rng.choice(np.flatnonzero(mask), 3600, replace=False))
    for number, duration, depth in product([1, 2], [1, 2, 4], [0.005, 0.01, 0.02]):
        for k in range(200):
            row = next(ids)
            d = duration / 2 + 1.0
            if number == 1:
                t1 = rng.uniform(d, hours[-1] - d)
                t2 = 0.0
            else:
                period = rng.uniform(
                    max(11, 3 * duration + 0.25), min(16, hours[-1] - 2 * d)
                )
                t1 = rng.uniform(d, hours[-1] - d - period)
                t2 = t1 + period
            trials.append(
                dict(
                    row=row,
                    label=s.label.iat[row],
                    lo=lo,
                    hi=hi,
                    n=number,
                    duration_h=duration,
                    depth=depth,
                    t1=t1,
                    t2=t2,
                )
            )
df = pd.DataFrame(trials).sort_values("row").reset_index(drop=True)
idx = df.row.to_numpy()
with h5py.File(root / "lmc.h5") as h, h5py.File(root / "screen.h5") as g:

    def get(dataset):
        return np.concatenate(
            [
                dataset[i : i + 4096][idx[(idx >= i) & (idx < i + 4096)] - i]
                for i in range(0, len(dataset), 4096)
            ]
        )

    y = get(h["phot/flux"])
    err = get(h["phot/err"])
    keep = np.isfinite(get(g["flux"]))
    y[~keep] = np.nan
    err[~keep] = np.nan
    zp, good, u = [g["epochs/" + k][:] for k in ["scale", "good", "modes"]]
    result = []
    for j in range(0, len(df), 1024):
        sl = slice(j, j + 1024)
        models = np.array(
            [
                profile(hours, v.t1, v.duration_h, 0.12)
                + (profile(hours, v.t2, v.duration_h, 0.12) if v.n == 2 else 0)
                for v in df.iloc[sl].itertuples()
            ]
        )
        signal = (
            models
            * df.depth.to_numpy()[sl, None]
            * s.baseline.to_numpy()[idx[sl], None]
            * zp
        )
        f, _ = correct(y[sl] - signal, err[sl], zp, good, u)
        result.append(binflux(f)[:2])
y, e = [np.vstack(k) for k in zip(*result)]
valid, b, noise, best = search(y, e)
chosen = best[df.n.to_numpy() - 1, np.arange(len(df))]
df["score"] = chosen[:, 0]
df["found_h"] = chosen[:, 1]
df["found2_h"] = chosen[:, 2]
df["hit"] = (
    (df.score >= 6)
    & (abs(df.t1 - df.found_h) < df.duration_h / 2)
    & (abs(df.t2 - df.found2_h) < df.duration_h / 2)
)
df.to_csv(out / "injections.csv", index=False, float_format="%.8g")
table = df.groupby(["lo", "hi", "n", "duration_h", "depth"]).hit.agg(
    ["sum", "count", "mean"]
)
table.to_csv(out / "sensitivity.csv")
print(table["mean"].unstack().to_string())
