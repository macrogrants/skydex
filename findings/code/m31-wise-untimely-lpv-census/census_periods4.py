"""Periods v4: v3 data plus 2005-2013 UKIRT open-time J/H/K. See periods4/PREREG.md.
usage: census_periods4.py prep | fit      outputs periods4/*.pkl, results/census_periods4.csv, periods4/result.txt"""
import sys, pickle, time
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import minimize
B0 = Path(__file__).resolve().parents[1]; R = B0 / "results"; O = B0 / "periods4"; NU = 5.; T0 = 57800.
def prep():
    """light curves as built by census_periods2.py; its saved table instead of refitting; the PS1 lag refitted on the same secure stars"""
    src = (B0 / "scripts/census_periods2.py").read_text(encoding="utf-8"); g = {"__file__": str(B0 / "scripts/census_periods2.py")}
    exec(src[:src.index("res = {}; ")], g); g["B"] = pd.read_csv(R / "census_periods2.csv"); b = g["B"].set_index("cid"); D, Pg, P = g["D"], g["Pg"], g["P"]
    sec = [c for c in b.index if c in Pg and b.sec_wise[c] > 15 and 250 < b.P_wise[c] < 700]; LG = np.linspace(-np.pi, np.pi, 37)[:-1]; tot = np.zeros(36)
    for c in sec:
        s = g["wise"](D[c])[1]; k = int(np.argmin(abs(P - b.P_wise[c]))); tot += [g["ps"](Pg[c], s, l)[0][k] for l in LG]
    g["lag"] = LG[np.argmin(tot)]; print(f"PS1 lag {np.degrees(g['lag']):.0f} deg from {len(sec)} stars")
    pickle.dump({k: g[k] for k in ("D", "Pg", "lag", "B", "P", "F", "JIT")}, open(O / "prep.pkl", "wb"))
def nir():
    """cid -> list of dates; each (mjd, [J,H,K], [err], is_new)"""
    U = pd.read_csv(R / "uhs_phase.csv").set_index("cid"); U = U[U.usep.notna()]; M = pd.read_csv(B0 / "samenight/measurements.csv"); M = M[(M.err < .15) & (M.sep2 >= 1.5)]; L = []
    for i, b in enumerate("JHK"):
        u = U[U[b].between(10, 21) & U["t" + b].notna()]; L.append(pd.DataFrame(dict(cid=u.index, mjd=u["t" + b], b=i, m=u[b], e=.05, new=False)))
        m = M[M.band == b]; L.append(pd.DataFrame(dict(cid=m.cid, mjd=m.mjd, b=i, m=m.mag, e=np.hypot(np.hypot(m.err, m.zperr), .02), new=True)))
    L = pd.concat(L).sort_values(["cid", "mjd"]); d = {}
    for c, x in L.groupby("cid"):
        x = x.assign(v=(x.mjd.diff() > 14).cumsum()); a = []
        for _, y in x.groupby("v"):
            w = y.e ** -2; q = pd.DataFrame(dict(b=y.b, w=w, wm=w * y.m)).groupby("b").sum(); m = np.full(3, np.nan); e = m.copy(); m[q.index] = q.wm / q.w; e[q.index] = np.maximum(q.w ** -.5, .02); a.append((y.mjd.mean(), m, e, bool(y.new.any())))
        d[c] = a
    return d
class Model:
    def __init__(s, Z): s.P, s.F, s.JIT, s.D, s.Pg, s.lag, s.B = (Z[k] for k in ("P", "F", "JIT", "D", "Pg", "lag", "B")); s.n = len(s.P)
    def wise(s, bs):
        c = np.zeros(s.n); out = None
        for t, y, e in bs:
            w = 1 / np.hypot(e, s.JIT); a = 2 * np.pi * s.F[:, None] * (t - T0); A = np.stack([np.ones_like(a), np.cos(a), np.sin(a)], -1) * w[:, None]; H = np.einsum("pti,ptj->pij", A, A) + 1e-6 * np.eye(3)
            h = np.einsum("pti,t->pi", A, y * w); V = np.linalg.inv(H); q = np.einsum("pij,pj->pi", V, h); c += y * w @ (y * w) - (q * h).sum(1); out = out or (q, V)
        return c, out[0], out[1], sum(len(b[0]) for b in bs)
    def ps(s, o, q, lag):
        t, y, e, f = o; w = 1 / np.hypot(e, s.JIT * 1.5); a = 2 * np.pi * s.F[:, None] * (t - T0) - lag; m = q[:, 1:2] * np.cos(a) + q[:, 2:3] * np.sin(a); y = y.copy()
        for z in np.unique(f): k = f == z; W2 = w[k] ** 2; y[k] -= (W2 * y[k]).sum() / W2.sum(); m[:, k] -= ((W2 * m[:, k]).sum(1) / W2.sum())[:, None]
        k = np.clip((w ** 2 * y * m).sum(1) / ((w ** 2 * m * m).sum(1) + 1e-9), 0, 4); return ((w * (y - k[:, None] * m)) ** 2).sum(1)
    def base(s, c, bs=None, pso=None, ps1=True):
        ch, q, V, n = s.wise(bs or s.D[c]); dof = n - 7; pso = pso if pso is not None else (s.Pg.get(c) if ps1 else None); red_w = max(1, ch.min() / dof)
        if pso is not None: ch = ch + s.ps(pso, q, s.lag); dof += len(pso[0])
        red = max(1, ch.min() / dof); t = bsp = (bs or s.D[c])[0][0]; return ch / red, q, V * red_w, (t.min(), t.max())
    def nir(s, th, b, dates, ix=slice(None)):
        """-2 ln p(JHK | WISE, P) at periods ix"""
        mu, S, Jt, rat, lag, kap = th; _, q, V, (lo, hi) = b; q, V, f = q[ix], V[ix], s.F[ix]
        t = np.concatenate([[d[0]] * 3 for d in dates]); m = np.concatenate([d[1] for d in dates]); e = np.concatenate([d[2] for d in dates]); bd = np.tile([0, 1, 2], len(dates)); dt = np.repeat(np.arange(len(dates)), 3)
        k = np.isfinite(m); t, m, e, bd, dt = t[k], m[k], e[k], bd[k], dt[k]; n = len(m)
        if not n: return np.zeros(len(f))
        a = 2 * np.pi * f[:, None] * (t - T0) - lag; r = rat[bd]; G = np.stack([np.ones_like(a), r * np.cos(a), r * np.sin(a)], -1) * -1.0857     # d(mag)/d(params)
        res = m - (22.5 + np.einsum("pti,pi->pt", G, q)) - mu[bd]; C = 1.0857 ** 2 * 0 + np.einsum("pti,pij,puj->ptu", G, V, G)
        C = C + S[np.ix_(bd, bd)] + np.where(dt[:, None] == dt[None], Jt[np.ix_(bd, bd)], 0) + np.diag(e ** 2)
        gap = np.where(t < lo, t - lo, np.where(t > hi, t - hi, 0)) / 1000; mn = np.where(np.sign(gap)[:, None] == np.sign(gap)[None], np.minimum(abs(gap)[:, None], abs(gap)[None]), 0)
        if kap > 0: dph = 1.0857 * r * (-q[:, 1:2] * np.sin(a) + q[:, 2:3] * np.cos(a)); C = C + kap * mn * dph[:, :, None] * dph[:, None]
        L = np.linalg.cholesky(C); z = np.linalg.solve(L, res[..., None])[..., 0]; return (NU + n) * np.log1p((z ** 2).sum(1) / NU) + 2 * np.log(np.diagonal(L, axis1=1, axis2=2)).sum(1)
    def train(s, ids, ref, N, bases):
        ix = {c: np.array([np.argmin(abs(s.P - ref[c]))]) for c in ids}; tri = np.tril_indices(3)
        def un(x):
            def c3(v): L = np.zeros((3, 3)); L[tri] = v; L[np.diag_indices(3)] = np.exp(np.diag(L)); return L @ L.T
            return x[:3], c3(x[3:9]), c3(x[9:15]), np.exp(x[15:18]), x[18], np.exp(x[19])
        f = lambda x: sum(s.nir(un(x), bases[c], N[c], ix[c])[0] for c in ids) + .01 * (x[19] + 3) ** 2
        x0 = np.r_[1.83, 1.09, .46, np.log(.3), .2, np.log(.2), .1, .1, np.log(.15), np.log(.1), .05, np.log(.08), .03, .03, np.log(.08), 0.1, 0.1, 0, 0, -2.]
        o = minimize(f, x0, method="L-BFGS-B", options=dict(maxiter=60, maxfun=2500)); return un(o.x), o
    def pick(s, c):
        k = int(np.argmin(c)); loc = np.r_[False, (c[1:-1] < c[:-2]) & (c[1:-1] < c[2:]), False] & (abs(s.P / s.P[k] - 1) > .05); j = np.flatnonzero(loc)[np.argmin(c[loc])] if loc.any() else k; return s.P[k], c[j] - c[k], s.P[j]
def show(th): return f"offsets {th[0].round(2)} star sd {np.sqrt(np.diag(th[1])).round(2)} per-date sd {np.sqrt(np.diag(th[2])).round(2)} amp ratios {th[3].round(2)} lag {np.degrees(th[4]):.0f} deg, phase walk {np.sqrt(th[5]):.2f} rad per sqrt(1000 d)"
if __name__ == "__main__" and sys.argv[1] == "prep": t = time.time(); prep(); N = nir(); pickle.dump(N, open(O / "nir.pkl", "wb")); print(f"prep {time.time()-t:.0f}s", len(N), "stars with JHK; dates per star", np.bincount([len(v) for v in N.values()]))
