"""Overlay the direct Ca II solutions on along-scan positions. The mass of the primary remains an input."""

import numpy as np
import pandas as pd
from orbit import analysis, ellipse, pre, profile
from scipy.optimize import brentq


def main():
    data = pd.read_csv("calcium.csv")
    rows = []
    for n in ["cas", "pup"]:
        a = np.array(
            [
                [float(v) for k, v in row.items() if k != "gaia_dr4_id"]
                for row in analysis.rd("positions.csv")
                if row["gaia_dr4_id"] == (analysis.S1 if n == "cas" else analysis.S2)
            ]
        )
        r = data[data.target == n].iloc[0]
        P = r.period
        K = r.K
        f = analysis.fm(P, K, 0)
        for style in ["normal", "basic", "angles"]:
            R, W, p, s = pre(a, style)
            x, z = ellipse(R[:, 0], P, 0, 0, np.arctan2(-r.s, r.c))
            for frac in [1, 0.75, 0.5]:
                profiles = np.array(
                    profile(
                        R,
                        W,
                        style,
                        x,
                        z,
                        K * P * 86400 / (2 * np.pi * 149597870.7) * frac,
                    )
                )
                angles = profiles[:, 0]
                incl = np.minimum(angles, 180 - angles)
                delta = profiles[:, 3]
                best = incl[delta.argmin()]
                inside = incl[delta < delta.min() + 4]
                for m in [0.25, 0.65]:

                    def solve(i, m=m, f=f):
                        return brentq(
                            lambda v: (
                                v**3 * np.sin(np.deg2rad(i)) ** 3 / (v + m) ** 2 - f
                            ),
                            0.001,
                            500,
                        )

                    M = solve(best)
                    rows.append(
                        [
                            n,
                            style,
                            K,
                            frac,
                            f,
                            delta.min(),
                            best,
                            inside.min(),
                            inside.max(),
                            m,
                            M,
                            K * m / M,
                            solve(90),
                        ]
                    )
    df = pd.DataFrame(
        rows,
        columns="target style K retained f delta_chi2 inclination lo4 hi4 assumed_m1 companion expected_k2 edge_on_m2".split(),
    )
    df.to_csv("masses.csv", index=False, float_format="%.9g")
    print(df[df["style"] == "normal"].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
