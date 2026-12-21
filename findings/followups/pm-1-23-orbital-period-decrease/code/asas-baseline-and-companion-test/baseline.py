"""Measure ASAS-SN curvature and seasonal offsets.
Flux fits are local about catalog periods. Only the pulsation timing zero point
and pulse shape are allowed to differ by passband. The slope and curvature
are common when the two bands are fit together.
"""

from pathlib import Path
from time import sleep

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from ground import fit, inputs, periods
from targets import ids


def download(star, prod):
    fn = Path(f"{star}_{prod}.csv")
    if fn.exists():
        return
    from asassnV3 import Client

    for i in range(3):
        try:
            lc = Client().star_lc(
                ids[star], product=None if prod == "aperture" else prod
            )
            # Sky Patrol can return only the frozen release after a live-layer timeout.
            live = lc.header.get("live") or {}
            if live.get("status") == "unavailable" and i < 2:
                sleep(2**i)
                continue
            lc.save(str(fn), diagnostics=False)
            return
        except Exception:
            if i == 2:
                raise
            sleep(2**i)


def year(z, star):
    return (
        np.floor(
            (z.bjd.to_numpy() - 2458484.5) / 365.25 + (0 if star == "cas" else 0.5)
        )
        + 2019
    )


def seasonal(star, z, p, design, unc, n):
    # Profile a small shift around the all-season template via its local derivative.
    t = z.bjd.to_numpy()
    u = (t - 2459361.1) / 365.25
    X = design(p)
    d = (X @ p[2:] - z.flux.to_numpy()) / unc
    omega = np.arange(1, n + 1) * 2 * np.pi / (1440 * periods[star])
    deriv = (
        X[:, -n:] @ (p[-2 * n : -n] * omega) - X[:, -2 * n : -n] @ (p[-n:] * omega)
    ) / unc
    rows = []
    season = year(z, star)
    for yr in np.unique(season):
        j = season == yr
        if sum(j) < 25:
            continue
        dx = deriv[j]
        r = least_squares(lambda a, d=d[j], dx=dx: d + dx * a[0], [0], loss="soft_l1")
        score = dx * r.fun / np.hypot(1, r.fun)
        err = np.linalg.norm(
            np.bincount(np.unique(t[j] // 10, return_inverse=True)[1], weights=score)
        ) / np.sum(dx**2 / (1 + r.fun**2) ** 1.5)
        x = np.average(u[j], weights=dx**2)
        rows.append(
            [
                star,
                int(yr),
                sum(j),
                x + 2021.4,
                r.x[0] + p[0] * x + p[1] * x**2,
                r.x[0],
                err,
            ]
        )
    return rows


def main():
    results = []
    annual = []
    for star in ids:
        target = star in ("cas", "pup", "pm")
        n = 4 if star == "pm" else 6
        for prod in ["aperture", "subtracted"]:
            download(star, prod)
            z = inputs(star, prod)
            for band in ["g", "both", "V"] if target else ["g", "both"]:
                m = z if band == "both" else z[z.band == band]

                def record(
                    h=n, flat=False, omit=0, m=m, star=star, prod=prod, band=band
                ):
                    use = m[year(m, star) != omit]
                    result, p, design, unc = fit(star, use, h, flat=flat)
                    results.append(
                        [
                            star,
                            ids[star],
                            prod,
                            band,
                            h,
                            flat,
                            omit,
                            use.bjd.min(),
                            use.bjd.max(),
                            *result,
                        ]
                    )
                    return p, design, unc

                fit_info = record()
                if not target or prod != "aperture" or band == "V":
                    continue
                if band == "g":
                    annual += seasonal(star, m, *fit_info, n)
                record(n - 2)
                record(n + 2)
                record(flat=True)
                for yr in np.unique(year(m, star)):
                    record(omit=int(yr))
    df = pd.DataFrame(
        results,
        columns="star sky_id pipeline band harmonics flat omit min_bjd max_bjd N daybins slope_min_yr q_min_yr2 err1_q err30_q pdot_s_yr err30_s_yr".split(),
    )
    df.to_csv("ground.csv", index=False, float_format="%.12g")
    pd.DataFrame(
        annual, columns="star season n year shift_min residual_min err10_min".split()
    ).to_csv("season.csv", index=False, float_format="%.10g")
    print(
        df[
            (df.pipeline == "aperture")
            & (df.omit == 0)
            & (~df.flat)
            & (df.harmonics == (4 if "pm" in ids else 6))
        ][["star", "band", "N", "q_min_yr2", "pdot_s_yr", "err30_s_yr"]]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
