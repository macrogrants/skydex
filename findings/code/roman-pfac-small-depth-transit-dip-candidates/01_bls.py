"""Small-depth transit BLS on bright subset of deepvar PFAC curves
(RULES frozen 2026-12-13 in work/muse_transits/RULES.md).
Usage: 01_bls.py <real|scramble|inverted|inject> [test_n]
1 worker. Thread vars BEFORE numpy.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
import numpy as np, pandas as pd
from astropy.timeseries import BoxLeastSquares

ROOT = "."
SRC = f"{ROOT}/work/muse_deepvar/results"
OUT = f"{ROOT}/work/muse_transits/results"
os.makedirs(OUT, exist_ok=True)
mode = sys.argv[1]
test_n = int(sys.argv[2]) if len(sys.argv) > 2 else 0

lc = pd.read_parquet(f"{SRC}/lightcurves.parquet")
samp = pd.read_csv(f"{SRC}/sample.csv")
cov = pd.read_csv(f"{SRC}/lc_coverage.csv")
assert len(lc) == 328365, f"point count {len(lc)} != 328365"
assert lc.rid.nunique() == 2656, f"rid count {lc.rid.nunique()} != 2656"
assert len(samp) == 2656
searchable0 = cov.loc[cov.searchable == True, "rid"].tolist()  # noqa: E712
assert len(searchable0) == 2649, len(searchable0)
print(f"verified: {len(lc)} points, {lc.rid.nunique()} rids, {len(searchable0)} searchable", flush=True)

off = pd.read_csv(f"{SRC}/ensemble_offsets.csv")
corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
lc["fluxc"] = lc.flux.values / (1 + lc.c.values); lc["errc"] = lc.err.values / (1 + lc.c.values)
med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
lc["y"] = lc.fluxc.values / med.values - 1.0; lc["dy"] = lc.errc.values / med.values
jit = pd.read_csv(f"{SRC}/jitter.csv").set_index("filt")["jitter"].to_dict()
lc["dyt"] = np.sqrt(lc.dy.values**2 + np.array([jit[x] for x in lc.filt.values])**2)
print(f"jitter {jit}; corrected cells={sum(1 for v in corr.values() if v!=0)}", flush=True)

# --- bright subset (RULES sec.2, frozen) ---
samp_idx = samp.set_index("rid")
f158 = samp_idx["f_f158"]
mag158 = (31.4 - 2.5*np.log10(f158.clip(lower=1e-9))).to_dict()
gstats = lc.groupby("rid", observed=True).agg(med_dy=("dy", "median"), med_dyt=("dyt", "median"))
bright_rows = []
for rid in searchable0:
    m = float(mag158[rid]); mdy = float(gstats.loc[rid, "med_dy"]); mdyt = float(gstats.loc[rid, "med_dyt"])
    ok = int((m <= 19.0) and (mdy <= 0.0025) and (mdyt <= 0.0165))
    bright_rows.append(dict(rid=int(rid), mag158=m, med_dy=mdy, med_dyt=mdyt,
                            ra=float(samp_idx.loc[rid, "ra"]), dec=float(samp_idx.loc[rid, "dec"]),
                            bright_ok=ok))
bright = pd.DataFrame(bright_rows)
bright.to_csv(f"{OUT}/bright_subset.csv", index=False)
rids_bright = sorted(bright.loc[bright.bright_ok == 1, "rid"].tolist())
print(f"BRIGHT SUBSET: n={len(rids_bright)} of {len(searchable0)} searchable "
      f"(mag158 range {bright.loc[bright.bright_ok==1,'mag158'].min():.2f}-{bright.loc[bright.bright_ok==1,'mag158'].max():.2f}, "
      f"med_dy max {bright.loc[bright.bright_ok==1,'med_dy'].max():.5f})", flush=True)

T = float(lc.mjd.max() - lc.mjd.min())
BANDS = [(0.50, 1.00, [0.02, 0.04, 0.08]),
         (1.00, 3.00, [0.04, 0.08, 0.16, 0.24]),
         (3.00, 10.0, [0.08, 0.16, 0.32, 0.64])]
GRIDS = []
for lo, hi, durs in BANDS:
    freq = np.arange(1.0/hi, 1.0/lo, 1.0/(10*T))
    GRIDS.append((1.0/freq, np.array(durs, dtype=float)))
groups = dict(tuple(lc.groupby("rid", observed=True)))

def bls_best(t, y, dy, dates):
    best = None
    for periods, durs in GRIDS:
        bls = BoxLeastSquares(t, y, dy)
        res = bls.power(periods, durs, objective="snr")
        k = int(np.argmax(res.power))
        cand = (float(res.power[k]), float(res.period[k]), float(res.duration[k]), float(res.transit_time[k]))
        if best is None or cand[0] > best[0]:
            best = cand
    snr_pow, P, dur, t0 = best
    bls = BoxLeastSquares(t, y, dy)
    stats_failed = 0
    try:
        st = bls.compute_stats(P, dur, t0)
        depth = float(np.asarray(st["depth"])[0]); derr = float(np.asarray(st["depth"])[1])
        d_odd = float(np.asarray(st["depth_odd"])[0]); d_even = float(np.asarray(st["depth_even"])[0])
        d_half = float(np.asarray(st["depth_half"])[0]) if "depth_half" in st else np.nan
    except Exception:
        stats_failed = 1
        cen0 = ((t - t0 + 0.5*P) % P) - 0.5*P; im0 = np.abs(cen0) <= 0.5*dur
        w = 1.0/np.maximum(dy, 1e-12)**2
        if im0.sum() and (~im0).sum():
            depth = float(np.sum(w[~im0]*y[~im0])/np.sum(w[~im0]) - np.sum(w[im0]*y[im0])/np.sum(w[im0]))
            derr = float(np.sqrt(1.0/np.sum(w[im0]) + 1.0/np.sum(w[~im0])))
        else:
            depth = 0.0; derr = np.nan
        d_odd = d_even = d_half = np.nan
    cen = ((t - t0 + 0.5*P) % P) - 0.5*P
    inmask = np.abs(cen) <= 0.5*dur
    n_in = int(inmask.sum())
    w = 1.0/np.maximum(dy, 1e-12)**2
    if n_in:
        cycles = np.rint((t[inmask] - t0)/P).astype(int)
        din = dates[inmask]; yin = y[inmask]; win = w[inmask]
        n_dates = int(len(np.unique(din))); n_cyc = int(len(np.unique(cycles)))
        deep_dates = set(din[yin <= -0.5*depth].tolist()) if depth > 0 else set()
        udates, cnts = np.unique(din, return_counts=True); top_frac = float(cnts.max()/n_in)
        top_date = udates[int(np.argmax(cnts))]
        n_odd = int(np.sum(cycles % 2 == 1)); n_even = int(np.sum(cycles % 2 == 0))
        # cut 10: depth excluding top date (weighted, vs all OOT weighted mean)
        keep_in = din != top_date
        out_mask = ~inmask
        if keep_in.sum() and out_mask.sum():
            d_excl = float(np.sum(w[out_mask]*y[out_mask])/np.sum(w[out_mask])
                           - np.sum(win[keep_in]*yin[keep_in])/np.sum(win[keep_in]))
        else:
            d_excl = np.nan
        # per-date in-transit weighted means <= -0.3*depth
        n_perdate_deep = 0
        for dte in np.unique(din):
            m = din == dte
            wm = float(np.sum(win[m]*yin[m])/np.sum(win[m])) if win[m].sum() > 0 else np.nan
            if np.isfinite(wm) and wm <= -0.3*depth:
                n_perdate_deep += 1
    else:
        n_dates = n_cyc = n_odd = n_even = 0; deep_dates = set(); top_frac = 0.0
        d_excl = np.nan; n_perdate_deep = 0; top_date = ""
    if n_odd >= 2 and n_even >= 2:
        mx = max(d_odd, d_even); mn = min(d_odd, d_even)
        oe_ratio = mn/mx if mx > 0 else np.nan
        oe_ok = int((oe_ratio >= 0.30) and (mn >= 0.25*depth))
    else:
        oe_ratio = np.nan; oe_ok = -1
    depth_snr = (depth/derr if derr and derr > 0 else np.nan)
    screen = int((snr_pow >= 7.0) and (0.005 <= depth <= 0.15)
                 and np.isfinite(depth_snr) and (depth_snr >= 7.0)
                 and (n_in >= 6) and (n_dates >= 2) and (n_cyc >= 2)
                 and (len(deep_dates) >= 2) and (top_frac <= 0.70) and (oe_ok != 0)
                 and np.isfinite(d_excl) and (d_excl >= 0.5*depth) and (d_excl >= 0.005)
                 and (n_perdate_deep >= 2))
    overlap_diag = int((snr_pow >= 7.0) and (depth > 0.15) and np.isfinite(depth_snr) and (depth_snr >= 7.0))
    return dict(P_best=P, snr_pow=snr_pow, duration=dur, transit_time=t0,
                depth=depth, depth_err=derr, depth_snr=depth_snr,
                depth_odd=d_odd, depth_even=d_even, depth_half=d_half,
                oe_ratio=oe_ratio, oe_ok=oe_ok, n_in=n_in, n_dates_in=n_dates,
                n_cycles_in=n_cyc, n_dates_deep=len(deep_dates), dates_deep=";".join(sorted(deep_dates)),
                top_date_frac=top_frac, top_date=str(top_date), depth_excl_top=d_excl,
                n_perdate_deep=n_perdate_deep,
                n_odd_in=n_odd, n_even_in=n_even,
                stats_failed=stats_failed, screen_pass=screen, overlap_diag=overlap_diag)

def run_star(rid, mutate=None, seed_rng=None):
    g = groups[rid]
    t = g.mjd.values; y = g.y.values.copy(); dy = g.dyt.values
    dates = g.date.values; filts = g.filt.values
    if mutate == "inverted":
        y = -y
    elif mutate == "scramble":
        for fl in np.unique(filts):
            m = filts == fl; y[m] = seed_rng.permutation(y[m])
    r = bls_best(t, y, dy, dates)
    r.update(rid=int(rid), ra=float(samp_idx.loc[rid, "ra"]), dec=float(samp_idx.loc[rid, "dec"]),
             n=int(len(g)), ndate_total=int(g.date.nunique()))
    return r

t_start = time.time()
if mode in ("real", "scramble", "inverted"):
    rids_all = list(rids_bright)
    if test_n: rids_all = rids_all[:test_n]
    rng = np.random.default_rng(20261213)
    rows = []
    for i, rid in enumerate(rids_all):
        mut = None if mode == "real" else mode
        rows.append(run_star(rid, mutate=mut, seed_rng=rng))
        if (i+1) % 100 == 0:
            print(f"{mode} {i+1}/{len(rids_all)} elapsed {time.time()-t_start:.0f}s passes={sum(r['screen_pass'] for r in rows)} overlap={sum(r['overlap_diag'] for r in rows)}", flush=True)
    out = pd.DataFrame(rows)
    fn = f"{OUT}/bls_{mode}{'_test' if test_n else ''}.csv"; out.to_csv(fn, index=False)
    print(f"DONE {mode} n={len(out)} passes={int(out.screen_pass.sum())} overlap_diag={int(out.overlap_diag.sum())} "
          f"maxsnr={out.snr_pow.max():.2f} elapsed={time.time()-t_start:.0f}s -> {fn}", flush=True)
    print(out.sort_values("snr_pow", ascending=False).head(15).to_string(index=False), flush=True)

elif mode == "inject":
    def chi2dof(g): return float(np.sum((g.y.values/g.dyt.values)**2)/max(len(g)-1, 1))
    chi = {r: chi2dof(groups[r]) for r in rids_bright}
    const_pool = sorted([r for r in rids_bright if chi[r] < 2.0])
    print(f"constant pool chi2dof<2: {len(const_pool)} of {len(rids_bright)} bright", flush=True)
    rng = np.random.default_rng(20261213)
    sel150 = rng.choice(np.array(const_pool), size=min(150, len(const_pool)), replace=False)
    sel150 = [int(x) for x in sel150]
    print(f"injection stars: {len(sel150)}", flush=True)
    cfgs = []
    for D in (0.01, 0.03, 0.10):
        for P in (0.7, 2.0, 5.0, 9.0):
            cfgs.append((P, 0.05, D))
    rows = []
    rngI = np.random.default_rng(20261213)
    for (P, duty, D) in cfgs:
        for rid in sel150:
            g = groups[rid]
            t = g.mjd.values; y = g.y.values.copy(); dy = g.dyt.values; dates = g.date.values
            ph = rngI.random(); phv = (t/P + ph) % 1.0
            fac = np.where(phv < duty, 1.0-D, 1.0); yi = (1+y)*fac - 1.0
            r = bls_best(t, yi, dy, dates)
            prec = int(abs(r["P_best"]-P)/P < 0.03)
            harm = int((abs(r["P_best"]-P/2)/(P/2) < 0.03 or abs(r["P_best"]-2*P)/(2*P) < 0.03) and not prec)
            r.update(rid=rid, P_inj=P, duty_inj=duty, depth_inj=D, period_precise=prec, harmonic=harm)
            rows.append(r)
        sub = [r for r in rows if r["P_inj"] == P and r["depth_inj"] == D]
        print(f"inject depth={D} P={P}: pass {sum(r['screen_pass'] for r in sub)}/{len(sub)} precise {sum(r['period_precise'] for r in sub)} harm {sum(r['harmonic'] for r in sub)} elapsed {time.time()-t_start:.0f}s", flush=True)
    out = pd.DataFrame(rows); fn = f"{OUT}/injections_bls.csv"; out.to_csv(fn, index=False)
    print(f"DONE inject n={len(out)} elapsed={time.time()-t_start:.0f}s -> {fn}", flush=True)
else:
    raise SystemExit(f"unknown mode {mode}")
