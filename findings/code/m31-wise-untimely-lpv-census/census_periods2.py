"""Census periods from unTimely (2010-2020) + NEOWISE visits (2020-2024) + Pan-STARRS (2009-2015).

WISE revisits every ~six months at fixed solar elongation, so P and 1/(2f_yr - 1/P)-type aliases look alike. Longer
baseline helps (visit spacing alternates 165/200 d); Pan-STARRS, taken at other times of year, helps independently.
- NEOWISE single-exposure visit means are tied to unTimely with a flux- and season-dependent offset measured on all
  candidates over 2014-2020, where both exist; only visits after unTimely's last epoch enter the fit.
- Fit: sinusoid in ln(flux), W1 and W2 each with own mean and amplitude, jitter JIT; P 90-1000 d.
- PS1: per-filter means + k * (WISE sinusoid shifted by LAG); k >= 0 free. LAG (phase) set on stars with secure periods.
- 'secure' = best alias ahead of every other minimum (|dP/P| > 5%) by delta-chi2/chi2_red >= 9.
- Injection: same sampling and errors, P uniform 250-700, jitter as fitted.
usage: census_periods2.py [nops1]   outputs results/census_periods2.csv, census_periods2.txt"""
import sys, glob
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; R = ROOT / "results"; EP = ROOT / "cache" / "epochs"; T0 = 57800.
JIT = 0.12; F = np.linspace(1 / 1000, 1 / 90, 3000); P = 1 / F; rng = np.random.default_rng(11)
C = pd.read_csv(R / "census_xmatch.csv"); C["key"] = list(zip(C.field, C.src)); cid = dict(zip(C.key, C.cid))
U = []
for f in C.field.unique():
    l = pd.read_csv(R / "census" / f"{f}_lcs.csv.gz"); l = l[l.kind == "cand"]; l["cid"] = [cid.get((f, s)) for s in l.src]; U.append(l.dropna(subset=["cid", "flux", "dflux"]))
U = pd.concat(U); U = U[(U.flux > 0) & (U.dflux > 0)]; U["y"] = np.log(U.flux); U["e"] = U.dflux / U.flux
N = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(EP / "neowise_*")))]); N = N[(N.qual_frame > 0)].sort_values(["cid", "mjd"])
N["v"] = (N.groupby("cid").mjd.diff() > 60).groupby(N.cid).cumsum(); V = []
for b in ("w1", "w2"):
    n = N[["cid", "v", "mjd", b + "flux", b + "sigflux"]].dropna().rename(columns={b + "flux": "f", b + "sigflux": "s"}); g = n.groupby(["cid", "v"]); n["m"] = g.f.transform("median")
    n = n[abs(n.f - n.m) < 4 * n.s]; g = n.groupby(["cid", "v"]); v = pd.DataFrame(dict(mjd=g.mjd.mean(), f=g.f.mean(), sd=g.f.std(), s=g.s.mean(), n=g.f.size())).reset_index(); v = v[(v.n >= 4) & (v.f > 0)]
    v["e"] = np.maximum(v.sd, v.s) / np.sqrt(v.n) / v.f; v["y"] = np.log(v.f); v["band"] = b; V.append(v)
V = pd.concat(V); V["season"] = ((V.mjd % 365.25) - (55210 % 365.25) + 91) % 365.25 < 182.6; V = V[V.e < 0.4]
last = U.mjd.max(); print(f"unTimely ends {last:.0f}; NEOWISE visits {len(V)} for {V.cid.nunique()} stars, after that {(V.mjd > last + 60).sum()}")
for b in ("w1", "w2"):
    m = pd.merge_asof(V[(V.band == b) & (V.mjd < last + 30)].sort_values("mjd"), U[U.band == b].sort_values("mjd")[["mjd", "cid", "y"]].rename(columns={"y": "yu", "mjd": "mu"}), left_on="mjd", right_on="mu", by="cid", direction="nearest", tolerance=20).dropna(subset=["yu"])
    for s in (True, False):
        q = m[m.season == s]; med = np.median(q.y - q.yu); x = q.yu + med; ed = np.quantile(x, np.linspace(0, 1, 9)); mid = .5 * (ed[1:] + ed[:-1]); bias = np.array([np.median((q.y - q.yu)[(x >= a) & (x <= c)]) for a, c in zip(ed[:-1], ed[1:])])
        obs = np.maximum.accumulate(mid + bias - med); k = (V.band == b) & (V.season == s); V.loc[k, "y"] = np.interp(V.y[k], obs, mid - med) + np.where(V.y[k] > obs[-1], V.y[k] - obs[-1], 0) + np.where(V.y[k] < obs[0], V.y[k] - obs[0], 0)
        sc = 1.4826 * np.median(abs(q.y - q.yu - np.interp(x, mid, bias))); print(f"  {b} season {int(s)}: n={len(q)} offset {med:+.2f}, faint/bright bias {bias[0]-med:+.2f}/{bias[-1]-med:+.2f}, scatter {sc:.2f}")
V = V[V.mjd > last + 60]; W = pd.concat([U[["cid", "band", "mjd", "y", "e"]], V[["cid", "band", "mjd", "y", "e"]]])
Pg = {}
if "nops1" not in sys.argv:
    O = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(EP / "ps1_*")))]); O = O[(O.psfQfPerfect > .85) & (O.psfFlux > 0) & (O.psfFluxErr > 0) & O.cid.notna()]; O["night"] = O.obsTime.round(0); O["w"] = O.psfFluxErr ** -2; O["wf"] = O.w * O.psfFlux
    g = O.groupby(["cid", "filterID", "night"])[["w", "wf"]].sum().reset_index(); g["f"] = g.wf / g.w; g["e"] = np.hypot(g.w ** -.5 / g.f, 0.03); g["y"] = np.log(g.f); g = g[g.e < .35]; g["nf"] = g.groupby(["cid", "filterID"]).f.transform("size"); g = g[g.nf >= 2]
    Pg = {c: (x.night.to_numpy(), x.y.to_numpy(), x.e.to_numpy(), x.filterID.to_numpy()) for c, x in g.groupby("cid") if len(x) - x.filterID.nunique() >= 2}; print(f"PS1: {len(Pg)} stars with >=2 usable degrees of freedom, median epochs {np.median([len(v[0]) for v in Pg.values()]):.0f}")
BAS = {}
def basis(t):
    a = 2 * np.pi * F[:, None] * (t - T0); return np.stack([np.ones_like(a), np.cos(a), np.sin(a)], -1)
def wise(bs):
    c = np.zeros(len(F)); s0 = None
    for t, y, e in bs:
        w = 1 / np.hypot(e, JIT); A = basis(t) * w[:, None]; H = np.einsum("pti,ptj->pij", A, A) + 1e-6 * np.eye(3); h = np.einsum("pti,t->pi", A, y * w); s = np.linalg.solve(H, h[..., None])[..., 0]; c += (y * w @ (y * w)) - np.einsum("pi,pi->p", s, h); s0 = s if s0 is None else s0
    return c, s0
def ps(o, s, lag):
    t, y, e, f = o; w = 1 / np.hypot(e, JIT * 1.5); a = 2 * np.pi * F[:, None] * (t - T0) - lag; m = s[:, 1:2] * np.cos(a) + s[:, 2:3] * np.sin(a); y = y.copy(); m = m.copy()
    for q in np.unique(f): k = f == q; W2 = w[k] ** 2; y[k] -= (W2 * y[k]).sum() / W2.sum(); m[:, k] -= ((W2 * m[:, k]).sum(1) / W2.sum())[:, None]
    k = np.clip(((w ** 2) * y * m).sum(1) / (((w ** 2) * m * m).sum(1) + 1e-9), 0, 4); return ((w * (y - k[:, None] * m)) ** 2).sum(1), k
def pick(c, dof):
    k = int(np.argmin(c)); red = max(1, c[k] / max(dof, 1)); far = abs(P / P[k] - 1) > .05; loc = np.r_[False, (c[1:-1] < c[:-2]) & (c[1:-1] < c[2:]), False] & far
    j = np.flatnonzero(loc)[np.argmin(c[loc])] if loc.any() else k; return P[k], (c[j] - c[k]) / red, P[j], red
D = {}
for c, x in W.groupby("cid"): D[c] = [tuple(x[x.band == b].sort_values("mjd")[k].to_numpy() for k in ("mjd", "y", "e")) for b in ("w1", "w2")]
res = {}; 
for c, bs in D.items():
    ch, s = wise(bs); ub = [tuple(a[t[0] < last + 30] for a in t) for t in bs]; cu, _ = wise(ub); n = sum(len(t[0]) for t in bs); nu = sum(len(t[0]) for t in ub)
    a, b = pick(cu, nu - 7), pick(ch, n - 7); k = int(np.argmin(ch)); res[c] = dict(cid=c, n_wise=n, P_unt=a[0], sec_unt=a[1], P_wise=b[0], sec_wise=b[1], alt_wise=b[2], red_wise=b[3], amp=np.hypot(*s[k, 1:]), chi=ch, s=s)
sec = [c for c, r in res.items() if r["sec_wise"] > 15 and 250 < r["P_wise"] < 700 and c in Pg]; lag = 0.
if Pg:
    LG = np.linspace(-np.pi, np.pi, 37)[:-1]; tot = np.array([sum(ps(Pg[c], res[c]["s"], l)[0][int(np.argmin(res[c]["chi"]))] for c in sec) for l in LG]); lag = LG[np.argmin(tot)]
    print(f"PS1 phase lag from {len(sec)} secure stars: {np.degrees(lag):.0f} deg; chi2 at best {tot.min():.0f}, at zero lag {tot[18]:.0f}, worst (anti-phase) {tot.max():.0f}, epochs {sum(len(Pg[c][0]) for c in sec)}")
rows = []
for c, r in res.items():
    ch = r["chi"]; q = {}
    if c in Pg: cp, k = ps(Pg[c], r["s"], lag); ch = ch + cp; q = dict(n_ps1=len(Pg[c][0]), k_ps1=k[int(np.argmin(ch))])
    b = pick(ch, r["n_wise"] - 7 + (len(Pg[c][0]) if c in Pg else 0)); rows.append({**{k: v for k, v in r.items() if k not in ("chi", "s")}, **q, "P_all": b[0], "sec_all": b[1], "alt_all": b[2]})
B = pd.DataFrame(rows); B = C.drop(columns="key").merge(B, on="cid", how="left"); B.to_csv(R / "census_periods2.csv", index=False)
inj = []; keys = list(D)
for _ in range(1200):
    c = keys[rng.integers(len(keys))]; p = rng.uniform(250, 700); am = max(res[c]["amp"], .25); ph = rng.uniform(0, 6.283); f = lambda t, a, l=0.: a * np.cos(2 * np.pi * (t - T0) / p - ph - l)
    bs = [(t, f(t, am * g) + rng.normal(size=len(t)) * np.hypot(e, JIT), e) for (t, y, e), g in zip(D[c], (1, .9))]; ch, s = wise(bs); ub = [tuple(a[t[0] < last + 30] for a in t) for t in bs]; a, b = pick(wise(ub)[0], sum(len(t[0]) for t in ub) - 7), pick(ch, sum(len(t[0]) for t in bs) - 7); d = b
    if c in Pg: t, y, e, fl = Pg[c]; o = (t, f(t, am * 1.8, lag) + rng.normal(size=len(t)) * np.hypot(e, JIT * 1.5), e, fl); d = pick(ch + ps(o, s, lag)[0], sum(len(t[0]) for t in bs) + len(t) - 7)
    inj.append([p, a[0], a[1], b[0], b[1], d[0], d[1], c in Pg])
I = pd.DataFrame(inj, columns=["p", "Pu", "su", "Pw", "sw", "Pa", "sa", "ps1"]); lines = ["injection (P 250-700): right within 5% | secure fraction | right among secure"]
for lab, a, b in (("unTimely only", "Pu", "su"), ("+ NEOWISE to 2024", "Pw", "sw"), ("+ PS1", "Pa", "sa")):
    ok = abs(I[a] / I.p - 1) < .05; se = I[b] >= 9; lines.append(f"  {lab:20s} {ok.mean():.2f} | {se.mean():.2f} | {ok[se].mean():.3f}")
fin = B[(B.clean.astype(str).str.lower() == "true") & (B.mw_star.astype(str).str.lower() != "true") & (B.kind == "halo")]
for lab, a, b in (("unTimely", "P_unt", "sec_unt"), ("+NEOWISE", "P_wise", "sec_wise"), ("+PS1", "P_all", "sec_all")):
    h = lambda q: " ".join(f"{((q[a] >= l) & (q[a] < u)).mean():.2f}" for l, u in ((90, 110), (110, 145), (145, 250), (250, 340), (340, 390), (390, 550), (550, 700), (700, 1000))); s = fin[fin[b] >= 9]
    lines.append(f"final {len(fin)} {lab:9s} secure {len(s)}; all  [90-110-145-250-340-390-550-700-1000]: {h(fin)} | secure: {h(s)}")
y = B[B.yearly_alias.astype(str).str.lower() == "true"]; lines.append(f"rejected as yearly alias: {len(y)}; now secure with P 250-700: {((y.sec_all >= 9) & y.P_all.between(250, 700)).sum()} (340-390: {((y.sec_all >= 9) & y.P_all.between(340, 390)).sum()})")
txt = "\n".join(lines); print(txt); (R / "census_periods2.txt").write_text(txt + "\n"); I.to_csv(R / "census_periods2_injection.csv", index=False)
