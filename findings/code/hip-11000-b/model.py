"""HIP 11000. The log likelihood profiles six astrometric coefficients
and a zero point per velocity series. Dates are relative to J2017.5."""

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
D = ROOT
YR = 365.25
JD0 = 2457936.874771001
MJ = 1 / 1047.5655
PLX = 36.0642
M1 = 0.75
TAU = 2 * math.pi


def data(mode="normal", skip2019=False, hg=True):
    ref = pd.read_csv(D / "gaia_dr4_transits.csv")
    if mode == "normal":
        t = ref.assign(s=np.sin(ref.psi_rad), c=np.cos(ref.psi_rad))
        N = len(t)
        X = np.column_stack([t.s, t.c, t.pf, t.dt_yr * t.s, t.dt_yr * t.c, t.cf])[
            :, None
        ]
        S = dict(
            t=t.t_rel_d.values,
            X=X,
            y=t.w_mas.values[:, None],
            e=t.we_mas.values[:, None],
            m=np.ones((N, 1), bool),
            lag=np.zeros((N, 1, 1)),
            s=t.s.values[:, None],
            c=t.c.values[:, None],
        )
    else:
        table = pd.read_csv(D / "gaia_ccd.csv")
        tr = ref.set_index("transit_id")
        groups = list(table.groupby("transit_id", sort=False))
        n = len(groups)
        t = np.zeros(n)
        shape = (n, 9)
        X = np.zeros((*shape, 6))
        y = np.zeros(shape)
        e = np.ones(shape)
        mask = np.zeros(shape, bool)
        index = np.zeros(shape)
        for j, (tid, group) in enumerate(groups):
            r = tr.loc[tid]
            t[j] = r.t_rel_d
            k = len(group)
            mask[j, :k] = True
            y[j, :k] = group.w_mas
            e[j, :k] = group.we_mas
            index[j, :k] = group.index_from_first
            X[j, :k] = np.column_stack(
                [
                    group.s,
                    group.c,
                    np.full(k, r.pf),
                    group.s * r.dt_yr,
                    group.c * r.dt_yr,
                    group.cf,
                ]
            )
        lag = np.abs(index[:, :, None] - index[:, None, :])
        S = dict(t=t, X=X, y=y, e=e, m=mask, s=X[:, :, 0], c=X[:, :, 1], lag=lag)
    if skip2019:
        use = S["t"] / YR + 2017.5 <= 2019.0
        S = {k: v[use] for k, v in S.items()}
    S["hg"] = hg
    S["dt"] = S["t"] / YR
    h = json.loads((D / "posterior.json").read_text())["hgca"]

    def f(k):
        return float(h[k])

    a, b, r = f("e_pmRAhg"), f("e_pmDEhg"), f("pmRApmDEhg")
    C = np.array([[a * a, r * a * b], [r * a * b, b * b]])
    S.update(
        pm=np.array([f("pmRAhg"), f("pmDEhg")]),
        Ci=np.linalg.inv(C),
        ldC=math.log(np.linalg.det(2 * math.pi * C)),
        dtr=f("EpochRAgaia") - f("EpochRAhip"),
        dtd=f("EpochDEgaia") - f("EpochDEhip"),
        mode=mode,
    )
    v = pd.read_csv(D / "radial_velocities.csv")
    S.update(
        tv=v.bjd.values - JD0,
        yv=v.rv_ms.values,
        ev=v.err_ms.values,
        iv=[np.where(v.inst.values == i)[0] for i in sorted(set(v.inst))],
    )
    return S


def ecc(M, e):  # Newton from Danby start, bisection-safe
    M = np.mod(M, 2 * np.pi)
    E = M + 0.85 * e * np.sign(np.sin(M))
    for _ in range(30):
        d = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E = E - np.clip(d, -1, 1)
        if np.abs(d).max() < 1e-12:
            break
    return E


def noise(S, rho, sc, st):
    e = np.sqrt(S["e"] ** 2 + (sc**2 if S["mode"] == "ccd" else 0))
    V = e[:, :, None] * e[:, None, :] * rho ** S["lag"] + st**2
    mm = S["m"][:, :, None] & S["m"][:, None, :]
    return np.linalg.cholesky(np.where(mm, V, np.eye(V.shape[1])[None]))


def signal(q, S):
    lP, lm, e, om, ci, Om, ph = q
    P = 10**lP
    m2 = 10**lm * MJ
    mt = M1 + m2
    a0 = (P * P * mt) ** (1 / 3) * m2 / mt * PLX
    tt = np.concatenate(
        [S["t"], [-1.5 * YR, (-1.5 - S["dtr"]) * YR, (-1.5 - S["dtd"]) * YR], S["tv"]]
    )
    E = ecc(2 * np.pi * tt / (P * YR) + ph, e)
    f = 2 * np.arctan2(
        math.sqrt(1 + e) * np.sin(E / 2), math.sqrt(1 - e) * np.cos(E / 2)
    )
    r = a0 * (1 - e * np.cos(E))
    w = f + om
    N = r * (np.cos(Om) * np.cos(w) - np.sin(Om) * np.sin(w) * ci)
    Ea = r * (np.sin(Om) * np.cos(w) + np.cos(Om) * np.sin(w) * ci)
    K = (
        28.4329
        * 10**lm
        * math.sqrt(1 - ci * ci)
        * P ** (-1 / 3)
        * mt ** (-2 / 3)
        / math.sqrt(1 - e * e)
    )
    n = len(S["t"])
    return Ea, N, K * (np.cos(w[n + 3 :]) + e * math.cos(om)), n


def lnL(q, S, Lc=None, parts=False):
    HG = S["hg"]
    Ea, N, vr, n = signal(q[:7], S)
    lst, lrv = q[7], q[8]
    rho, sc = (q[9], math.exp(q[10])) if S["mode"] == "ccd" else (0.0, 0.0)
    L = noise(S, rho, sc, math.exp(lst)) if Lc is None else Lc
    y = (S["y"] - Ea[:n, None] * S["s"] - N[:n, None] * S["c"]) * S["m"]
    W = np.linalg.solve(L, np.concatenate([S["X"], y[:, :, None]], 2))
    A = W[:, :, :6].reshape(-1, 6)
    b = W[:, :, 6].ravel()
    ld = 2 * np.log(np.diagonal(L, axis1=1, axis2=2)).sum() + S["m"].sum() * math.log(
        2 * math.pi
    )
    G = A.T @ A
    g = A.T @ b
    z = S["pm"] - np.array(
        [(Ea[n] - Ea[n + 1]) / S["dtr"], (N[n] - N[n + 2]) / S["dtd"]]
    )
    G[3:5, 3:5] += S["Ci"] * HG
    g[3:5] += (S["Ci"] @ z) * HG
    x = np.linalg.solve(G, g)
    L1 = -0.5 * (((b - A @ x) ** 2).sum() + ld)
    d = z - x[3:5]
    L2 = -0.5 * (d @ S["Ci"] @ d + S["ldC"]) if HG else 0.0
    v = S["ev"] ** 2 + math.exp(2 * lrv)
    L3 = 0
    for i in S["iv"]:
        r = S["yv"][i] - vr[i]
        w = 1 / v[i]
        r = r - (w * r).sum() / w.sum()
        L3 -= 0.5 * (w * r * r + np.log(2 * math.pi * v[i])).sum()
    return (L1, L2, L3, x) if parts else L1 + L2 + L3


# prior: log P 2.5-1000 yr, log M 1-1000 MJ, e U(0,.95), cos i, angles, log jitters, rho U(0,.9)
def pt(u, S):
    q = np.empty(len(u))
    q[0] = 0.4 + 2.6 * u[0]
    q[1] = 3 * u[1]
    q[2] = 0.95 * u[2]
    q[3] = 2 * np.pi * u[3]
    q[4] = 2 * u[4] - 1
    q[5] = 2 * np.pi * u[5]
    q[6] = 2 * np.pi * u[6]
    q[7] = math.log(1e-3) + math.log(1e3) * u[7]
    q[8] = math.log(0.03) + math.log(3000) * u[8]
    if len(u) > 9:
        q[9] = 0.9 * u[9]
        q[10] = math.log(1e-3) + math.log(1e3) * u[10]
    return q


def gls(X, y, v0, lo=-9, hi=5):
    from scipy.optimize import minimize_scalar

    def f(log_jitter):
        v = v0**2 + math.exp(2 * log_jitter)
        s = 1 / np.sqrt(v)
        b = np.linalg.lstsq(X * s[:, None], y * s, rcond=None)[0]
        r = y - X @ b
        return 0.5 * float((r * r / v + np.log(TAU * v)).sum())

    g = np.linspace(lo, hi, 60)
    k = np.argmin([f(a) for a in g])
    m = minimize_scalar(
        f, bounds=(g[max(k - 1, 0)], g[min(k + 1, 59)]), method="bounded"
    )
    return -min(m.fun, f(lo))
