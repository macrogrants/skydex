"""Can a common time displacement explain the individual pulsation harmonics?"""

import numpy as np
import pandas as pd

from pulses import project
from qlp import load
from timing import stars, template, vel


def series(tic, width, extras):
    _, P, secs = stars[tic]
    for sec in secs:
        t, y = load(int(tic), sec)
        t -= 936.875
        z = template(t, 1 / P)
        if extras:
            a = (
                2
                * np.pi
                * t[:, None]
                / P
                * np.array([0.683, 1.683, 0.317, 1.317, 2.683])
            )
            z = np.c_[z, np.cos(a), np.sin(a)]
        b = []
        u = []
        for i in np.arange(min(t), max(t), width):
            hit = (t >= i) & (t < i + width)
            if hit.sum() < 40 or np.ptp(t[hit]) < 0.78 * width:
                continue
            x = (t[hit] - i) / width - 0.5
            A = np.c_[z[hit], np.ones_like(x), x, x * x]
            use = np.ones(len(x), bool)
            for _ in range(3):
                beta = np.linalg.lstsq(A[use], y[hit][use], rcond=None)[0]
                r = y[hit] - A @ beta
                use = abs(r) < 5 * 1.4826 * np.median(abs(r[use]))
            b.append(beta[:8:2] + 1j * beta[1:8:2])
            u.append(t[hit].mean())
        if len(b) < 5:
            continue
        u = np.array(u)
        b = np.array(b)
        d = np.angle(b / b.mean(axis=0)) * P * 86400 / (2 * np.pi * np.arange(1, 5))
        a = abs(b) / abs(b).mean(axis=0) - 1
        yield u, project(u, d), project(u, a)


def fit(sets, period):
    w = 2 * np.pi / period
    A = np.vstack([project(u, np.c_[np.cos(w * u), np.sin(w * u)]) for u, d, a in sets])
    return [
        np.linalg.lstsq(A, np.vstack(vec), rcond=None)[0]
        for vec in list(zip(*sets, strict=True))[1:]
    ]


def main():
    rows = []
    peaks = pd.read_csv("peaks.csv", dtype={"tic": str})
    for tic in ["445132977", "131251909", "201252114", "138887802", "53696303"]:
        p0 = (
            peaks[(peaks.tic == tic) & (peaks.chunk_days == 1) & (peaks["rank"] == "1")]
            .iloc[0]
            .period_days
        )
        sid, P, secs = stars[tic]
        v = vel[vel.gaia_dr4_id == str(sid)]
        for width, extra in [(1.5, True), (2.5, True), (1.5, False)]:
            sets = list(series(tic, width, extra))
            for period in [p0] + (
                {"445132977": [12.0871], "131251909": [20.2328]}.get(tic, [])
            ):
                sinc = np.sinc(width / period)
                tau, amp = fit(sets, period)
                tau /= sinc
                amp /= sinc
                t = v.days_from_j2017p5.to_numpy()
                w = 2 * np.pi / period
                K = rms1 = rms0 = np.nan
                if len(t):
                    A = np.c_[np.ones(len(t)), template(t, 1 / P)[:, :4]]
                    D = np.c_[np.cos(w * t), np.sin(w * t)]
                    fitrv = np.linalg.lstsq(np.c_[A, D], v.rv_kms, rcond=None)[0]
                    K = np.linalg.norm(fitrv[-2:])
                    mod = D @ np.array([tau[1, 0], -tau[0, 0]]) * w * 299792.458 / 86400

                    def rms(y, A=A):
                        return np.std(y - A @ np.linalg.lstsq(A, y, rcond=None)[0])

                    rms0 = rms(v.rv_kms)
                    rms1 = rms(v.rv_kms - mod)
                for j in range(4):
                    rows.append(
                        [
                            tic,
                            width,
                            extra,
                            period,
                            j + 1,
                            *tau[:, j],
                            np.linalg.norm(tau[:, j]),
                            np.linalg.norm(amp[:, j]) * 100,
                            K,
                            rms0,
                            rms1,
                        ]
                    )
    df = pd.DataFrame(
        rows,
        columns="tic days extra period harmonic cos_s sin_s amplitude_s fractional_amp_percent rv_K rv_rms_before rv_rms_after".split(),
    )
    df.to_csv("harmonics.csv", index=False, float_format="%.10g")
    print(df[(df.days == 1.5) & df.extra].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
