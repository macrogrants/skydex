from cat import *
from scipy.ndimage import percentile_filter, gaussian_filter1d
from scipy.optimize import curve_fit
import pandas as pd

C = 299792.458
nd = [
    4759.55,
    4769.62,
    4796.51,
    4810.37,
    4911.66,
    4912.94,
    4914.10,
    4927.48,
    5050.69,
    5102.42,
    5127.04,
    5151.73,
    5193.04,
    5203.92,
    5264.96,
    5286.75,
    5677.18,
    5802.53,
    5845.02,
    5851.54,
    5987.68,
    6145.07,
    6327.26,
    6550.23,
]
pr = [5284.70, 5299.99, 5956.05, 6090.02, 6160.24, 6195.63]
core = [5677.18, 5802.53, 5844.41, 5845.02, 5851.54, 6706.70, 7781.98]
# UVES-only wavelengths outside all HERMES bands
un = [l for l in nd if 4905 < l < 5640 or 5885 < l < 6470]


def gal(k):
    d = fits.getdata(out / (k + ".fits"))
    return [d[q].astype(float) for q in ["wave", "sob", "uob", "smod", "mob"]]


def norm(x, y):
    y = np.where(np.isfinite(y) & (y > 0), y, 0)
    a = np.interp(
        x, x[::8], percentile_filter(y[::8], 90, size=1 + 2 * int(3 / (x[8] - x[0])))
    )
    return np.divide(y, a, out=np.ones(len(x)), where=a > 0)


def uv(i):
    d = fits.getdata(str(i) + "UV")[0]
    w = d["WAVE"]
    y = d["FLUX_REDUCED"]
    g = (d["ERR_REDUCED"] > 0) & (d["QUAL_REDUCED"] == 0) & (y > 0) & np.isfinite(y)
    w = w[g]
    y = norm(w, y[g])
    x, f, *_ = gal(A[i]["sobject_id"])
    m = np.isfinite(f) & (x > 4740) & (x < 6750)
    for l in core + [6562.8, 4861.3, 6645.09, 6550.23] + nd[:4]:
        m &= abs(x - l) > 3
    x = x[m]
    f = np.clip(f[m], 0.45, 1.02)
    Y = gaussian_filter1d(y, 5)
    vv = np.arange(-300, 301, 0.5)
    cc = [np.corrcoef(f, np.interp(x * (1 + v / C), w, Y))[0, 1] for v in vv]
    v = vv[np.argmax(cc)]
    return w / (1 + v / C), y, v, max(cc)


def score(x, y, lines, width=10):
    # rectangular core versus shoulders, common shifts. Positive = absorption
    v = np.r_[0, np.arange(-600, -49, 5), np.arange(50, 601, 5)]
    z = np.array(
        [
            np.mean(
                [
                    np.interp(
                        np.array(lines)[:, None] * (1 + (v[None, :] + j) / C), x, y
                    )
                    for j in np.linspace(a - width, a + width, 11)
                ],
                axis=0,
            )
            for a in (-27, 0, 27)
        ]
    )
    q = (z[0] + z[2]) / 2 - z[1]

    def rank(r):
        return (round(r[0] * 1000, 1), int(sum(r[1:] >= r[0])))

    return (
        rank(np.mean(q, axis=0)),
        rank(np.median(q, axis=0)),
        sum(q[:, 0] > 0),
        len(q),
    )


def window(x, y, e, l, side=0.40, r=2.0, p=65):
    a = (abs(x - l) < r) & np.isfinite(y + e) & (e > 0)
    x, y, e = x[a] - l, y[a], e[a]
    if len(x) < 10:
        return [np.nan] * 5
    wing = abs(x) > side + 0.08
    c = np.percentile(y[wing], p)
    m = abs(x) < side
    dx = np.median(np.diff(x))
    return [
        1000 * dx * sum(1 - y[m] / c),
        1000 * dx * np.linalg.norm(e[m]) / c,
        x[m][y[m].argmin()],
        np.sum(m),
        c,
    ]


if __name__ == "__main__":
    checks = []
    for i in (2, 7, 10):
        x, y, v, cc = uv(i)
        print(
            i,
            v,
            round(cc, 2),
            len(un),
            score(x, y, un),
            score(x, y, pr),
            score(x, y, un + pr),
        )
        for label, lines in [("Nd", un), ("Pr", pr), ("both", un + pr)]:
            (mean, exc), (med, mexc), pos, n = score(x, y, lines)
            checks.append(
                dict(
                    id=A[i]["sobject_id"],
                    ion=label,
                    rv=v,
                    correlation=cc,
                    positive=pos,
                    n=n,
                    mean_per_mille=mean,
                    median_per_mille=med,
                    exceed=exc,
                )
            )
        np.savez("uv" + str(i), w=x, y=y)
    pd.DataFrame(checks).to_csv("uv_checks.csv", index=False)
    for r in (
        [A[0]]
        + A[1:]
        + [
            dict(sobject_id=q["label"][-15:])
            for q in D["track_a1_positive_controls_and_blind_recoveries"]
        ]
    ):
        k = r["sobject_id"]
        x, y, e, f, m = gal(k)
        print(
            k,
            score(x, y, core),
            score(x, y - f + 1, nd[:4] + [6550.23]),
            np.round(
                [window(x, y, e, l, 0.29, 3, 80)[0] for l in core + [6645.094]]
            ).astype(int),
        )
