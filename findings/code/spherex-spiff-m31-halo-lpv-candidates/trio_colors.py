"""Are the three objects' near-infrared colours those of the census LPVs? (a) phase-corrected UKIRT, (b) W1 visits actually taken near the UKIRT dates, (c) SPHEREx same-pass colours, no phase correction needed."""
from pathlib import Path
import numpy as np, pandas as pd
B0 = Path(__file__).resolve().parents[1]; R = B0 / "results"; out = []; say = lambda t: (print(t), out.append(t)); T = lambda c: c.astype(str).str.lower() == "true"
U = pd.read_csv(R / "uhs_phase.csv"); A = pd.read_csv(B0 / "cache/deblend/uhs.csv", skipinitialspace=True); A = A.mask(A < -1e6)
F = U[(U.kind == "halo") & T(U.clean) & ~T(U.mw_star) & U.Km.notna()].copy(); F["jk"] = F.Jm - F.Km; F["kw"] = F.Km - F.W1m; F["ww"] = F.w1 - F.w2; G = F[F.eK < .2]
say(f"census stars with phase-corrected K: {len(F)}; K-W1 percentiles 5/50/95/99: {np.percentile(F.kw, [5, 50, 95, 99]).round(2)}")
S = pd.read_csv(R / "spherex_synthetic_mags.csv" if (R / "spherex_synthetic_mags.csv").exists() else B0 / "skydex_draft/code/spherex_synthetic_mags.csv")
for n, (ra, de) in {"J0059+41": (14.77971, 41.96469), "J0041+37": (10.42988, 37.34330), "J0055+35": (13.81697, 35.98411)}.items():
    r = U[np.hypot((U.ra - ra) * np.cos(np.radians(de)), U.dec - de) * 3600 < 3].iloc[0]; jk, kw = r.Jm - r.Km, r.Km - r.W1m; near = G[abs(G.jk - jk) < .3]
    say(f"## {n}: phase-corrected J-K {jk:.2f}, K-W1 {kw:.2f} +- {r.eK:.2f}, W1-W2 {r.w1-r.w2:.2f}; K-W1 redder than {100*(F.kw < kw).mean():.1f}% of all and than {100*(near.kw < kw).mean():.1f}% of the {len(near)} with similar J-K")
    for s in S[S.object == n].itertuples(): say(f"   SPHEREx pass {s.spherex_pass}: J-Ks {s.J-s.Ks:.2f}+-{np.hypot(s.J_err, s.Ks_err):.2f}, Ks-W1 {s.Ks-s.W1:.2f}+-{np.hypot(s.Ks_err, s.W1_err):.2f}, W1-W2 {s.W1-s.W2:.2f}+-{np.hypot(s.W1_err, s.W2_err):.2f}")
    a = A[np.hypot((A.ra - ra) * np.cos(np.radians(de)), A.dec - de) * 3600 < 12]; say(a[["ra", "dec", "epoch", "jAperMag3", "jAperMag3Err", "hAperMag3", "hAperMag3Err", "kAperMag3", "kAperMag3Err", "jppErrBits", "hppErrBits", "kppErrBits", "mergedClass", "pStar"]].round(4).to_string(index=False))
(R / "trio_colors.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
