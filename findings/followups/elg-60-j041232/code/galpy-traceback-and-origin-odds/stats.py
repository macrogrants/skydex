"""Likelihood reweighting and diagnostics. See report for assumptions."""

import numpy as np, csv
from pathlib import Path
from traceback_wd import V0

root = Path(__file__).resolve().parent


def quant(a, w):
    ok = np.isfinite(a) & (w > 0)
    if not ok.any():
        return np.full(3, np.nan)
    a, w = a[ok], w[ok]
    i = np.argsort(a)
    return np.interp(np.array([0.16, 0.5, 0.84]) * w.sum(), w[i].cumsum(), a[i])


def norm(x, s):
    return np.exp(-0.5 * (x / s) ** 2) / (np.sqrt(2 * np.pi) * s)


def analyze(case, show=True):
    n = int(case[:2])
    f = dict(np.load(root / (case + ".npz")))
    d, rv, x, v, esc = [f[k] for k in ["d", "rv", "x", "v", "vesc"]]
    v = v * V0
    speed = np.linalg.norm(v, axis=1)
    rad = np.linalg.norm(x, axis=1)
    R = np.linalg.norm(x[:, :2], axis=1)
    vr = (x * v).sum(1) / rad
    az = (x[:, 0] * v[:, 1] - x[:, 1] * v[:, 0]) / R
    pol = (v[:, 2] * rad**2 - x[:, 2] * (x * v).sum(1)) / (rad * R)
    t, r, k = f["firstdisk"].T
    first = f["first"][:, 0]

    # Truncate the stellar halo at escape and renormalize its 3D Gaussian.
    def halo(sig):
        s1, s2, s3 = sig
        dens = norm(vr, s1) * norm(az, s2) * norm(pol, s3)
        u = np.geomspace(1e-3, 1000, 1024)
        u = (np.arange(84) + 0.5) / 84

        def mass(e):
            # integral over first two independent standard normals in polar coordinates
            a, b = np.polynomial.legendre.leggauss(80)
            y = (a + 1) * np.pi / 4
            l2 = (s1 * np.cos(y)) ** 2 + (s2 * np.sin(y)) ** 2
            z = (a + 1) * e / 2
            return (norm(z, s3) * e * b) @ (
                (1 - np.exp(-0.5 * (e * e - z[:, None] ** 2) / l2)) @ (b / 2)
            )

        g = np.linspace(esc.min() - 1, esc.max() + 1, 7)
        return (
            dens * rad**-3.5 * (speed < esc) / np.interp(esc, g, [mass(e) for e in g])
        )

    H = halo((141.0, 85.0, 75.0))
    wide = halo((160.0, 110.0, 100.0))
    ref = 0.516 if n == 59 else 0.392
    models = {
        "fid": (ref, 0.14, 2),
        "narrow": (ref, 0.06, 2),
        "flat": (ref, 0.14, 0),
        "large": (0.94 if n == 59 else 0.58, 0.07, 2),
        "compact": (0.49 if n == 59 else 0.31, 0.06, 2),
    }
    photo = np.loadtxt(root / f"photo{n}.csv", delimiter=",").T
    for j, typ in enumerate(["ordinary", "lowg", "broadg"], 1):
        models[typ] = (0, j, 2)
    rec = []
    weights = {}
    for name, (scale, scatter, power) in models.items():
        # Likelihood for angular size assuming log-normal radius spread
        if scale == 0:
            w0 = (
                np.exp(-0.5 * f["zscore"] ** 2)
                * np.interp(d, photo[0], photo[scatter])
                * d**power
                / (f["q"] * f["qr"])
            )
        else:
            w0 = (
                np.exp(-0.5 * (f["zscore"] ** 2 + (np.log10(d / scale) / scatter) ** 2))
                * d**power
                / (f["q"] * f["qr"])
            )

        priors = {
            "RV250": norm(rv, 250),
            "RV100": norm(rv, 100),
            "RV500": norm(rv, 500),
            "halo": d * d * H,
            "hotHalo": d * d * wide,
        }
        for limit in [10, 100, 300]:
            for i, label in enumerate(["SN", "dyn", "fast"]):
                priors[label + str(limit)] = d * d * f["launch" + str(limit)][:, i]
        for j in ["extended", "annulus"]:
            if j in f:
                priors["SN" + j] = d * d * f[j][:, 0]
        vals = {}
        for label, prior in priors.items():
            w = w0 * prior
            vals[label] = w.mean()
            w = w / w.sum()
            weights[name + "_" + label] = w
            row = dict(
                run=case,
                size=name,
                model=label,
                evidence=w0 @ prior / len(d),
                ess=1 / (w @ w),
                unbound=w @ (speed >= esc),
                outward=w @ (v[:, 2] < 0),
                prograde=w @ (az > 0),
                speed500=w @ (speed > 500),
                plane10=w @ (first <= 10),
                disk10=w @ (t <= 10),
                disk100=w @ (t <= 100),
                disk300=w @ (t <= 300),
                strong=w @ ((t <= 10) & (k > 400)),
                drift=w @ (f["drift"] > 0.001),
            )
            for key, z in [
                ("d", d),
                ("rv", rv),
                ("speed", speed),
                ("time", t),
                ("radius", r),
                ("kick", k),
                ("vphi", az),
                ("W", v[:, 2]),
            ]:
                for i, u in zip([16, 50, 84], quant(z, w)):
                    row[key + str(i)] = u
            if (
                show
                and name == "fid"
                and label
                in [
                    "RV250",
                    "RV100",
                    "RV500",
                    "halo",
                    "hotHalo",
                    "SN300",
                    "dyn300",
                    "fast300",
                ]
            ):
                print(
                    case,
                    label,
                    *(
                        round(row[z], 3)
                        for z in [
                            "ess",
                            "d50",
                            "rv16",
                            "rv50",
                            "rv84",
                            "speed50",
                            "unbound",
                            "outward",
                            "disk10",
                            "disk100",
                            "disk300",
                            "time50",
                            "kick50",
                            "drift",
                        ]
                    ),
                )
            rec.append(row)
    return rec, f, weights


if __name__ == "__main__":
    rows = []
    for key in ['600', '601', '600x']:
        if (root / (key + ".npz")).exists():
            rows += analyze(key)[0]
    with open(root / "summary.csv", "w", newline="") as h:
        wr = csv.DictWriter(
            h, fieldnames=list(rows[0])
        )
        wr.writeheader()
        wr.writerows(rows)
