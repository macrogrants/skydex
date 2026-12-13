"""RCB-like fade screen on deepvar PFAC curves (RULES frozen 2026-12-12 in
work/muse_rcb/RULES.md). Usage: 01_rcb.py <real|scramble|inverted|inject> [test_n]
1 worker per launch. Thread vars BEFORE numpy. Read-only deepvar inputs."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
import numpy as np, pandas as pd

ROOT = "."
SRC = f"{ROOT}/work/muse_deepvar/results"
OUT = f"{ROOT}/work/muse_rcb/results"
os.makedirs(OUT, exist_ok=True)
mode = sys.argv[1]
test_n = int(sys.argv[2]) if len(sys.argv) > 2 else 0

lc = pd.read_parquet(f"{SRC}/lightcurves.parquet")
samp = pd.read_csv(f"{SRC}/sample.csv")
cov = pd.read_csv(f"{SRC}/lc_coverage.csv")
assert len(lc) == 328365, f"point count {len(lc)} != 328365"
assert lc.rid.nunique() == 2656, f"rid count {lc.rid.nunique()} != 2656"
assert len(samp) == 2656
searchable = cov.loc[cov.searchable == True, "rid"].tolist()  # noqa: E712
assert len(searchable) == 2649, len(searchable)
print(f"verified: {len(lc)} points, {lc.rid.nunique()} rids, {len(searchable)} searchable", flush=True)

off = pd.read_csv(f"{SRC}/ensemble_offsets.csv")
corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
lc["fluxc"] = lc.flux.values / (1 + lc.c.values); lc["errc"] = lc.err.values / (1 + lc.c.values)
med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
lc["medf"] = med.values
lc["y"] = lc.fluxc.values / med.values - 1.0; lc["dy"] = lc.errc.values / med.values
jit = pd.read_csv(f"{SRC}/jitter.csv").set_index("filt")["jitter"].to_dict()
lc["dyt"] = np.sqrt(lc.dy.values**2 + np.array([jit[x] for x in lc.filt.values])**2)
print(f"jitter {jit}; corrected cells={sum(1 for v in corr.values() if v!=0)}", flush=True)

# listed wild cells (RULES sec.4): (rid,date,filt)
WILD = {(61772,"2026-10-07","f158"),(61772,"2026-10-14","f087"),(61772,"2026-12-06","f087"),
        (72628,"2026-10-10","f158"),(72628,"2026-10-14","f184"),(72628,"2026-10-29","f184"),
        (99675,"2026-10-14","f184"),(99675,"2026-10-29","f184"),(99675,"2026-11-06","f184"),
        (134116,"2026-10-07","f158"),(134116,"2026-10-10","f158")}
lc["wildcell"] = [(int(r), str(d), str(f)) in WILD for r, d, f in zip(lc.rid.values, lc.date.values, lc.filt.values)]
print(f"wild-cell points total={int(lc.wildcell.sum())} cells={len(WILD)}", flush=True)

def ab(f):
    return 31.4 - 2.5*np.log10(f) if np.isfinite(f) and f > 0 else np.nan

def tiers(rid):
    s = samp.set_index("rid").loc[rid]
    C1 = ab(s.f_f087) - ab(s.f_f158); C2 = ab(s.f_f129) - ab(s.f_f158); C3 = ab(s.f_f158) - ab(s.f_f184)
    AB158 = ab(s.f_f158)
    if not np.isfinite(C1):
        ct = "unknown"
    elif C1 < -1.0: ct = "B"
    elif C1 <= 0.50: ct = "W"
    elif C1 <= 1.00: ct = "M"
    else: ct = "R"
    mt = "Bright" if AB158 < 19.0 else ("Mid" if AB158 < 20.5 else "Faint")
    return float(AB158), float(C1), float(C2), float(C3), ct, mt

samp_idx = samp.set_index("rid")
groups = dict(tuple(lc.groupby("rid", observed=True)))

def screen_metrics(y, dyt, dates, filts, wild):
    """Frozen sec.3 screen. Returns raw/post-wild counts and pass; y/dates/filts are slot arrays."""
    deep_raw = (y <= -0.50) & (y/np.maximum(dyt, 1e-12) <= -8.0)
    def counts(deep):
        if not deep.any():
            return dict(n_deep=0, n_deep_dates=0, n_deep_filts=0, top_date_frac=0.0,
                        deep_dates="", deep_filts="", deepest_y=np.nan, deepest_snr=np.nan)
        dd, dc = np.unique(dates[deep], return_counts=True)
        ff = sorted(set(filts[deep].tolist()))
        k = int(np.argmin(y[deep]))
        yd = y[deep]; sd = y[deep]/np.maximum(dyt[deep], 1e-12)
        return dict(n_deep=int(deep.sum()), n_deep_dates=int(len(dd)), n_deep_filts=int(len(ff)),
                    top_date_frac=float(dc.max()/deep.sum()),
                    deep_dates=";".join(dd.tolist()), deep_filts=";".join(ff),
                    deepest_y=float(yd[k]), deepest_snr=float(sd[k]))
    raw = counts(deep_raw)
    post = counts(deep_raw & ~wild)
    passed = int(post["n_deep_dates"] >= 2 and post["n_deep"] >= 3 and post["top_date_frac"] <= 0.70
                 and post["n_deep_filts"] >= 2)
    return raw, post, passed, deep_raw

def run_star(rid, mutate=None, rng=None, y_inj=None):
    g = groups[rid]
    y = g.y.values.copy(); dyt = g.dyt.values
    dates = g.date.values.astype(str); filts = g.filt.values.astype(str); wild = g.wildcell.values
    if mutate == "inverted":
        y = -y
    elif mutate == "scramble":
        for fl in np.unique(filts):
            m = filts == fl; y[m] = rng.permutation(y[m])
    if y_inj is not None:
        y = y_inj
    raw, post, passed, deep_raw = screen_metrics(y, dyt, dates, filts, wild)
    AB158, C1, C2, C3, ct, mt = tiers(rid)
    nd = ~deep_raw
    base_med = float(np.median(y[nd])) if nd.any() else np.nan
    base_mad = float(1.4826*np.median(np.abs(y[nd]-base_med))) if nd.any() else np.nan
    r = dict(rid=int(rid), ra=float(samp_idx.loc[rid, "ra"]), dec=float(samp_idx.loc[rid, "dec"]),
             n=int(len(g)), ndate_total=int(g.date.nunique()), AB158=AB158, C_087_158=C1, C_129_158=C2,
             C_158_184=C3, colour_tier=ct, mag_tier=mt,
             n_wildcell_points=int(wild.sum()), n_wildcell_deep_raw=int((deep_raw & wild).sum()),
             base_med_nondeep=base_med, base_mad_nondeep=base_mad, screen_pass=passed)
    for pfx, d in (("raw", raw), ("post", post)):
        for k, v in d.items():
            r[f"{k}_{pfx}"] = v
    return r

t_start = time.time()
if mode in ("real", "scramble", "inverted"):
    rids_all = sorted(int(x) for x in searchable)
    if test_n:
        rids_all = rids_all[:test_n]
    rng = np.random.default_rng(20261212)
    rows = []
    for i, rid in enumerate(rids_all):
        rows.append(run_star(rid, mutate=(None if mode == "real" else mode), rng=rng))
        if (i+1) % 500 == 0:
            print(f"{mode} {i+1}/{len(rids_all)} elapsed {time.time()-t_start:.0f}s "
                  f"pass={sum(r['screen_pass'] for r in rows)} rawdeep={sum(r['n_deep_raw']>0 for r in rows)}", flush=True)
    out = pd.DataFrame(rows)
    fn = f"{OUT}/screen_{mode}{'_test' if test_n else ''}.csv"; out.to_csv(fn, index=False)
    print(f"DONE {mode} n={len(out)} pass={int(out.screen_pass.sum())} "
          f"rawdeep_stars={int((out.n_deep_raw>0).sum())} postdeep_stars={int((out.n_deep_post>0).sum())} "
          f"elapsed={time.time()-t_start:.0f}s -> {fn}", flush=True)
    print(out.sort_values(["screen_pass", "deepest_y_post"], ascending=[False, True]).head(20).to_string(index=False), flush=True)
    if mode == "real":
        diag = out[out.n_deep_raw > 0].copy()
        diag.to_csv(f"{OUT}/diagnostics.csv", index=False)
        print(f"diagnostics (raw deep>=1): {len(diag)} stars -> diagnostics.csv", flush=True)
        tc = out.groupby(["colour_tier", "mag_tier"]).size().unstack(fill_value=0)
        print("tier counts:\n" + tc.to_string(), flush=True)
        tc.to_csv(f"{OUT}/tier_counts.csv")

elif mode == "inject":
    def chi2dof(g): return float(np.sum((g.y.values/g.dyt.values)**2)/max(len(g)-1, 1))
    chi = {r: chi2dof(groups[r]) for r in searchable}
    const_pool = [r for r in searchable if chi[r] < 2.0]
    print(f"constant pool chi2dof(jitter)<2: {len(const_pool)} of {len(searchable)}", flush=True)
    rng = np.random.default_rng(20261212)
    sel400 = rng.choice(np.array(sorted(const_pool)), size=min(400, len(const_pool)), replace=False)
    sel150 = rng.choice(sel400, size=min(150, len(sel400)), replace=False)
    try:
        dv = pd.read_csv(f"{SRC}/injections_eclipse.csv")
        dv_rids = sorted(dv.rid.unique().tolist())
        match = (dv_rids == sorted(int(x) for x in sel150))
        print(f"sel150 matches deepvar injections_eclipse rids: {match} (dv n={len(dv_rids)})", flush=True)
        if not match:
            print("  using deepvar rid set as subset (provenance differs)", flush=True)
            sel150 = np.array(dv_rids)
    except Exception as e:
        print(f"deepvar rid check failed: {e!r}", flush=True)
    cfgs = [(2, 0.50), (2, 0.75), (2, 0.90), (1, 0.75), (1, 0.90)]
    print(f"injection configs={cfgs} stars={len(sel150)} total={len(cfgs)*len(sel150)}", flush=True)
    rows = []
    rngI = np.random.default_rng(20261212)
    for (ndates, depth) in cfgs:
        for rid in sel150:
            rid = int(rid); g = groups[rid]
            y0 = g.y.values.copy(); dates = g.date.values.astype(str)
            ud = sorted(set(dates.tolist()))
            chosen = rngI.choice(np.array(ud), size=min(ndates, len(ud)), replace=False)
            m = np.isin(dates, chosen)
            yi = y0.copy(); yi[m] = (1.0+y0[m])*(1.0-depth) - 1.0
            r = run_star(rid, y_inj=yi)
            r.update(nfade_dates=int(ndates), depth_inj=float(depth),
                     fade_dates_inj=";".join(sorted(str(x) for x in chosen)))
            rows.append(r)
        sub = [r for r in rows if r["nfade_dates"] == ndates and r["depth_inj"] == depth]
        print(f"inject ndates={ndates} depth={depth}: pass {sum(r['screen_pass'] for r in sub)}/{len(sub)} "
              f"elapsed {time.time()-t_start:.0f}s", flush=True)
    out = pd.DataFrame(rows); fn = f"{OUT}/injections_rcb.csv"; out.to_csv(fn, index=False)
    print(f"DONE inject n={len(out)} elapsed={time.time()-t_start:.0f}s -> {fn}", flush=True)
else:
    raise SystemExit(f"unknown mode {mode}")
