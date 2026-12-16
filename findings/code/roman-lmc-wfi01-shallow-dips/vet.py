"""Exploratory transit morphology cuts, uncertainty estimates and physical scale checks."""

import h5py
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import scipy.constants as c
from scipy.optimize import least_squares

from binning import hours as t
from binning import out, root
from refit import getmodel, huber


def pick(f):
    cuts = {
        "depth": f.depth.between(0.0001, 0.03),
        "shape": (f.ingress_frac < 0.31) & (f.duration < 5.5),
        "raw": (f.raw_depth / f.depth).between(0.65, 1.4),
        "baseline": (f.margin > 0.5) & (f.trend.abs() < 0.41 * f.depth),
        "residual": (f.resid_dip < 4.5) & (f.resid_peak < 4.5),
        "similarity": f.depth_diff_sigma < 2.5,
        "strength": f.snr_red > 7.5,
        "quality": (f.coverage > 0.78)
        & (f.nn_distance > 3)
        & (f.psf_flags == 0)
        & (f.cover > 0.7)
        & (f.min_points >= 10)
        & (f.wing_frac < 0.1),
        "controls": (f.inst_r < 0.35)
        & (f.local_depth.abs() < 0.2 * f.depth)
        & (f.psf_ratio < 1.5),
    }
    f["failed"] = [
        "|".join(k for k, flag in cuts.items() if not flag[i]) for i in range(len(f))
    ]
    return f


def occult(x, p):
    # Uniform disk with projected separation from a constant-speed chord.
    baseline, slope, k, width, b, *times = p
    z = np.sqrt(
        b * b
        + ((1 + k) ** 2 - b * b)
        * (2 * np.min(abs(x[:, None] - times), axis=1) / width) ** 2
    )
    loss = np.where(z <= 1 - k, k * k, 0.0)
    use = (z > 1 - k) & (z < 1 + k)
    q = z[use]
    ca = np.clip((q * q + 1 - k * k) / (2 * q), -1, 1)
    cb = np.clip((q * q + k * k - 1) / (2 * q * k), -1, 1)
    loss[use] = (np.arccos(ca) + k * k * np.arccos(cb) - q * np.sqrt(1 - ca**2)) / np.pi
    return baseline + slope * (x - 10) - loss


def physical(v, data, rng):
    times = [v.t1] if np.isnan(v.t2) else [v.t1, v.t2]
    ok = np.isfinite(data)
    x = t[ok]
    y = data[ok]
    p = np.array(
        [v.offset, v.trend / 20, v.amplitude, v.duration, v.ingress_frac, *times]
    )
    pred = getmodel(x, p)
    dz = y - pred
    n = len(y)
    # Perturb the native fit by circular, approximately half-hour blocks of residuals.
    bounds = (
        [-1, -0.1, 0, 0.25, 0.025, *[q - 0.8 for q in times]],
        [1, 0.1, 0.15, 7, 0.5, *[q + 0.8 for q in times]],
    )
    draws = []
    for _ in range(120):
        inds = (rng.integers(n, size=((n + 13) // 14, 1)) + np.arange(14)).ravel()[
            :n
        ] % n
        yp = pred + dz[inds]
        res = least_squares(
            lambda p: (getmodel(x, p) - yp) / v.noise,
            p,
            bounds=bounds,
            loss="huber",
            f_scale=2.5,
            max_nfev=40,
            ftol=2.0e-6,
        )
        l = res.x
        draws.append([l[2] / (1 + l[0]), l[3], l[5]])
    lo, hi = np.percentile(draws, [16, 84], axis=0)
    results = []
    for impact in [0.05, 0.55, 0.84]:
        start = np.array(
            [v.offset, v.trend / 20, np.sqrt(v.amplitude), v.duration, impact, *times]
        )
        results.append(
            least_squares(
                lambda q: (occult(x, q) - y) / v.noise,
                start,
                loss="huber",
                f_scale=2.5,
                bounds=(
                    [-1, -0.1, 0.001, 0.25, 0, *[q - 0.8 for q in times]],
                    [1, 0.1, 0.4, 7, 0.999, *[q + 0.8 for q in times]],
                ),
            )
        )
    fit = min(results, key=lambda z: z.cost)
    # Compare a sinusoid plus linear baseline with the same native noise scale.
    freq = np.linspace(1 / 50, 1 / 1.5, 300)

    def wave(freq):
        X = np.column_stack(
            [
                np.ones(n),
                x - 10,
                np.cos(2 * np.pi * freq * x),
                np.sin(2 * np.pi * freq * x),
            ]
        )
        return huber((X @ np.linalg.lstsq(X, y, rcond=None)[0] - y) / v.noise)

    loss = np.array([wave(f) for f in freq])
    return dict(
        dep16=lo[0],
        dep84=hi[0],
        dur16=lo[1],
        dur84=hi[1],
        t16=lo[2],
        t84=hi[2],
        uniform_k=fit.x[2],
        uniform_duration=fit.x[3],
        uniform_delta=2 * fit.cost - huber(dz / v.noise),
        sine_minus_uniform=loss.min() - 2 * fit.cost,
    )


def run():
    f = pick(pd.read_csv(out / "native_fits.csv"))
    f.to_csv(out / "vetting.csv", index=False, float_format="%.10g")
    sel = f[f.failed == ""].copy()
    print(sel.groupby("kind").size(), flush=True)
    sel = sel[sel.kind.isin(["single", "pair"])].sort_values("snr_red", ascending=False)
    px = pd.read_csv(out / "pixel_checks.csv")
    sel = sel.merge(px, how="left", on=["label", "kind"])
    cat = pq.read_table(
        next(root.glob("*_cat.parquet")), columns=["label", "psf_flux"]
    ).to_pandas()
    sel = sel.merge(cat, on="label")
    sel["ab"] = 31.4 - 2.5 * np.log10(sel.psf_flux)
    for T in [6000, 10000, 15000]:
        nu = c.c / 1.46e-6
        fj = (
            np.pi
            * 2
            * c.h
            * nu**3
            / c.c**2
            / np.expm1(c.h * nu / (c.k * T))
            * (71492000 / (49590 * c.parsec)) ** 2
            * 1.0e35
        )
        sel["rj_" + str(T)] = np.sqrt(sel.psf_flux * sel.depth / fj)
    sel["flags"] = [
        "|".join(
            k
            for k, m in [
                ("offset", q.px_offset > 0.25),
                ("no_pixel_check", np.isnan(q.px_offset)),
                ("extended", q.is_extended),
                ("long_duty", q.duration > 0.25 * (q.t2 - q.t1)),
                ("weak_flat", q.tri_delta < 4),
            ]
            if m
        )
        or "none"
        for q in sel.itertuples()
    ]
    rng = np.random.default_rng(1661)
    with h5py.File(root / "screen.h5") as g:
        fits = [
            physical(q, g["flux"][q.row].astype(float) / q.baseline - 1, rng)
            for q in sel.itertuples()
        ]
    sel = pd.concat([sel, pd.DataFrame(fits)], axis=1)
    order = "label kind ra dec t1 t2 mjd1 mjd2 depth dep16 dep84 duration dur16 dur84 flags snr_red px_offset ab rj_6000 rj_10000 rj_15000".split()
    sel = sel[order + [k for k in sel if k not in order]]
    sel.to_csv(out / "shortlist.csv", index=False, float_format="%.11g")
    print(
        sel[
            [
                "label",
                "kind",
                "depth",
                "duration",
                "rj_10000",
                "flags",
                "uniform_delta",
                "sine_minus_uniform",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    run()
