"""Stages of the v4 period run (periods4/PREREG.md).  usage: periods4_run.py train 0|1|2 ; tests i n ; inject i n ; all i n ; report"""
import sys, os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, os.path.dirname(__file__)); from census_periods4 import *
Z = pickle.load(open(O / "prep.pkl", "rb")); s = Model(Z); N = pickle.load(open(O / "nir.pkl", "rb")); P = s.P; B = pd.read_csv(R / "census_periods3.csv").set_index("cid"); U = pd.read_csv(R / "uhs_phase.csv").set_index("cid")
U = U[U.usep.notna()]; sec = [c for c in B.index if c in U.index and c in s.Pg and B.sec_all[c] >= 15 and 200 < B.P_all[c] < 700 and U.loc[c, list("JHK")].notna().all()]      # the same 281 stars and halves as v3
half = np.random.default_rng(5).permutation(sec); A = [half[::2], half[1::2]]; old = lambda c: [d for d in N.get(c, []) if not d[3]]; mode, i = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0; n = int(sys.argv[3]) if len(sys.argv) > 3 else 1
TH = lambda k: pickle.load(open(O / f"theta{k}.pkl", "rb"))
def near(t, p): k = abs(P / p - 1) < .03; return t[k].min()
def alln(th, b, d): return s.nir(th, b, d) if d else np.zeros(len(P))
if mode == "train":
    ids = list(A[i]) if i < 2 else sec; bases = {c: s.base(c) for c in ids}; t = time.time(); th, o = s.train(ids, B.P_all, N, bases); pickle.dump(th, open(O / f"theta{i}.pkl", "wb")); print(i, len(ids), f"{time.time()-t:.0f}s -2lnL {o.fun:.1f} {o.message} | {show(th)}")
if mode == "tests":
    rows = []; hh = {c: 1 - k for k in (0, 1) for c in A[k]}; rng = np.random.default_rng(100 + i); newt = np.array([d[0] for v in N.values() for d in v if d[3]])
    for c in sec[i::n]:                                                             # A: hold-out, no PS1 in the test
        th = TH(hh[c]); b = s.base(c, ps1=False); r = [B.P_all[c]]
        for d in ([], old(c), N[c]): p = s.pick(b[0] + alln(th, b, d)); r += [p[0], p[1]]
        rows.append(["hold", c] + r)
    pub = B[(B.kind == "halo") & (B.mw_star.astype(str).str.lower() != "true") & (B.scan_r2 < .5) & (~B.yearly_alias.astype(bool)) & (B.sec3 >= 9)]
    for c in list(pub.index)[i::n]:                                                 # C: prospective
        nw = [d for d in N.get(c, []) if d[3]]
        if not nw: continue
        th = TH(hh.get(c, 2)); b = s.base(c); t0 = b[0] + alln(th, b, old(c)); r = [B.P3[c], B.alt3[c], len(nw)]; bad = [(rng.choice(newt[abs(newt - d[0]) > 60]),) + d[1:] for d in nw]
        for x in (nw, bad): t1 = b[0] + alln(th, b, old(c) + x); r.append((near(t1, r[1]) - near(t0, r[1])) - (near(t1, r[0]) - near(t0, r[0])))
        rows.append(["prosp", c] + r + [np.nan] * 2)
    pd.DataFrame(rows).to_csv(O / f"part_tests{i}.csv", index=False)
if mode == "inject":
    rng = np.random.default_rng(200 + i); th = TH(2); mu, S, Jt, rat, lag, kap = th; rows = []; keys = [c for c in s.D if c in N]
    for j in range(1200 // n):
        c = keys[rng.integers(len(keys))]; short = j % 3 == 0; p = np.exp(rng.uniform(np.log(90), np.log(250))) if short else rng.uniform(250, 700); am = max(B.amp[c], .25); ph = rng.uniform(0, 6.283); e0 = rng.normal(size=20000)
        for stress in (0, 1):
            k2 = kap * (4 if stress else 1); lo, hi = s.D[c][0][0].min(), s.D[c][0][0].max(); g = np.arange(lo - 6000, hi + 3000, 10.); dw = rng.normal(size=len(g)) * np.sqrt(k2 * .01); w = np.cumsum(dw); w -= np.interp(lo, g, w)
            if not stress: w = np.where(g < lo, w, np.where(g > hi, w - np.interp(hi, g, w), 0))
            f = lambda t, l=0.: np.cos(2 * np.pi * (t - T0) / p - ph - l + np.interp(t, g, w))
            bs = [(t, am * q * f(t) + 6 + rng.normal(size=len(t)) * np.hypot(e, s.JIT), e) for (t, y, e), q in zip(s.D[c], (1, .9))]; po = None
            if c in s.Pg: t, y, e, fl = s.Pg[c]; po = (t, 1.8 * am * f(t, s.lag) + rng.normal(size=len(t)) * np.hypot(e, s.JIT * 1.5), e, fl)
            ty = rng.multivariate_normal(mu, S); X = []
            for d in N[c]: X.append((d[0], np.where(np.isfinite(d[1]), 22.5 - 1.0857 * 6 + ty + rng.multivariate_normal(np.zeros(3), Jt) - 1.0857 * rat * am * f(np.array([d[0]]), lag)[0] + rng.normal(size=3) * np.nan_to_num(d[2]), np.nan), d[2], d[3]))
            b = s.base(c, bs, po, ps1=po is not None); r = [stress, p]
            for x in ([], [d for d in X if not d[3]], X): q = s.pick(b[0] + alln(th, b, x)); r += [q[0], q[1]]
            rows.append(r)
    pd.DataFrame(rows).to_csv(O / f"part_inject{i}.csv", index=False)
if mode == "all":
    hh = {c: 1 - k for k in (0, 1) for c in A[k]}; rows = []
    for c in list(s.D)[i::n]:
        d = N.get(c, []); th = TH(hh.get(c, 2)); b = s.base(c); p = s.pick(b[0] + alln(th, b, d)); u = s.pick(b[0] + alln(th, b, old(c))); L = []
        if p[1] >= 9:
            for j in range(len(d)): L.append(s.pick(b[0] + alln(th, b, d[:j] + d[j + 1:])))
            if c in s.Pg: b2 = s.base(c, ps1=False); L.append(s.pick(b2[0] + alln(th, b2, d)))
        rows.append([c, *p, u[0], u[1], len(d), sum(x[3] for x in d), all(abs(q[0] / p[0] - 1) < .05 for q in L) if L else p[1] >= 9, min([q[1] if abs(q[0] / p[0] - 1) < .05 else -q[1] for q in L], default=p[1])])
    pd.DataFrame(rows, columns=["cid", "P4", "sec4", "alt4", "P4old", "sec4old", "n_jhk", "n_new", "robust", "min_loo"]).to_csv(O / f"part_all{i}.csv", index=False)
