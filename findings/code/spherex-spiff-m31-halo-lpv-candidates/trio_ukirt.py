"""The three SPHEREx-library objects with UKIRT added: period strength per alias, leaving out one band at a time, and how normal their UKIRT colours are.
Uses census_periods3.py's own functions up to its output step. Output results/trio_ukirt.txt, trio_ukirt.csv"""
from pathlib import Path
import numpy as np, pandas as pd
F = Path(__file__).resolve().parent / "census_periods3.py"; s = F.read_text(encoding="utf-8")
g = {"__file__": str(F)}; exec(s[:s.index("rows = []\nfor tr, te")], g)
P, U, chi, col, train, pick, B, sec, BD, R = (g[k] for k in ("P", "U", "chi", "col", "train", "pick", "B", "sec", "BD", "R"))
pr = train(sec, B.P_all); out = []; rows = []; say = lambda t: (print(t), out.append(t))
def pen(o, keep):
    f = np.isfinite(o[0]) & keep
    if not f.any(): return np.zeros(len(P))
    r = o[:, f] - pr[0][f]; return -2 * np.log(np.exp(-.5 * np.einsum("ij,jk,ik->i", r, np.linalg.inv(pr[1][np.ix_(f, f)]), r)) + 1e-4)
def dist(o, i): r = o[i] - pr[0]; f = np.isfinite(r); return float(r[f] @ np.linalg.inv(pr[1][np.ix_(f, f)]) @ r[f])
ref = np.array([dist(col(c), np.argmin(abs(P - B.P_all[c]))) for c in sec]); say(f"colour prior X-W1 (J,H,K) {pr[0].round(2)}, sd {np.sqrt(np.diag(pr[1])).round(2)}, trained on {len(sec)} secure stars")
for n, (ra, de) in {"J0059+41": (14.77971, 41.96469), "J0041+37": (10.42988, 37.34330), "J0055+35": (13.81697, 35.98411)}.items():
    c = B.index[(np.hypot((B.ra - ra) * np.cos(np.radians(de)), B.dec - de) * 3600 < 3)][0]; ch, m = chi[c]; red = max(1, ch.min() / m); o = col(c); say(f"## {n}: UKIRT J,H,K = {U.loc[c, BD].astype(float).round(2).tolist()}, sep {U.usep[c]:.2f} arcsec")
    for l, k in {"no UKIRT": (0, 0, 0), "J+H+K": (1, 1, 1), "without J": (0, 1, 1), "without H": (1, 0, 1), "without K": (1, 1, 0)}.items():
        b = pick(ch / red + pen(o, np.array(k, bool)), 1e9); say(f"   {l:10s} best {b[0]:6.1f} d, ahead of {b[2]:6.1f} d by {b[1]:5.1f}"); rows.append((n, l, b[0], b[1], b[2]))
    p = pen(o, np.ones(3, bool))
    for q in (110.5, 134.5, 282.4, B.P_all[c]):
        w = np.flatnonzero(abs(P / q - 1) < .015); i = w[np.argmin(ch[w] / red + p[w])]; d = dist(o, i); say(f"   at {P[i]:6.1f} d: WISE+PS1 chi2 {ch[i]/red - ch.min()/red:+6.1f}, UKIRT penalty {p[i]:5.1f}; X-W1 {o[i].round(2)}, distance^2 from typical {d:5.1f}, larger than {100*(ref < d).mean():.0f}% of secure stars")
(R / "trio_ukirt.txt").write_text("\n".join(out) + "\n", encoding="utf-8"); pd.DataFrame(rows, columns=["object", "ukirt_bands", "best_period_d", "margin", "best_alias_d"]).round(2).to_csv(R / "trio_ukirt.csv", index=False)
