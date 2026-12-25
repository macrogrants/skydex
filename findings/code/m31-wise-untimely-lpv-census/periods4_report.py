"""Score the v4 period run against periods4/PREREG.md; writes periods4/result.txt and results/census_periods4.csv"""
from pathlib import Path
import glob, numpy as np, pandas as pd
B0 = Path(__file__).resolve().parents[1]; O = B0 / "periods4"; out = []; rd = lambda k: pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(O / f"part_{k}*.csv")))], ignore_index=True)
T = rd("tests"); h = T[T["0"] == "hold"].iloc[:, 1:].to_numpy(float); q = T[T["0"] == "prosp"].iloc[:, 1:7].to_numpy(float); ok = lambda a, b, e=.05: abs(a / b - 1) < e
out.append(f"A HOLD-OUT {len(h)} stars: right | firm | right if firm (wrong firm)")
for l, i in (("WISE alone", 2), ("+UHS", 4), ("+UHS+2005-13", 6)): g = ok(h[:, i], h[:, 1]); f = h[:, i + 1] >= 9; out.append(f"  {l:14s} {g.mean():.3f} | {f.mean():.3f} | {g[f].mean():.3f} ({(~g & f).sum()} of {f.sum()})")
I = rd("inject").to_numpy(float); out.append(f"B INJECTION {len(I)//2} stars: firm | right if firm")
for st in (0, 1):
    for lo, hi in ((90, 250), (250, 700)):
        x = I[(I[:, 0] == st) & (I[:, 1] >= lo) & (I[:, 1] < hi)]; s = f"  {'stress 4x drift' if st else 'as fitted':15s} P {lo}-{hi} n={len(x)}:"
        for l, i in (("WISE+PS1", 2), ("+UHS", 4), ("+all", 6)): g = ok(x[:, i], x[:, 1]); f = x[:, i + 1] >= 9; s += f"  {l} {f.mean():.2f} | {g[f].mean():.3f} (n {f.sum()})"
        out.append(s)
x = I[(I[:, 0] == 0) & (I[:, 7] >= 9)]; g = ok(x[:, 6], x[:, 1]); out.append(f"  measured firm P in 90-250: {((x[:,6]<250)).sum()}, right {g[x[:,6]<250].mean():.3f}; measured 250-700: right {g[(x[:,6]>=250)&(x[:,6]<700)].mean():.3f}")
d, bad = q[:, 4], q[:, 5]; out.append(f"C PROSPECTIVE {len(q)} published firm periods with new data: prefer published {(d > 0).mean():.3f}; decisive (|d|>6) {(abs(d) > 6).sum()}, of those prefer published {(d[abs(d) > 6] > 0).mean():.3f}")
out.append(f"  control (random dates): prefer published {(bad > 0).mean():.3f}; decisive {(abs(bad) > 6).sum()}, prefer published {(bad[abs(bad) > 6] > 0).mean():.3f}; median d {np.median(d):.1f} vs {np.median(bad):.1f}")
B = pd.read_csv(B0 / "results/census_periods3.csv"); A = rd("all"); B = B.merge(A, on="cid", how="left"); print("rows", len(A), "missing", B.P4.isna().sum()); pub = (B.kind == "halo") & (B.mw_star.astype(str).str.lower() != "true") & (B.scan_r2 < .5) & (~B.yearly_alias.astype(bool)); f = B[pub]
o, n = f.sec3 >= 9, f.sec4 >= 9; sm = ok(f.P4, f.P3); out.append(f"D STABILITY: published firm {o.sum()}; still firm same P {(o & n & sm).sum()}; firm at a DIFFERENT P {(o & n & ~sm).sum()} ({(o & n & ~sm).sum() / o.sum():.3%}); no longer firm {(o & ~n).sum()} (same P {(o & ~n & sm).sum()})")
out.append(f"RESULT: published {len(f)}; firm v3 {o.sum()} -> v4 {n.sum()} (new model without the new data: {(f.sec4old >= 9).sum()}); newly firm {(n & ~o).sum()}; robust {(n & f.robust).sum()}; by new-data dates 0/1/2+: " + " ".join(f"{(n & k).sum()}/{k.sum()}" for k in (f.n_new.fillna(0) == 0, f.n_new == 1, f.n_new >= 2)))
bins = [90, 145, 250, 340, 390, 550, 700, 1001]; out += [f"  firm P histogram {bins}: v3 {np.histogram(f.P3[o], bins)[0]} v4 {np.histogram(f.P4[n], bins)[0]} newly firm {np.histogram(f.P4[n & ~o], bins)[0]} robust {np.histogram(f.P4[n & f.robust], bins)[0]}; median v4 {f.P4[n].median():.0f}"]
for l, r, e in (("J0059", 14.0, 0), ): pass
txt = "\n".join(out); print(txt); (O / "result.txt").write_text(txt + "\n"); B.to_csv(B0 / "results/census_periods4.csv", index=False)
