"""Recalculate the finding offline. Run with Python 3, without -O."""

from pathlib import Path
import os
import numpy as np
import pandas as pd
from astropy.time import Time
from check import triples
from orbit import solve


def selected(b, d, **kw):
    z = triples(b, **kw).reset_index(drop=True)
    z["rank"] = z.index + 1
    line = {5: 4.05226, 6: 4.65378}[d]
    return z, z[
        (z.star == "target") & (abs(z.wave - line) < b.width.to_numpy()[z.i] / 2)
    ].sort_values("mjd")


def infrared():
    wide = pd.read_csv("field-results.csv", dtype={"cc_flags": str})
    wide["check"] = 100 * (
        wide.F / ((1 - wide.p) * wide.left + wide.p * wide.right) - 1
    )
    np.testing.assert_allclose(wide.check, wide.excess, atol=1e-7)
    peaks = []
    for d in (5, 6):
        b = pd.read_csv(f"d{d}.csv")
        z, s = selected(b, d)
        assert len(s) == {5: 2, 6: 4}[d]
        print(
            "D",
            d,
            "valid / total",
            b.groupby("name").ap3.agg(["count", "size"]).T.to_string(),
            " eligible",
            len(z),
        )
        print(
            "Line-adjacent target samples including missing anchors and rejected boxes"
        )
        print(
            b[
                (b.name == "target")
                & (abs(b.wave - {5: 4.05226, 6: 4.65378}[d]) < b.width / 2)
            ][["obs", "wave", "x", "y", "ap3", "flags"]].round(4)
        )
        control = z[z.star != "target"].excess
        print(
            "Comparison stars: n, maximum, scaled MAD",
            len(control),
            control.max(),
            1.4826 * (control - control.median()).abs().median(),
        )
        for u in s.itertuples():
            q = b[
                (b.name == "target")
                & (b.epoch == b.epoch[u.i])
                & (abs(b.mjd - u.mjd) < 2)
                & b.ap3.notna()
            ]
            delta = q.wave - u.wave
            alternatives = [
                100
                * (b.ap3[u.i] / np.interp(u.wave, [l.wave, r.wave], [l.ap3, r.ap3]) - 1)
                for l in q[(delta < -0.02) & (delta > -0.09)].itertuples()
                for r in q[(delta > 0.02) & (delta < 0.09)].itertuples()
            ]
            print(
                "All allowed pairs",
                u.obs,
                len(alternatives),
                min(alternatives),
                max(alternatives),
            )
            i, j, k, p = u.i, u.j, u.k, u.p
            f = b.ap3
            e = b.err3
            base = (1 - p) * f[j] + p * f[k]
            err = (
                100
                * f[i]
                / base
                * np.hypot(e[i] / f[i], np.hypot((1 - p) * e[j], p * e[k]) / base)
            )
            date = Time(b.mjd[i], format="mjd").isot[:10]
            peaks.append(
                [
                    d,
                    date,
                    u.obs,
                    u.wave,
                    b.width[i],
                    b.obs[j],
                    b.obs[k],
                    max(abs(b.mjd[i] - b.mjd[[j, k]])),
                    f[i],
                    base,
                    u.excess,
                    err,
                    u.rank,
                    len(z),
                ]
            )
            v = wide[(wide.obs == u.obs) & wide.target]
            assert len(v) == 1 and abs(v.check.iloc[0] - u.excess) < 0.02
        for kw in [
            dict(dt=0.005),
            dict(dt=0.2),
            dict(dt=19),
            dict(dt=500),
            dict(kind="ap5"),
            dict(lo=0.015),
            dict(lo=0.025),
            dict(hi=0.07),
            dict(hi=0.11),
        ]:
            a, h = selected(b, d, **kw)
            print(
                kw,
                len(a),
                "eligible",
                h.excess.round(3).tolist(),
                "ranks",
                h["rank"].tolist(),
            )
        q = wide[
            (wide.band == d)
            & ~wide.target
            & (wide.cc_flags == "0000")
            & (wide.w2mpro < 11.5)
        ]
        for limit in [np.inf, 0.01]:
            a = (
                q[abs(q.delta) < limit]
                .groupby("designation")
                .check.agg(["count", "min"])
            )
            a = a[a["count"] == len(s)]
            print(
                "wavelength tolerance",
                limit,
                "controls with all epochs",
                len(a),
                "largest minimum",
                a["min"].max(),
                "as high as target",
                sum(a["min"] >= s.excess.min()),
            )
    return pd.DataFrame(
        peaks,
        columns="band date obs center_um width_um blue red largest_lag_d flux_mJy baseline_mJy excess_pct formal_pp rank total".split(),
    )


def supporting():
    for filename in ["line", "low"]:
        t = pd.read_csv(filename + ".csv")
        g = t[t.ext.str.startswith("COADD")]
        print(
            filename,
            g.excess_A.min(),
            g.excess_A.max(),
            g[(g.inner == 25) & (g.radius == 15)].excess_A.tolist(),
        )
    t = pd.read_csv("beta-pixels.csv")
    print("usable beta", sum(t.ok), len(t))
    print(pd.read_csv("orb.csv").iloc[0].to_dict())
    for k, g in pd.read_csv("velocity.csv").groupby("template"):
        assert g.visit.nunique() == len(g) == 28
        p = solve(g.t.values, g.velocity.values)
        drop = np.array(
            [solve(g.t.drop(i).values, g.velocity.drop(i).values) for i in g.index]
        )
        trial = 1.03615e-7 * drop[:, 0] * drop[:, 1] ** 3 * (1 - drop[:, 3] ** 2) ** 1.5
        print("Leave one transit out", k, trial.min(), trial.max())
        mass = 1.03615e-7 * p[0] * p[1] ** 3 * (1 - p[3] ** 2) ** 1.5
        print(k, "P K gamma e w T0", p.round(4), "mass function", round(mass, 4))
    a = pd.read_csv("age.csv")
    for name, b in a.groupby("box"):
        print(name, b.n.sum(), (b.m2**3 / (b.m1 + b.m2) ** 2).max())


if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    h = infrared()
    print(h.round(5).to_string(index=False))
    pd.testing.assert_frame_equal(
        h, pd.read_csv("peaks.csv"), check_exact=False, rtol=1e-7
    )
    supporting()
