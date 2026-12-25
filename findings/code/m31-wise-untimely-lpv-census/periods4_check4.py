"""Clean held-out test: groups AND periods defined without Pan-STARRS, then Pan-STARRS judges. usage: check4 i n | report"""
import os; os.environ["OPENBLAS_NUM_THREADS"] = "1"
import sys; sys.path.insert(0, "scripts")
from census_periods4 import *
if sys.argv[1] != "report":
    i, n = int(sys.argv[1]), int(sys.argv[2]); s = Model(pickle.load(open(O / "prep.pkl", "rb"))); N = pickle.load(open(O / "nir.pkl", "rb")); th = pickle.load(open(O / "theta2.pkl", "rb")); B = pd.read_csv(R / "census_periods4.csv").set_index("cid"); rng = np.random.default_rng(80 + i)
    pub = (B.kind == "halo") & (B.mw_star.astype(str).str.lower() != "true") & (B.scan_r2 < .5) & (~B.yearly_alias.astype(bool)); near = lambda t, p: t[abs(s.P / p - 1) < .03].min(); rows = []
    for c in [c for c in B.index[pub] if c in s.Pg and c in N][i::n]:
        b = s.base(c, ps1=False); od = [d for d in N[c] if not d[3]]; q0 = s.pick(b[0] + (s.nir(th, b, od) if od else 0)); t = b[0] + s.nir(th, b, N[c]); p, q, a = s.pick(t); o = s.Pg[c]; r = [c, q0[0], q0[1], p, q, a, len(o[0]), sum(d[3] for d in N[c])]
        for oo in (o, (rng.permutation(o[0]), *o[1:])):
            x = s.ps(oo, b[1], s.lag); x = x / max(1, x.min() / max(1, len(o[0]) - len(np.unique(o[3])) - 1)); r.append((near(t + x, a) - near(t, a)) - (near(t + x, p) - near(t, p)))
        rows.append(r)
    pd.DataFrame(rows, columns="cid P0 sec0 P sec alt n_ps1 n_new d dshuf".split()).to_csv(O / f"part_ps1{i}.csv", index=False)
else:
    import glob; X = pd.concat([pd.read_csv(f) for f in glob.glob(str(O / "part_ps1*.csv"))]); out = [f"CLEAN HELD-OUT PS1 (groups and periods without PS1), {len(X)} stars"]
    # each star's PS1 evidence d = -2 ln LR in favour of the period; if a fraction w is wrong, those behave like the mirror image: estimate w by ML with an even split of evidence
    def wrong(d): w = np.linspace(0, .5, 501); L = np.log((1 - w[:, None]) * np.exp(np.clip(d, -30, 30) / 2) + w[:, None]).sum(1); k = np.exp(L - L.max()); c = np.cumsum(k) / k.sum(); return w[np.argmax(L)], w[np.searchsorted(c, .16)], w[np.searchsorted(c, .84)]
    def line(l, g):
        d = np.asarray(g.d); k = abs(d) > 4; z = g.dshuf; kz = abs(z) > 4; w = wrong(d); out.append(f"  {l:34s} n={len(g):4d} prefers period {(d > 0).mean():.3f}; decisive {k.sum():3d}: for {(d[k] > 0).sum()}, against {(d[k] < 0).sum()} ({(d[k] > 0).mean():.3f}) | implied wrong {w[0]:.3f} ({w[1]:.3f}-{w[2]:.3f}) | shuffled decisive {kz.sum()}: {(z[kz] > 0).mean():.2f}")
    F, nw = X.sec >= 9, X.sec0 < 9
    line("firm already without new data", X[~nw]); line("  ... still firm", X[~nw & F]); line("made firm by the new data", X[nw & F]); line("not firm", X[~F])
    for lo, hi in ((9, 12), (12, 16), (16, 25), (25, 999)): line(f"all firm, margin {lo}-{hi}", X[(X.sec >= lo) & (X.sec < hi)])
    for lo, hi in ((9, 12), (12, 16), (16, 999)): line(f"made firm by new, margin {lo}-{hi}", X[nw & (X.sec >= lo) & (X.sec < hi)])
    ag = abs(X.P / X.P0 - 1) < .05; line("made firm, old best period same", X[nw & F & ag]); line("made firm, old best period differs", X[nw & F & ~ag])
    print("\n".join(out)); open(O / "checks.txt", "a").write("\n".join(out) + "\n")
