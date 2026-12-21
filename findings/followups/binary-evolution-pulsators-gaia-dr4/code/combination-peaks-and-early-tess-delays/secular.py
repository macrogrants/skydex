"""Check phase curvature in independent TESS return visits."""

import numpy as np
import pandas as pd

from qlp import load
from timing import stars, template, vel


def coefficients(tic, sec, period, correct, days):
    sid, P, _ = stars[tic]
    t, y = load(int(tic), sec)
    x = t - 936.875
    w = 2 * np.pi / period
    if correct:
        vv = vel[vel.gaia_dr4_id == str(sid)]
        u = vv.days_from_j2017p5.to_numpy()
        X = np.c_[
            np.ones(len(u)), template(u, 1 / P)[:, :4], np.cos(w * u), np.sin(w * u)
        ]
        c, s = np.linalg.lstsq(X, vv.rv_kms, rcond=None)[0][-2:]
        x -= (c * np.sin(w * x) - s * np.cos(w * x)) / (w * 299792.458)
    f = 1 / P
    z = template(x, f)
    a = 2 * np.pi * x[:, None] * f * np.array([0.683, 1.683, 0.317, 2.683, 1.317])
    z = np.c_[z, np.cos(a), np.sin(a)]
    for i in np.arange(t.min(), t.max(), days):
        r = (t - i) / days
        hit = (r >= 0) & (r < 1)
        if not hit.any():
            continue
        z = np.column_stack([z, *[hit * (r - 0.5) ** k for k in range(3)]])
    keep = np.ones(len(t), bool)
    for _ in range(4):
        b = np.linalg.lstsq(z[keep], y[keep], rcond=None)[0]
        resid = y - z @ b
        keep = abs(resid) < 5 * 1.4826 * np.median(abs(resid[keep]))
    return t.mean(), b[:14:2] + 1j * b[1:14:2]


def main():
    rows = []
    summary = []
    for tic, period in [("445132977", 12.0871), ("131251909", 20.2328)]:
        sid, P, secs = stars[tic]
        for correct, days in [(True, 3), (True, 5), (False, 3)]:
            t, c = zip(
                *[coefficients(tic, s, period, correct, days) for s in secs],
                strict=True,
            )
            t = np.array(t)
            c = np.array(c)
            delays = (
                np.unwrap(np.angle(c / c[0]), axis=0)
                * P
                * 1440
                / (np.arange(1, 8) * 2 * np.pi)
            )
            x = (t - 2361.1) / 365.25
            for h in [1, 2, 3, 4]:
                v = delays[:, h - 1]
                q, m, b = np.polyfit(x, v, 2)
                r = v - np.polyval([q, m, b], x)
                for s, t0, d, e in zip(secs, t, v, r, strict=True):
                    rows.append([tic, correct, days, h, s, t0, d, e])
                summary.append(
                    [
                        tic,
                        correct,
                        days,
                        h,
                        q,
                        m,
                        q * 120 * P / 365.25,
                        np.sqrt(np.mean(r * r)),
                    ]
                )
    df = pd.DataFrame(
        summary,
        columns="tic rv_correct days harmonic q_min_yr2 slope pdot_s_yr rms_min".split(),
    )
    print(df.round(4).to_string(index=False))
    df.to_csv("secular.csv", index=False, float_format="%.10g")
    pd.DataFrame(
        rows,
        columns="tic rv_correct days harmonic sector btjd delay_min fit_resid_min".split(),
    ).to_csv("phases.csv", index=False, float_format="%.10g")


if __name__ == "__main__":
    main()
