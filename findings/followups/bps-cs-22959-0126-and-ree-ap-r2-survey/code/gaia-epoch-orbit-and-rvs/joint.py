from diagnose import *
from scipy.optimize import minimize


def astobj(params):
    # omega on second node, phase from second node
    period, aa, ii, oo, ph, plx = params[:6]
    ii, oo, ph = np.deg2rad([ii, oo, ph])
    T, d, h, p, y, e, n, F = D
    q = T * (2 * np.pi / period) + ph
    v = aa * (np.cos(h - oo) * np.cos(q) + np.sin(h - oo) * np.cos(ii) * np.sin(q))
    X = design(D)[:, :4] / e[:, None]
    Y = (y - v - p * plx) / e
    rr = Y - X @ np.linalg.lstsq(X, Y, rcond=None)[0]
    return rr @ rr


init = np.r_[P, a, I, O + 180, phi + 180, fit(D, 84, 86)[5], -80, 8]


def like(x):
    rv = x[6] + x[7] * np.cos(t * (2 * np.pi / x[0]) + np.radians(x[4]))
    return astobj(x) - power(ab, rv)


scale = np.array([0.12, 0.007, 7, 8, 8, 0.008, 4, 4])


def joint():
    print("ast only", astobj(init))
    for k in (None, 0):

        def f(y):
            x = init + scale * y
            if k is not None:
                x[7] = k
            return like(x)

        res = minimize(f, np.zeros(8), method="BFGS", tol=1e-5)
        x = init + scale * res.x
        if k is not None:
            x[7] = k
        print(
            "joint", k, round(res.fun, 2), x.round(4), "ast chi2", round(astobj(x), 2)
        )


def models(temp, sig):
    h = np.load("t" + temp + ".npz")
    vv = h["v"]
    g = gaussian_filter1d(h["f"] - 1, sig / (299792.458 * np.diff(np.log(vv)).mean()))
    return CubicSpline(vv, g)(w[None, :] / (1 + vel[:, None] / 299792.458))


def binary():
    m1 = models("-0.25", 11)
    m2 = models("dwarf-0.25", 9)
    # second template follows opposite velocity with K2/K1 = M1/M2
    gam = -80
    c = np.cos(t * (2 * np.pi / P) + np.deg2rad(phi + 180))
    u = w - 8580
    obs = []
    sec = []
    pri = []
    cross = []
    K = 16.28
    for j, (y, e) in enumerate(zip(z["flux"], z["flux_error"])):
        ok = (abs(u) < 106) & np.isfinite(y + e) & (e > 0)
        W = 1 / e[ok]
        Q = np.linalg.qr(np.vander(u[ok] / 100, 3) * W[:, None])[0]
        Y = y[ok] * W
        M = m1[:, ok] * W
        L = m2[:, ok] * W
        obs.append(Y - Q @ (Q.T @ Y))
        M = M - (M @ Q) @ Q.T
        L = L - (L @ Q) @ Q.T
        p = CubicSpline(vel, M, axis=0)(gam + K * c[j])
        s = CubicSpline(vel, L, axis=0)(gam - K * c[j] * 1.41 / 0.82)
        pri.append(p)
        sec.append(s)
        cross.append(np.stack([M @ p, M @ s]))
    Y = np.concatenate(obs)
    for f in [0, 0.04, 0.08, 0.12, 0.16]:
        mock = ab.copy()
        mock[0] = np.array(cross)[:, 0] * (1 - f) + np.array(cross)[:, 1] * f
        print("noiseless injection fraction and recovered K", f, fitK(mock).round(2))
    # direct two-template observed fit at fixed orbit with shared scale and free gamma
    shifts = np.arange(-100, -60, 0.5)
    b2 = calc("dwarf-0.25", 9)
    for k, q in [(12.75, 0), (16.28, 1.41 / 0.82)]:
        aa = []
        bb = []
        xx = []
        for shift in shifts:
            aa.append(interp(ab, shift + k * c))
            bb.append(interp(b2, shift - k * q * c))
        aa = np.array(aa).sum(axis=2).T
        bb = np.array(bb).sum(axis=2).T
        for j, (y, e) in enumerate(zip(z["flux"], z["flux_error"])):
            ok = (abs(u) < 106) & np.isfinite(y + e) & (e > 0)
            W = 1 / e[ok]
            Q = np.linalg.qr(np.vander(u[ok] / 100, 3) * W[:, None])[0]
            M = m1[:, ok] * W
            L = m2[:, ok] * W
            p = CubicSpline(vel, M, axis=0)(shifts + k * c[j])
            s = CubicSpline(vel, L, axis=0)(shifts - k * q * c[j])
            xx.append((s * p).sum(1) - ((s @ Q) * (p @ Q)).sum(1))
        for f in [0] if q == 0 else [0, 0.04, 0.08, 0.12, 0.16, 0.2, 0.3]:
            score = ((1 - f) * aa[0] + f * bb[0]) ** 2 / (
                (1 - f) ** 2 * aa[1]
                + f**2 * bb[1]
                + 2 * f * (1 - f) * np.sum(xx, axis=0)
            )
            print(
                "binary K, fraction, best power, gamma",
                k,
                f,
                round(score.max(), 2),
                shifts[score.argmax()],
            )


if __name__ == "__main__":
    joint()
    binary()
