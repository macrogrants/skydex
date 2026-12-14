"""Post-hoc registration check using only out-of-eclipse images.

Estimate one common offset for both stars with externally constrained TESS
flux ratios. Never fit that offset using the measured eclipse position.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from pixels import (
    SECTORS,
    T0,
    H,
    X,
    Y,
    measure,
    profile,
    read,
    remove_sky,
    response,
    valid,
)
from scipy.optimize import least_squares

# TIC v8 T magnitudes of A, B from MAST.
RATIO = 10 ** (-0.4 * (11.768 - 11.4059))


def register(image, xy, prf, ratio, radius):
    mid = xy.mean(0)
    keep = np.hypot(X - mid[0], Y - mid[1]) < radius

    # Fit the central pixels only. Plane absorbs broad background and wing light.
    def residual(b):
        delta = b[:2]
        scene = prf(*(xy[0] + delta)) + ratio * prf(*(xy[1] + delta))
        model = b[2] * scene + b[3] + b[4] * (X - mid[0]) + b[5] * (Y - mid[1])
        return (image - model)[keep]

    opt = least_squares(
        residual,
        [0, 0, 4000, 200, 0, 0],
        bounds=(
            [-0.5, -0.5, 0, -np.inf, -np.inf, -np.inf],
            [0.5, 0.5, np.inf, np.inf, np.inf, np.inf],
        ),
    )
    assert opt.success
    return opt.x[:2], np.std(opt.fun) / image[keep].max()


def run(cache, out):
    stacks = pd.read_csv(out / "stacks.csv").set_index("sector")
    rows = []
    windows = pd.read_csv(out / "windows.csv")
    controls = []
    for s in SECTORS:
        t, f, xy, det, _ = read(s, cache)
        prf = response(cache, det)
        delta = t - T0
        away = abs(delta - H * np.rint(delta / H)) > 0.17
        image = np.median(f[away], axis=0)
        pos = stacks.loc[s, ["fitx", "fity"]].to_numpy()
        for radius in [1.9, 2.3]:
            for ratio in [0.5, RATIO, 1.0]:
                shift, scatter = register(image, xy, prf, ratio, radius)
                dist = np.linalg.norm(pos - xy - shift, axis=1)
                rows.append([s, away.sum(), radius, ratio, *shift, *dist, scatter])
        ref = next(
            row for row in rows if row[0] == s and row[2] == 1.9 and row[3] == RATIO
        )
        sky = np.argsort(np.median(f, axis=0).ravel())[:12]
        mid = xy.mean(0)
        axis = (xy[1] - xy[0]) / np.linalg.norm(xy[1] - xy[0])
        r = np.hypot(X - mid[0], Y - mid[1])
        cad = np.median(np.diff(t))
        for label, point in zip(["A", "B"], xy + np.array(ref[4:6])):
            p = prf(*point)
            p /= p[r < 1.6].sum()
            for row in windows[
                (windows.sector == s) & (windows.lag_d != 0) & windows.usable
            ].itertuples():
                mask = abs(t - row.btjd) < 0.17
                cube = f[mask]
                x = t[mask] - row.btjd
                assert valid(x, cad) and len(x) == row.npoints
                base = np.median(remove_sky(cube, sky)[:, r < 1.6].sum(1))
                amp = base * (0.055 if row.cycle % 2 else 0.065)
                injected = cube - amp * profile(x, cad)[:, None, None] * p
                depth, shifts, _ = measure(x, cad, injected, sky, r, mid, axis)
                controls.append([s, row.cycle, row.lag_d, label, depth, *shifts])
    ctrl = pd.DataFrame(
        controls,
        columns=[
            "sector",
            "cycle",
            "lag_d",
            "source",
            "depth",
            "shift090",
            "shift115",
            "shift140",
        ],
    )
    ctrl.to_csv(out / "registered_trials.csv", index=False, float_format="%.9f")
    print(ctrl.groupby(["sector", "source"]).shift115.median().unstack().round(4))
    print(
        ctrl.groupby("source")[["shift090", "shift115", "shift140"]].agg(["min", "max"])
    )
    d = pd.DataFrame(
        rows,
        columns=[
            "sector",
            "outside",
            "radius",
            "flux_B_over_A",
            "dx",
            "dy",
            "distance_A",
            "distance_B",
            "residual_over_peak",
        ],
    )
    d.to_csv(out / "registration.csv", index=False, float_format="%.9f")
    print(
        d[(d.flux_B_over_A == RATIO) & (d.radius == 1.9)]
        .round(4)
        .to_string(index=False)
    )
    print("Closer to B:", sum(d.distance_A > d.distance_B), "/", len(d))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
