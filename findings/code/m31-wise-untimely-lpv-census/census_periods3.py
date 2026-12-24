"""Periods v3: census_periods2 (WISE + PS1) plus the UHS J/H/K single epochs (2014/2018/2021).
For each trial period the star's own WISE sinusoid predicts how far each band is from mean light; the phase-corrected
colours J-W1, H-W1, K-W1 must then look like an LPV (Gaussian from secure stars, covariance includes type spread).
Hold-out: secure WISE+PS1 stars, periods re-derived from WISE alone and WISE+JHK (colour prior trained on the other half).
Output results/census_periods3.csv, census_periods3.txt"""
from pathlib import Path
import numpy as np, pandas as pd
B0 = Path(__file__).resolve().parents[1]; src = (B0 / "scripts/census_periods2.py").read_text(encoding="utf-8")
g = {"__file__": str(B0 / "scripts/census_periods2.py")}; src = src[:src.index("inj = []")].replace('B.to_csv(R / "census_periods2.csv", index=False)', ""); exec(src, g)
res, Pg, ps, pick, P, T0, lag, R = (g[k] for k in ("res", "Pg", "ps", "pick", "P", "T0", "lag", "R")); out = []
U = pd.read_csv(R / "uhs_phase.csv").set_index("cid"); U = U[U.usep.notna()]; BD = list("JHK"); RAT = np.array([1.20, 1.14, 1.01])
def col(c):
    """phase-corrected X - W1mean for every trial period: (nP, 3)"""
    s = res[c]["s"]; u = U.loc[c]; o = np.full((len(P), 3), np.nan)
    for i, b in enumerate(BD):
        if np.isfinite(u[b]) and np.isfinite(u["t" + b]) and 10 < u[b] < 21: a = 2 * np.pi * (u["t" + b] - T0) / P; m1 = -1.0857 * (s[:, 1] * np.cos(a) + s[:, 2] * np.sin(a)); o[:, i] = u[b] - RAT[i] * m1 - (22.5 - 1.0857 * s[:, 0])
    return o
def train(ids, ref):
    X = np.array([col(c)[np.argmin(abs(P - ref[c]))] for c in ids]); X = X[np.isfinite(X).all(1)]
    for _ in range(4): m, S = np.median(X, 0), np.cov(X.T); d = np.einsum("ij,jk,ik->i", X - m, np.linalg.inv(S), X - m); X = X[d < 14]
    return m, S * 1.15
def jhk(c, pr):
    o = col(c); f = np.isfinite(o[0]); 
    if not f.any(): return np.zeros(len(P))
    r = o[:, f] - pr[0][f]; d = np.einsum("ij,jk,ik->i", r, np.linalg.inv(pr[1][np.ix_(f, f)]), r); return -2 * np.log(np.exp(-.5 * d) + 1e-4)   # heavy tail
B = g["B"].set_index("cid"); chi = {}
for c, r in res.items():
    ch = r["chi"]; n = r["n_wise"] - 7
    if c in Pg: ch = ch + ps(Pg[c], r["s"], lag)[0]; n += len(Pg[c][0])
    chi[c] = (ch, n)
sec = [c for c in B.index if c in U.index and c in Pg and B.sec_all[c] >= 15 and 200 < B.P_all[c] < 700 and U.loc[c, BD].notna().all()]; rng = np.random.default_rng(5); half = rng.permutation(sec); A1, A2 = half[::2], half[1::2]
rows = []
for tr, te in ((A1, A2), (A2, A1)):
    pr = train(tr, B.P_all)
    for c in te: w, n = res[c]["chi"], res[c]["n_wise"] - 7; red = max(1, w.min() / n); a, b = pick(w, n), pick(w / red + jhk(c, pr), 1e9); rows.append((B.P_all[c], a[0], a[1], b[0], b[1]))
H = np.array(rows); ok = lambda i: abs(H[:, i] / H[:, 0] - 1) < .05
out.append(f"hold-out {len(H)} stars (truth = WISE+PS1, security>=15): WISE alone right {ok(1).mean():.2f}, secure {(H[:,2]>=9).mean():.2f}, right if secure {ok(1)[H[:,2]>=9].mean():.3f} | WISE+JHK right {ok(3).mean():.2f}, secure {(H[:,4]>=9).mean():.2f}, right if secure {ok(3)[H[:,4]>=9].mean():.3f}")
pr = train(sec, B.P_all); out.append(f"colour prior X-W1 (J,H,K): {pr[0].round(2)} sd {np.sqrt(np.diag(pr[1])).round(2)}")
for c, (ch, n) in chi.items():
    red = max(1, ch.min() / n); t = ch / red + (jhk(c, pr) if c in U.index else 0); b = pick(t, 1e9); B.loc[c, ["P3", "sec3", "alt3"]] = b[:3]
k = (B.kind == "halo") & (B.mw_star.astype(str).str.lower() != "true") & (B.scan_r2 < .5) & (~B.yearly_alias.astype(bool)); f = B[k]
out.append(f"final {len(f)}: secure v2 {(f.sec_all >= 9).sum()} -> v3 {(f.sec3 >= 9).sum()}; both secure and agree within 5%: {((f.sec_all>=9)&(f.sec3>=9)&(abs(f.P3/f.P_all-1)<.05)).sum()} of {((f.sec_all>=9)&(f.sec3>=9)).sum()}; v3 periods of newly secure: {np.histogram(f.P3[(f.sec3>=9)&(f.sec_all<9)], [90,145,250,340,390,550,700,1001])[0]} (90-145-250-340-390-550-700-1000)")
sep = lambda r, e: np.hypot((f.ra - r) * np.cos(np.radians(e)), f.dec - e) < .45
for l, z in (("NGC 147", f[sep(8.3005, 48.5089)]), ("NGC 185", f[sep(9.7415, 48.3374)])): out.append(f"{l}: {len(z)} stars, secure v2 {(z.sec_all>=9).sum()} -> v3 {(z.sec3>=9).sum()}")
print("\n".join(out)); (R / "census_periods3.txt").write_text("\n".join(out) + "\n"); B.reset_index().to_csv(R / "census_periods3.csv", index=False)
