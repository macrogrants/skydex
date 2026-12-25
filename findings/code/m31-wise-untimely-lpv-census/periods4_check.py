"""After-the-fact checks on v4 (not pass marks): drift of the newly firm stars, period-luminosity consistency (luminosity is not used by the fit), outside periods, the three SPHEREx objects."""
import os; os.environ["OPENBLAS_NUM_THREADS"] = "2"
import sys; sys.path.insert(0, "scripts")
from census_periods4 import *
s = Model(pickle.load(open(O / "prep.pkl", "rb"))); N = pickle.load(open(O / "nir.pkl", "rb")); th = pickle.load(open(O / "theta2.pkl", "rb")); B = pd.read_csv(R / "census_periods4.csv").set_index("cid"); U = pd.read_csv(R / "uhs_phase.csv").set_index("cid"); out = []
pub = (B.kind == "halo") & (B.mw_star.astype(str).str.lower() != "true") & (B.scan_r2 < .5) & (~B.yearly_alias.astype(bool)); sec = B[(B.sec_all >= 15) & pub & (B.sec4 >= 9) & (B.n_new > 0)].index; mid = B[(B.sec3 >= 9) & (B.sec_all < 15) & pub & (B.sec4 >= 9) & (B.n_new > 0)].index; newf = B[(B.sec3 < 9) & (B.sec4 >= 9) & pub & (B.n_new > 0)].index
bases = {c: s.base(c) for c in [*sec, *mid, *newf]}; ix = {c: np.array([np.argmin(abs(s.P - B.P4[c]))]) for c in bases}
KS = np.array([0, .25, .5, 1, 2, 4, 8, 16]); 
for l, ids in (("secure", sec), ("firm in v3", mid), ("newly firm", newf)):
    L = np.array([[s.nir((*th[:5], th[5] * k), bases[c], N[c], ix[c])[0] for k in KS] for c in ids]); t = L.sum(0); fine = np.interp(np.linspace(0, 7, 141), range(8), t); m = np.random.default_rng(1).integers(0, len(L), (300, len(L))); b = KS[np.argmin(L[m].sum(1), 1)]
    J = np.array([[s.nir((th[0], th[1], th[2] * k, *th[3:]), bases[c], N[c], ix[c])[0] for k in (.5, 1, 1.5, 2, 3)] for c in ids]).sum(0)
    out.append(f"DRIFT {l:11s} n={len(ids)}: -2lnL vs drift x{KS.tolist()}: {(t - t.min()).round(0).tolist()} best x{KS[np.argmin(t)]} (bootstrap 16-84% x{np.percentile(b, 16)}-{np.percentile(b, 84)}); per-date variance x[.5,1,1.5,2,3]: {(J - J.min()).round(0).tolist()}")
# period-luminosity: mean K (W1 as check) against log P, relation from secure stars only
B["Kmean"] = U.Km; B["W1mean"] = U.W1m; g = lambda i: B.loc[i]
def pl(col, a, r): x, y = np.log10(a.P4) - 2.6, a[col]; k = np.isfinite(y) & a.P4.between(200, 700); return np.polyfit(x[k], y[k], 1)
for col in ("Kmean", "W1mean"):
    p = pl(col, g(sec), 0); 
    for l, ids in (("secure", sec), ("firm in v3", mid), ("newly firm", newf)):
        a = g(ids); y = a[col] - np.polyval(p, np.log10(a.P4) - 2.6); z = a[col] - np.polyval(p, np.log10(a.alt4) - 2.6); k = np.isfinite(y) & a.P4.between(200, 700); mad = lambda v: 1.4826 * np.median(abs(v - np.median(v)))
        out.append(f"P-L {col} {l:11s} n={k.sum()}: at P4 median {np.median(y[k]):+.2f} scatter {mad(y[k]):.2f}, |res|>1 {np.mean(abs(y[k])>1):.3f}; if the alias were right: median {np.median(z[k]):+.2f}, |res|>1 {np.mean(abs(z[k])>1):.3f}")
for l, col in (("VarWISE (same WISE data)", "vw_period1"), ("Lorenz (NGC 147/185, independent)", "lorenz_per"), ("Gaia LPV", "gaialpv_period"), ("VSX", "vsx_period")):
    for v in (3, 4): x = B[(B[f"sec{v}"] >= 9) & pd.to_numeric(B[col], errors="coerce").gt(80)]; r = x[f"P{v}"] / pd.to_numeric(x[col]); out.append(f"OUTSIDE {l} v{v}: {len(x)} firm, within 10%: {(abs(r-1)<.1).sum()}, ratios off: {sorted(r[abs(r-1)>=.1].round(2).tolist())[:12]}")
for n_, r, d in (("J0059", 14.8, 0), ): pass
D = B[pub & (B.sec3 >= 9) & (B.sec4 < 9)]; out.append(f"DEMOTED {len(D)}: with new data {(D.n_new > 0).sum()}; sec4 median {D.sec4.median():.1f}; due to model alone (sec4old<9) {(D.sec4old < 9).sum()}; different P: " + "; ".join(f"{a:.0f}->{b:.0f} ({c:.1f})" for a, b, c in zip(D.P3, D.P4, D.sec4) if abs(b / a - 1) > .05))
print("\n".join(out)); (O / "checks.txt").write_text("\n".join(out) + "\n")
