import os, sys
from pathlib import Path
import fit as tm
import numpy as np
from scipy.optimize import minimize
from scipy.ndimage import map_coordinates, spline_filter

root = Path.cwd()
os.chdir("../orbit")
sys.path.insert(0, str(Path.cwd()))
import joint as g

np.set_printoptions(precision=4, suppress=True, linewidth=180)
p1, p2 = g.models("-0.25", 11), g.models("dwarf-0.25", 9)
b2 = g.calc("dwarf-0.25", 9)
os.chdir(root)


def cross():
    out = []
    u = g.w - 8580
    for j, (y, e) in enumerate(zip(g.z["flux"], g.z["flux_error"])):
        ok = (abs(u) < 106) & np.isfinite(y + e) & (e > 0)
        w = 1 / e[ok]
        Q = np.linalg.qr(np.vander(u[ok] / 100, 3) * w[:, None])[0]
        m = p1[::3, ok] * w
        l = p2[::3, ok] * w
        out.append(m @ l.T - (m @ Q) @ (l @ Q).T)
    return spline_filter(np.array(out))


X = cross()


def score(x, k, m, f):
    c = np.cos(g.t * (2 * np.pi / x[0]) + np.radians(x[4]))
    v = x[6] + k * c
    v2 = x[6] - k * c * x[7] / m
    a, b = g.interp(g.ab, v).sum(axis=1)
    if f:
        h, l = g.interp(b2, v2).sum(axis=1)
        cross = map_coordinates(
            X, [np.arange(90), (v + 210) / 3, (v2 + 210) / 3], prefilter=False
        ).sum()
        a = a * (1 - f) + h * f
        b = b * (1 - f) ** 2 + l * f * f + 2 * f * (1 - f) * cross
    return a * a / b


base = np.r_[g.init[:7], 1.41, 0.70, 0.0, 0.0, 0.0]
scale = np.r_[g.scale[:7], 0.10, 0.1, 1, 1, 1]


def solve(d, fg=0, fr=0, mfix=None, use=True, season=True, sign=1):
    def fun(y, show=False):
        x = base + scale * y
        if mfix is not None:
            x[8] = mfix
        p, aa, i, o, ph, plx, gam, m1, m = x[:9]
        rel = ((m1 + m) * (p / 365.25) ** 2) ** (1 / 3)
        a1 = rel * m / (m1 + m)
        x[1] = (a1 - rel * fg) * plx
        tau = a1 * np.sin(np.deg2rad(i)) * 499.00478
        k = tau * 299792.458 * tm.tw / (86400 * p)
        ang = (tm.ref - 936.875) * tm.tw / p + np.deg2rad(ph)
        pars = [
            x[9],
            sign * tau * np.cos(ang),
            sign * tau * np.sin(ang),
            p - tm.P,
            0,
            x[10],
            x[11],
        ]
        pred = tm.fit(d, ret=True, season=season, start=np.array(pars))
        ct = np.sum(abs((d[:, 2] + 1j * d[:, 3] - pred) * d[:, 4]) ** 2)
        ca = g.astobj(x)
        rv = score(x, k * sign, m, fr) if use else 0
        tot = ca + ct - rv + y[7] ** 2
        if show:
            return np.r_[tot, ca, ct, rv, tau, k, x]
        return tot

    y = np.zeros(len(base))
    y[8] = 1 if fg else 0
    y[9:] = [0, 0.4, -2.8] if season else [-2.3, 0, 0]
    res = minimize(
        fun,
        y,
        method="L-BFGS-B",
        bounds=[(-5, 5)] * 9 + [(-8, 8)] * 3,
        options={"ftol": 1e-12},
    )
    return fun(res.x, True)


if __name__ == "__main__":
    for src, k, se in [("correct", 1, True), ("mean", 0, True), ("correct", 1, False)]:
        d = tm.make(src=src, clock=k)
        for use in [False, True]:
            for fg, fr, m in [
                (0, 0, None),
                (0.052, 0.08, 0.82),
                (0.052, 0.16, 0.82),
                (0.052, 0.08, None),
            ]:
                if not use and fr == 0.16:
                    continue
                print(
                    src,
                    se,
                    use,
                    fg,
                    fr,
                    m,
                    solve(d, fg, fr, m, use, se).round(3),
                    flush=True,
                )
