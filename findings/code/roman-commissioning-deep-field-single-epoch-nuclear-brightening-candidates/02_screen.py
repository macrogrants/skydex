import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import numpy as np, pandas as pd

OUT = "work/muse_tdenuc"
rng = np.random.default_rng(20261213)
P = pd.read_parquet(f"{OUT}/points.parquet")
P["filt"] = P.filt.astype(str).str.lower()
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print(s, flush=True)

# ---- date units ----
def wmean(f, e):
    f = np.asarray(f, float); e = np.asarray(e, float); w = 1 / e**2
    return float(np.sum(w * f) / np.sum(w)), float(1 / np.sqrt(np.sum(w)))

rows = []
for (prog, tid, kind, filt, date), g in P.groupby(["prog", "tid", "kind", "filt", "date"]):
    f02, e02 = wmean(g.f02, g.e02)
    ok4 = np.isfinite(g.f04) & np.isfinite(g.e04) & (g.e04 > 0)
    f04, e04 = wmean(g.f04[ok4], g.e04[ok4]) if ok4.sum() else (np.nan, np.nan)
    sub = g.f02.to_numpy(float)
    rows.append(dict(prog=prog, tid=int(tid), kind=kind, filt=filt, date=date,
                     f02=f02, e02=e02, f04=f04, e04=e04, nsub=len(g),
                     sub_maxdev=float(np.max(np.abs(sub - f02)) / abs(f02)) if f02 != 0 else np.nan))
D = pd.DataFrame(rows)
log("date units", len(D), D.groupby(["prog", "kind"]).size().to_dict())

# ---- ensemble normalisation from stars ----
ren = []
D["f02n"], D["e02n"], D["f04n"], D["e04n"] = D.f02, D.e02, D.f04, D.e04
for (prog, filt), g in D[D.kind == "star"].groupby(["prog", "filt"]):
    mind = 2 if prog in ("1049", "1062") else 3
    cnt = g.groupby("tid")["date"].nunique()
    keep_tids = cnt[cnt >= mind].index
    gg = g[g.tid.isin(keep_tids)].copy()
    _w = 1.0 / gg.e02.to_numpy(float) ** 2
    _s = pd.DataFrame(dict(tid=gg.tid.to_numpy(), wf=gg.f02.to_numpy(float) * _w, w=_w)).groupby("tid").sum()
    med = _s.wf / _s.w
    gg["ratio"] = gg.f02.to_numpy(float) / gg.tid.map(med).to_numpy(float)
    for date, gd in gg.groupby("date"):
        r = gd.ratio.to_numpy(float); r = r[np.isfinite(r) & (r > 0)]
        R = float(np.median(r)); floor = float(1.4826 * np.median(np.abs(np.log(r) - np.median(np.log(r)))))
        ren.append(dict(prog=prog, filt=filt, date=date, R=R, floor=floor, nstars=len(r)))
REN = pd.DataFrame(ren)
log("renorm cells", len(REN)); print(REN.to_string(index=False))
renmap = REN.set_index(["prog", "filt", "date"])
idx = D.set_index(["prog", "filt", "date"]).index
Rv = renmap.reindex(idx).R.to_numpy(float); Fl = renmap.reindex(idx).floor.to_numpy(float)
D["R"] = Rv; D["floor"] = Fl
ok = np.isfinite(Rv) & (Rv > 0)
for c, cn in (("f02", "f02n"), ("e02", "e02n"), ("f04", "f04n"), ("e04", "e04n")):
    D.loc[ok, cn] = D.loc[ok, c] / Rv[ok]
D.to_parquet(f"{OUT}/datepoints.parquet", index=False)
REN.to_csv(f"{OUT}/renorm.csv", index=False)

# ---- LOO screen ----
def loo_series(f, e, f4, e4, floors, subdev, sign=+1):
    """f,e,... normalised date-unit arrays (one filter). Returns list of dicts per date."""
    n = len(f); out = []
    for i in range(n):
        m = np.ones(n, bool); m[i] = False
        if m.sum() == 0: continue
        base, ebase = wmean(f[m], e[m])
        fb = floors[m]; floor_basebar = float(np.sqrt(np.sum(fb**2)) / fb.size) if fb.size else 0.0
        if base == 0 or not np.isfinite(base): continue
        frac = (f[i] - base) / base
        ef = np.sqrt((e[i] / f[i])**2 + (ebase / base)**2 + floors[i]**2 + floor_basebar**2) if f[i] != 0 else np.inf
        z = frac / ef if np.isfinite(ef) and ef > 0 else 0.0
        # aper04 LOO
        if np.isfinite(f4[i]) and np.isfinite(f4[m]).all():
            b4, _ = wmean(f4[m], e4[m]); frac4 = (f4[i] - b4) / b4 if b4 not in (0, np.nan) else np.nan
        else:
            frac4 = np.nan
        others_ok = bool(np.all(np.abs(f[m] - base) / abs(base) <= np.maximum(0.20, 3 * floors[m])))
        passed = (sign * frac >= 0.25 and sign * z >= 5 and f[i] / e[i] >= 8 and base / ebase >= 8
                  and (not np.isfinite(subdev[i]) or subdev[i] <= 0.20) and others_ok)
        gate4 = bool(np.isfinite(frac4) and sign * frac4 >= 0.15)
        out.append(dict(i=i, frac=frac, err=ef, z=z, frac04=frac4, base=base,
                        passed=bool(passed), gate04=gate4, others_ok=others_ok))
    return out

def screen_frame(df, sign=+1):
    recs = []
    for (prog, tid, kind, filt), g in df.groupby(["prog", "tid", "kind", "filt"]):
        g = g.sort_values("date")
        if len(g) < 2: continue
        if prog == "1084" and len(g) < 3: continue
        res = loo_series(g.f02n.to_numpy(float), g.e02n.to_numpy(float), g.f04n.to_numpy(float),
                         g.e04n.to_numpy(float), g.floor.to_numpy(float), g.sub_maxdev.to_numpy(float), sign)
        for r in res:
            recs.append(dict(prog=prog, tid=int(tid), kind=kind, filt=filt, date=g.date.iloc[r["i"]],
                             ndates=len(g), frac=r["frac"], err=r["err"], z=r["z"], frac04=r["frac04"],
                             passed=r["passed"], gate04=r["gate04"]))
    return pd.DataFrame(recs)

log("screening galaxies (brightening)...")
G = screen_frame(D[D.kind == "galaxy"], +1)
log("galaxy LOO rows", len(G), "PASS", int(G.passed.sum()) if len(G) else 0, "PASS+gate04", int((G.passed & G.gate04).sum()) if len(G) else 0)
log("screening stars (brightening control)...")
S = screen_frame(D[D.kind == "star"], +1)
log("star LOO rows", len(S), "PASS", int(S.passed.sum()) if len(S) else 0, "PASS+gate04", int((S.passed & S.gate04).sum()) if len(S) else 0)
log("screening galaxies (fading control)...")
GF = screen_frame(D[D.kind == "galaxy"], -1)
log("galaxy fading PASS", int(GF.passed.sum()) if len(GF) else 0, "PASS+gate04", int((GF.passed & GF.gate04).sum()) if len(GF) else 0)
G.to_csv(f"{OUT}/loo_galaxies.csv", index=False); S.to_csv(f"{OUT}/loo_stars.csv", index=False)
GF.to_csv(f"{OUT}/loo_galaxies_fading.csv", index=False)

def candidates_from(L, label):
    P_ = L[L.passed & L.gate04]
    if not len(P_): return pd.DataFrame()
    agg = P_.groupby(["prog", "tid", "kind"]).agg(ndates_pass=("date", "nunique"), nfilter=("filt", "nunique"),
                                                  maxz=("z", "max"), maxfrac=("frac", "max")).reset_index()
    det = P_.sort_values("z", ascending=False).drop_duplicates(["prog", "tid", "kind"], keep="first")[["prog", "tid", "kind", "date", "filt"]]
    det = det.rename(columns=dict(date="best_date", filt="best_filt"))
    C = agg.merge(det, on=["prog", "tid", "kind"])
    C["cls"] = np.where(C.ndates_pass == 1, label + "-single-date", label + "-multi-date")
    C["field_class"] = np.where(C.prog.isin(["1049", "1062"]), "two-date", "multi-date")
    return C

CAND = candidates_from(G, "bright")
STAR_C = candidates_from(S, "bright")
FADE_C = candidates_from(GF, "fading")
for nm, C in (("candidates", CAND), ("star_candidates", STAR_C), ("fading_candidates", FADE_C)):
    C.to_csv(f"{OUT}/{nm}.csv", index=False)
    log(nm, len(C), C.groupby(["prog", "cls"]).size().to_dict() if len(C) else {})

# testable denominators
testable = D[D.kind == "galaxy"].groupby(["prog", "tid", "filt"]).size().reset_index(name="nd")
testable = testable[((testable.prog != "1084") & (testable.nd >= 2)) | ((testable.prog == "1084") & (testable.nd >= 3))]
den = testable.groupby("prog")["tid"].nunique()
log("testable galaxies per prog (any filter):", den.to_dict())
testable.to_csv(f"{OUT}/testable.csv", index=False)

# ---- scrambles ----
pass_keys = CAND[CAND.cls == "bright-single-date"][["prog", "tid"]].drop_duplicates() if len(CAND) else pd.DataFrame(columns=["prog", "tid"])
gal_tids = D[D.kind == "galaxy"][["prog", "tid"]].drop_duplicates()
rand_keys = []
for prog, g in gal_tids.groupby("prog"):
    k = min(500, len(g)); sel = rng.choice(g.tid.to_numpy(), size=k, replace=False)
    rand_keys.append(pd.DataFrame(dict(prog=prog, tid=sel, src="random")))
if len(pass_keys): rand_keys.append(pass_keys.assign(src="passer"))
SCK = pd.concat(rand_keys, ignore_index=True).drop_duplicates(["prog", "tid", "src"]) if rand_keys else pass_keys.assign(src=[])
scr_rows = []
Dg = {(p, t, f): g for (p, t, f), g in D[D.kind == "galaxy"].groupby(["prog", "tid", "filt"])}
for r in SCK.itertuples():
    anypass_real = False; nperm_pass = 0; nperm_tot = 0
    series = [(f, g) for (p, t, f), g in Dg.items() if p == r.prog and t == r.tid and
              ((p != "1084" and len(g) >= 2) or (p == "1084" and len(g) >= 3))]
    if r.src == "random" and len(series) > 1:  # Amendment A1: one seeded-random testable filter
        series = [series[int(rng.integers(len(series)))]]
    for filt, g in series:
        g = g.sort_values("date")
        f = g.f02n.to_numpy(float); e = g.e02n.to_numpy(float); f4 = g.f04n.to_numpy(float); e4 = g.e04n.to_numpy(float)
        fl = g.floor.to_numpy(float); sd = g.sub_maxdev.to_numpy(float)
        real = loo_series(f, e, f4, e4, fl, sd, +1)
        if any(x["passed"] and x["gate04"] for x in real): anypass_real = True
        for _ in range(200):
            perm = rng.permutation(len(f))
            rp = loo_series(f[perm], e[perm], f4[perm], e4[perm], fl[perm], sd[perm], +1)
            nperm_tot += 1
            if any(x["passed"] and x["gate04"] for x in rp): nperm_pass += 1
    scr_rows.append(dict(prog=r.prog, tid=int(r.tid), src=r.src, real_pass=anypass_real,
                         perm_pass_count=nperm_pass, perm_tot=nperm_tot,
                         p=(1 + nperm_pass) / (1 + nperm_tot) if nperm_tot else np.nan))
SCR = pd.DataFrame(scr_rows); SCR.to_csv(f"{OUT}/scrambles.csv", index=False)
log("scrambles done", len(SCR))

# ---- injections ----
inj_rows = []
for prog, g in testable.groupby("prog"):
    sel = g.iloc[rng.choice(len(g), size=min(1000, len(g)), replace=False)]
    for r in sel.itertuples():
        gg = Dg[(prog, r.tid, r.filt)].sort_values("date")
        j = int(rng.integers(len(gg)))
        for fac in (1.30, 1.50, 2.00):
            f = gg.f02n.to_numpy(float).copy(); e = gg.e02n.to_numpy(float).copy()
            f4 = gg.f04n.to_numpy(float).copy(); e4 = gg.e04n.to_numpy(float).copy()
            f[j] *= fac; e[j] *= fac; f4[j] *= fac; e4[j] *= fac
            res = loo_series(f, e, f4, e4, gg.floor.to_numpy(float), gg.sub_maxdev.to_numpy(float), +1)
            rec = any(x["passed"] and x["gate04"] for x in res)
            inj_rows.append(dict(prog=prog, tid=int(r.tid), filt=r.filt, factor=fac, injected_date=gg.date.iloc[j], recovered=bool(rec)))
INJ = pd.DataFrame(inj_rows); INJ.to_csv(f"{OUT}/injections.csv", index=False)
if len(INJ):
    log("injection recovery:\n" + INJ.groupby(["prog", "factor"])["recovered"].agg(["mean", "size"]).to_string())

open(f"{OUT}/02_log.txt", "w").write("\n".join(LOG) + "\n")
print("DONE02")
