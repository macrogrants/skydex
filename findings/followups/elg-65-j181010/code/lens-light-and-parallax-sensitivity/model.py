from data import *
import pandas as pd
from scipy.optimize import least_squares
from scipy.linalg import block_diag
from functools import lru_cache

P = pd.read_csv("PHOTOMETRY.csv").sort_values("g_obs_time")
P = P[P.g_mag < 16.90]


def A(r):
    return (r + 2) / np.sqrt(r * (r + 4))


def group(t):
    return np.cumsum(np.r_[0, np.diff(t) > 1.5])


def pfdata():
    d = []
    for r in rows("ASTROMETRY"):
        if not r["obs_time_bary_corr"]:
            continue
        t = (
            np.nanmedian(np.fromstring(r["obs_time_tcb"].strip("()"), sep=","))
            + float(r["obs_time_bary_corr"])
        ) / 8.64e13
        psi = np.radians(
            np.nanmedian(np.fromstring(r["scan_pos_angle"].strip("()"), sep=","))
        )
        s, c = np.sin(psi), np.cos(psi)
        al, ac = float(r["parallax_factor_al"]), float(r["parallax_factor_ac"])
        d.append([t, c * al + s * ac, s * al - c * ac])
    return np.array(d)


def ground(site, mode):
    if mode == "bundle":
        d = np.array(B["kmt_daily"]["KMT" + site])
        return d[:, 0] - 5197.5, d[:, 1], d[:, 2]
    if not Path("KMT" + site + "31_I." + mode).exists():
        a = pd.read_csv("daily.csv", float_precision="round_trip")
        return a[(a.site == site) & (a.pipeline == mode)][
            ["t", "flux", "error"]
        ].values.T
    a = np.loadtxt("KMT" + site + "31_I." + mode)
    t, f, e = a[:, :3].T
    if mode == "pysis":
        f = -f
    ok = (e > 0) & (e < 3 * np.median(e[e > 0])) & (a[:, -3] < 7.5) & (a[:, -1] < 2.1)
    t, f, e = t[ok] - 5197.5, f[ok], e[ok]
    # Separate reduction per site. Remove only gross residuals around a robust reference curve.
    y = A(((t - t0) / 81.6) ** 2 + 0.657**2) - 1
    k = np.ones(len(y), bool)
    for j in range(3):
        u = np.c_[y, y * 0 + 1] / e[:, None]
        r = f / e - u @ np.linalg.lstsq(u[k], (f / e)[k], rcond=None)[0]
        sc = max(1, 1.4826 * np.median(abs(r[k] - np.median(r[k]))))
        k = abs(r) < 5 * sc
    out = []
    for n in np.unique(np.floor(t[k] + 5197.5)):
        h = (np.floor(t + 5197.5) == n) & k
        w = e[h] ** -2
        out.append(
            [
                np.average(t[h], weights=w),
                np.average(f[h], weights=w),
                np.hypot(w.sum() ** -0.5, 0.65 * np.median(e[h])),
            ]
        )
    return np.array(out).T


def base(t, ang, pf, H):
    s, c = np.sin(ang), np.cos(ang)
    T = (t - t0) / 365.25
    modes = {"5": [], "35": [3, 5], "all": range(2, 6), "27": range(2, 8)}[H]
    return np.stack(
        [s, c, T * s, T * c, pf]
        + [g(i * ang) for i in modes for g in (np.cos, np.sin)],
        1,
    )


def linear(y, w, z):
    x = z - 1
    q = w * w
    m = q.sum()
    xb = x @ q / m
    yb = y @ q / m
    a = ((x - xb) * q) @ y / (((x - xb) ** 2) @ q)
    b = yb - a * xb
    return (y - a * x - b) * w, a / b, b


@lru_cache(None)
def prep(mode="pysis", H="35", sites="CSA", ast="paper", gp=0):
    d = raw(ast)
    d = d[abs(d[:, 0] - 2669.521) > 0.02]
    t, ang, pf, y, e = d[:, :5].T
    ang = np.radians(ang)
    X = base(t, ang, pf, H)
    datasets = [ground(k, mode) for k in sites]
    datasets.append(
        (
            P.g_obs_time.values,
            P.g_flux.values,
            np.hypot(P.g_flux_error, 0.006 * P.g_flux).values,
        )
    )
    ts = np.concatenate([v[0] for v in datasets] + [t])
    solar = sun(ts)
    if mode != "bundle":
        D = pfdata()
        z = ts[-len(P) - len(t) :]
        dist = abs(z[:, None] - D[:, 0])
        ii = dist.min(1) < 0.01
        off = D[dist.argmin(1), 1:].T + pos(z)[0]
        assert np.abs(off[:, ii]).max() < 0.03
        solar[:, -len(z) :] += off * ii
    S = []
    j = 0
    for ti, yi, ei in datasets:
        r, fs, b = linear(yi, 1 / ei, A(((ti - t0) / 81.6) ** 2 + 0.657**2))
        scale = max(1, np.mean(r * r) ** 0.5)
        W = np.diag(1 / ei / scale)
        if gp and len(ti) != len(P):
            W = np.linalg.inv(
                np.linalg.cholesky(
                    np.diag((ei * scale) ** 2)
                    + (gp * np.median(ei * scale)) ** 2
                    * np.exp(-abs(ti[:, None] - ti) / 8)
                )
            )
        S.append((slice(j, j + len(ti)), yi, W))
        j += len(ti)
    return ts - t0, solar, S, t, ang, X, y, e * 1.346


def fit(D, kind="dark", mass=0, fix=None):
    time, (n, e), S, t, ang, X, y, err = D
    J = slice(-len(t), None)

    def fun(x, report=False):
        dt, te, u, phi, th, pp, fg = x
        if mass:
            pp = th / (8.144 * mass)
        if fix is not None:
            fg = fix
        if kind == "zero":
            pp = 0
        if kind.startswith("ms"):
            from verify_elg65 import MS_M, MS_MG

            dl = 1 / (0.125 + th * pp)
            N = int(kind[-1])
            mg = (
                np.interp(mass / N, MS_M, MS_MG)
                + 5 * np.log10(dl * 100)
                + 2.50 * (1 - np.exp(-0.5804 * dl))
            )
            fg = 1 - N * 10 ** (-0.4 * (mg - 16.87))
            fg = max(0.001, fg)
        sn, cs = np.sin(phi), np.cos(phi)
        tau = (time - dt) / te + pp * (n * cs + e * sn)
        beta = u + pp * (n * sn - e * cs)
        r = tau * tau + beta * beta
        z = A(r)
        res = []
        for j, (i, Y, W) in enumerate(S):
            if j < len(S) - 1:
                # linear nuisance flux and offset
                a = W @ (z[i] - 1)
                b = W.sum(1)
                c = W @ Y
                v = a - b * (a @ b) / (b @ b)
                res.append(c - b * (b @ c) / (b @ b) - v * (v @ c) / (v @ v))
            else:
                a = W @ (1 + fg * (z[i] - 1))
                c = W @ Y
                F = (a @ c) / (a @ a)
                res.append(c - a * F)
        ff = fg * z[J] / (1 + fg * (z[J] - 1))
        L = ff / (r[J] + 2)
        if kind == "light" or kind.startswith("ms"):
            L += ff - fg
        U = -tau[J] * np.cos(ang - phi) + beta[J] * np.sin(ang - phi)
        yy = y - th * L * U
        xx = X
        if kind == "moving":
            xx = np.c_[X, (ff - fg)[:, None] * X[:, :4]]
        if kind.startswith("ms"):
            yy = yy - X[:, 4] * (0.125 - 0.0446 + (1 - fg) * pp * th)
            xx = X.copy()
            xx[:, 4] = 0
        w = xx / err[:, None]
        h = np.linalg.lstsq(w, yy / err, rcond=None)[0]
        ra = (yy - xx @ h) / err
        if report:
            dl = 1 / (0.125 + th * pp)
            gg = 16.87 - 2.5 * np.log10(max(0.00001, 1 - fg))
            mu = th * 365.25 / te
            vh = mu * np.array([cs, sn]) + pos(t0)[1] * 365.25 * th * pp
            return dict(
                chi=sum(a @ a for a in res) + ra @ ra,
                al=ra @ ra,
                g=res[-1] @ res[-1],
                dt=dt,
                te=te,
                u=u,
                pa=np.degrees(phi) % 360,
                theta=th,
                pe=pp,
                fs=fg,
                gb=gg,
                M=th / (8.144 * max(1e-9, pp)),
                dl=dl,
                mu=mu,
                muhel=np.linalg.norm(vh),
                pahel=np.degrees(np.arctan2(*vh[::-1])) % 360,
                plx=0.125 + (1 - fg) * th * pp
                if kind.startswith("ms")
                else h[4] + 0.0446,
            )
        if kind in ("photo", "zero"):
            return np.concatenate(res)
        return np.concatenate(res + [ra])

    best = None
    for sign in [-1, 1]:
        for angle in [0, 1.57, 3.14, 4.71, -0.01, -0.02] if kind != "zero" else [0]:
            x = [0, 81, sign * 0.65, angle, 1.7, 0.08, 0.65]
            if kind.startswith("ms"):
                x[4] = 1.5
                x[5] = 0.1
            if angle < 0:
                fac = 0.36 if angle < -0.015 else 0.47
                x = [
                    0,
                    103,
                    sign * fac,
                    0.08,
                    3.5 if fac < 0.4 else 2.6,
                    0.285,
                    0.26 if fac < 0.4 else 0.38,
                ]
            l, r = (0.07, 1.6) if sign == 1 else (-1.6, -0.07)
            active = [0, 1, 2]
            if kind != "zero":
                active.append(3)
            if kind not in ["zero", "photo"]:
                active.append(4)
            if kind != "zero" and not mass:
                active.append(5)
            if fix is None and not kind.startswith("ms"):
                active.append(6)

            def expand(v):
                a = np.array(x, float)
                a[active] = v
                return a

            bounds = np.array(
                ([-35, 30, l, -9, 0.01, 0, 0.03], [35, 240, r, 11, 7, 1, 1])
            )[:, active]
            o = least_squares(
                lambda v: fun(expand(v)),
                np.array(x)[active],
                bounds=bounds,
                ftol=1e-9,
                max_nfev=160,
            )
            o.x = expand(o.x)
            if best is None or o.cost < best.cost:
                best = o
    out = fun(best.x, True)
    out["chi"] = 2 * best.cost
    return out
