from fit import *
from scipy.optimize import minimize

for src, clock in [("correct", 0), ("correct", 1), ("mean", 0)]:
    data = np.load(src + ".npy")
    t = data[:, clock]
    j = data[:, 3].astype(int)
    y, e = data[:, 4:6].T
    ok = (abs(y) < 5 * e) & (e > 0) & np.isfinite(e)
    t, j, y, e = (v[ok] for v in [t, j, y, e])
    ep = np.minimum(j // 2, 2)
    for se in (False, True):
        d = make(clock=clock, src=src)
        v = fit(d, season=se)[0]
        pred = fit(d, season=se, ret=True, start=v[5:])
        m = np.minimum(d[:, 1].astype(int) // 2, 2)
        u = d[:, 0] - ref
        df = v[[5, 10, 11]][m] if se else v[5]
        ang = tw * u / P
        phase = np.angle(pred) - tw * (
            f0 * (v[6] * np.sin(ang) + v[7] * np.cos(ang)) / 86400 - 0.001 * df * u
        )
        ph = [np.angle(np.mean(np.exp(1j * phase[m == i]))) for i in range(3)]
        z = t - ref
        h = tw * f0 * z
        L = tw * f0 / 86400 * np.sin(tw * z / P)
        R = tw * f0 / 86400 * np.cos(tw * z / P)

        def fun(p):
            df = p[5:][ep] if se else p[5]
            c = np.cos(h + tw * 0.001 * z * df - L * p[0] - R * p[1] - p[2:5][ep]) / e
            xy = np.bincount(j, c * y / e)
            xx = np.bincount(j, c * c)
            return -np.sum(xy**2 / xx)

        p = np.r_[v[6:8], ph, v[[5, 10, 11]] if se else v[5]]
        res = minimize(fun, p, method="BFGS", options={"eps": 1.0e-5, "gtol": 0.001})
        print(
            src,
            clock,
            se,
            len(z),
            np.hypot(*res.x[:2]),
            np.angle(res.x[0] + 1j * res.x[1], deg=True),
            res.fun,
            res.x[5:],
        )
