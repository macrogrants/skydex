"""Allow every power source to heat thinning dust using identical opacity evolution."""

import argparse
import os

for env in ("OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[env] = "1"
from compact import fit
import numpy as np
import pandas as pd
from thermal import base
from concurrent.futures import ProcessPoolExecutor


def test(args):
    g, e, m, n = args
    out = list(fit(g, e, m, n, None, ["radial", "steady", "delayed", "contract", "prompt"]))
    for tau in [0.3, 1, 3, 5, 7, 10, 15, 20, 30, 50, 70, 100, 150, 300, 500]:
        out.extend(fit(g, e, m, n, tau, ["contract", "delayed", "prompt"]))
    return pd.DataFrame(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--all", action="store_true", help="Also run sensitivity and withheld-data cases"
    )
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    jobs = [
        (g, e, mode, 72 if mode == "fine" else 45)
        for g, e in [(253, 2008.5), (3621, 2007.0)]
        for mode in (
            [
                "fine",
                "base",
                "forecast",
                "simple",
                "dropWISE",
                "halfWebb",
                "partialK",
                "broad",
                "noChange",
                "feature",
                "long",
                "omitNear",
                "omitSpitzer",
                "omitWebb1",
            ]
            if g == 253
            else [
                "fine",
                "base",
                "late",
                "forecast",
                "halfWebb",
                "long",
                "omitNear",
                "omitSpitzer",
            ]
        )
    ]
    jobs += [
        (253, 2007.0, "base", 45),
        (253, 2009.5, "base", 45),
        (3621, 2004.6, "base", 45),
        (3621, 2008.15, "base", 45),
    ]
    if not args.all:
        jobs = [j for j in jobs if j[2] == "fine"]
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        d = pd.concat(ex.map(test, jobs), ignore_index=True)
    d["tau"] = np.where(d.law == "radial", d.scale, d.tau.fillna(np.inf))
    key = ["galaxy", "event", "mode", "law"]
    best = d.loc[d.groupby(key).score.idxmin()].set_index(key).sort_index()
    if len(best) != 5 * len(jobs):
        raise ValueError("Missing fit")
    print(
        best.reset_index()
        .pivot(index=key[:-1], columns="law", values="score")
        .round(4)
        .to_string()
    )
    files = [
        base / "heating.csv",
        base.parents[1]
        / "followups"
        / "ngc-3621-hsc-44261340-fade"
        / "code"
        / "recovery-and-infrared-astrometry"
        / "heating.csv",
    ]
    for galaxy, source in zip([253, 3621], files):
        if not source.is_file():
            print(f"NGC {galaxy} scores computed. Comparison table unavailable.")
            continue
        scores = best.loc[[galaxy]]
        ref = pd.read_csv(source).set_index(key).loc[scores.index]
        for col in ["score", "held", "initial_heat", "heat2024", "futureF770W"]:
            np.testing.assert_allclose(scores[col], ref[col], rtol=1e-5, atol=1e-6)
        print(
            f"NGC {galaxy} · {len(scores)} fits agree with the published scores, absorbed power and 7.7 micron forecasts."
        )
