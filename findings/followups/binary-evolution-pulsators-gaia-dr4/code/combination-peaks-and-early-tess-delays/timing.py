"""Use Gaia RVs to predict early and recent TESS QLP pulsation delays.
Run in a scratch directory containing QLP files or with an internet connection.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

from qlp import load

here = Path(__file__).resolve().parent
base = here.parents[3] / "code" / "binary-evolution-pulsators-gaia-dr4"
vel = pd.read_csv(base / "velocities.csv", dtype={"gaia_dr4_id": str})
stars = json.loads((here / "stars.json").read_text())


def template(x, f):
    return np.column_stack(
        [func(2 * np.pi * j * f * x) for j in range(1, 8) for func in (np.cos, np.sin)]
    )


def estimate(t, y, pulse, width):
    # Learn the periodic waveform from this sector, allowing daily baseline drift.
    f = 1 / pulse
    phase = template(t, f)
    groups = np.floor((t - t.min()) / width)
    blocks = []
    for group in np.unique(groups):
        j = groups == group
        if j.sum() < 24 or np.ptp(t[j]) < 0.72 * width:
            continue
        a = t[j] - t[j].mean()
        Z = np.column_stack([np.ones_like(a), a, a**2])
        r = np.column_stack([y[j], phase[j]])
        blocks.append((t[j], r - Z @ np.linalg.lstsq(Z, r, rcond=None)[0]))
    if len(blocks) < 4:
        return np.zeros((0, 2))
    a = np.vstack([b for _, b in blocks])
    # clip large spikes only while estimating the sector template
    use = np.ones(len(a), bool)
    for _ in range(3):
        c = np.linalg.lstsq(a[use, 1:], a[use, 0], rcond=None)[0]
        d = a[:, 0] - a[:, 1:] @ c
        use = abs(d) < 6 * np.median(abs(d))
    rows = []
    for t0, r in blocks:
        tau = 2 * np.pi * np.arange(1, 8) * f / 86400
        co = c[0::2]
        si = c[1::2]

        def loss(sec, tau=tau, co=co, si=si, r=r):
            w = sec * tau
            b = np.column_stack(
                [co * np.cos(w) - si * np.sin(w), co * np.sin(w) + si * np.cos(w)]
            ).ravel()
            # Shift the full waveform to model a light travel delay, solve the scale.
            v = r[:, 1:] @ b
            vec = r[:, 0] - v * (v @ r[:, 0]) / (v @ v)
            return vec @ vec

        opt = minimize_scalar(loss, method="bounded", bounds=(-600, 600))
        rows.append([t0.mean(), opt.x])
    return np.array(rows)


def detrend(t, z):
    return z - np.polyval(np.polyfit(t, z, 1), t)


if __name__ == "__main__":
    rows = []
    for tic, P, recent in [
        ("445132977", 12.0871, [58, 84, 85]),
        ("131251909", 20.2328, [62, 88, 89]),
    ]:
        sid, pulse, sectors = stars[tic]
        v = vel[vel.gaia_dr4_id == str(sid)]
        t = v.days_from_j2017p5.to_numpy()
        w = 2 * np.pi / P
        X = np.column_stack(
            [
                np.ones(len(t)),
                template(t, 1 / pulse)[:, :4],
                np.cos(w * t),
                np.sin(w * t),
            ]
        )
        c, s = np.linalg.lstsq(X, v.rv_kms, rcond=None)[0][-2:]
        print(tic, "circular K", np.hypot(c, s))
        for sec in sectors:
            t, y = load(int(tic), sec)
            # BTJD to days from JD 2457936.875. TCB/TDB difference below 0.001 d.
            t = t - 936.875
            for width in (1.0, 1.5):
                u, z = estimate(t, y, pulse, width).T
                if len(u) < 6:
                    continue
                z = detrend(u, z)
                pred = (
                    (c * np.sin(w * u) - s * np.cos(w * u)) * 86400 / (w * 299792.458)
                )
                d = detrend(u, pred)
                rows.append(
                    [
                        tic,
                        sec,
                        "parent" if sec in recent else "earlier",
                        width,
                        len(u),
                        np.std(z),
                        np.std(z - d),
                        d @ z / (d @ d),
                        d @ z,
                        d @ d,
                    ]
                )
    df = pd.DataFrame(
        rows,
        columns=[
            "tic",
            "sector",
            "sample",
            "chunk_d",
            "N",
            "rms_before_s",
            "rms_after_s",
            "scale",
            "cross",
            "power",
        ],
    )
    df.to_csv("delays.csv", index=False, float_format="%.8g")
    print(df[df.chunk_d == 1].iloc[:, :8].round(2).to_string(index=False))
    for key, g in df.groupby(["tic", "chunk_d", "sample"]):
        print(
            key,
            "improved",
            (g.rms_after_s < g.rms_before_s).sum(),
            "of",
            len(g),
            "scale",
            round(g.cross.sum() / g.power.sum(), 2),
            "rms",
            *[
                round(np.sqrt(np.average(g[f] ** 2, weights=g.N)), 2)
                for f in ["rms_before_s", "rms_after_s"]
            ],
        )
