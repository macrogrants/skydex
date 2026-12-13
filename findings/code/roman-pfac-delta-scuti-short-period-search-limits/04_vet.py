"""Vetting of screen passers (RULES sec.5 rules 2-9) + diagnostics table.
Usage: 04_vet.py [n_scramble]  (default 200). Diagnostics = non-passers with
amp>=0.04, top 20 by power (RULES amendment 2026-12-13; reporting only)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
sys.path.insert(0, "./code/muse_deltasct")
import numpy as np, pandas as pd
from dslib import ls_best, freq_grid, segment_replication, NEVER_CLAIM, OUT

NSCR = int(sys.argv[1]) if len(sys.argv) > 1 else 200
lc = pd.read_parquet(f"{OUT}/lightcurves_processed.parquet")
prim = lc[lc.primary].copy()
freq = freq_grid(prim.mjd.min(), prim.mjd.max())
ls = pd.read_csv(f"{OUT}/ls_shard0.csv")
groups = dict(tuple(prim.groupby("rid", observed=True)))
rng = np.random.default_rng(20261213)
log = []
def say(s): print(s, flush=True); log.append(str(s))

passers = ls[ls.screen_pass == 1].sort_values("power", ascending=False)
diag = ls[(ls.screen_pass == 0) & (ls.amp >= 0.04)].sort_values("power", ascending=False).head(20)
say(f"screen passers={len(passers)} rids={passers.rid.astype(int).tolist()}")
say(f"diagnostics (amp>=0.04,top20 by power; RULES amendment 2026-12-13) n={len(diag)} rids={diag.rid.astype(int).tolist()}")

def scramble_within(g, y, rng):
    ys = y.copy(); dv = g.date.values; fv = g.filt.values
    for d in np.unique(dv):
        for f in np.unique(fv[dv == d]):
            m = (dv == d) & (fv == f)
            if m.sum() >= 2: ys[m] = rng.permutation(ys[m])
    return ys

def per_filter_periods(g):
    out = {}
    for f, gf in g.groupby("filt", observed=True):
        if len(gf) >= 12:
            out[f] = ls_best(gf.mjd.values, gf.y.values, gf.dyt.values, freq)["P_best"]
    return out

rows = []
targets = pd.concat([passers.assign(kind="passer"), diag.assign(kind="diagnostic")])
for _, r0 in targets.iterrows():
    rid = int(r0.rid); g = groups[rid]; P0 = float(r0.P_best)
    rep, segrows = segment_replication(g, P0)
    # per-filter best periods
    pf = per_filter_periods(g)
    pf_agree = [f for f, p in pf.items() if abs(p-P0)/P0 < 0.03]
    pf_harm = [f for f, p in pf.items() if abs(p-P0/2)/(P0/2) < 0.03 or abs(p-2*P0)/(2*P0) < 0.03]
    # odd/even nights
    dates = sorted(g.date.unique()); halves = []
    for parity in (0, 1):
        ds = [d for i, d in enumerate(dates) if i % 2 == parity]
        gh = g[g.date.isin(ds)]
        halves.append(ls_best(gh.mjd.values, gh.y.values, gh.dyt.values, freq))
    # flag sensitivity (exclude bit30)
    gf2 = g[(g.image_flags.values.astype(np.int64) & (1 << 30)) == 0]
    bf = ls_best(gf2.mjd.values, gf2.y.values, gf2.dyt.values, freq)
    # offset sensitivity (uncorrected)
    bu = ls_best(g.mjd.values, g.y_uncorr.values, g.dyt_uncorr.values, freq)
    has_corr = bool((g.offcorr.values != 0).any())
    # wild-segment sensitivity (generic median|y|>=0.25 segments out)
    segmed = g.groupby(["date", "filt"], observed=True)["y"].median()
    wild_keys = set(segmed[segmed.abs() >= 0.25].index.tolist())
    gw = g[~g.set_index(["date", "filt"]).index.isin(wild_keys)] if wild_keys else g
    bw = ls_best(gw.mjd.values, gw.y.values, gw.dyt.values, freq) if len(gw) >= 20 else dict(P_best=np.nan, amp=np.nan)
    # aper/psf bright vs faint
    ph = (g.mjd.values/P0) % 1.0
    ghi = g[np.cos(2*np.pi*ph) > 0.5]; glo = g[np.cos(2*np.pi*ph) < -0.5]
    def ratio(dd): return float(np.median(dd.aper02.values/np.where(dd.flux.values != 0, dd.flux.values, np.nan))) if len(dd) else np.nan
    # own-star within-segment scrambles (passers only; diagnostics get replication etc.)
    p_scr = np.nan; scr_max = np.nan
    if r0.kind == "passer":
        t0 = time.time(); exceed = 0; mx = 0.0
        for s in range(NSCR):
            ys = scramble_within(g, g.y.values.copy(), rng)
            bs = ls_best(g.mjd.values, ys, g.dyt.values, freq)
            exceed += int(bs["power"] >= float(r0.power)); mx = max(mx, bs["power"])
        p_scr = (1+exceed)/(NSCR+1); scr_max = mx
        say(f"rid {rid} scramble{NSCR} exceed={exceed} p={p_scr:.4f} maxscr={mx:.3f} ({time.time()-t0:.0f}s)")
    aper_ok = int(np.isfinite(ratio(ghi)) and np.isfinite(ratio(glo))
                  and abs(ratio(ghi)/ratio(glo)-1) <= 0.25) if len(ghi) and len(glo) else 0
    row = dict(kind=r0.kind, rid=rid, ra=float(r0.ra), dec=float(r0.dec), P_best=P0,
               power=float(r0.power), fap=float(r0.fap_baluev), amp=float(r0.amp),
               phase_cov=float(r0.phase_cov), n=int(r0.n),
               A_global_sine=rep["A_global_sine"], n_seg_grade=rep["n_seg_grade"],
               n_nights_rep=rep["n_nights_rep"], n_filts_rep=rep["n_filts_rep"],
               rep_nights=rep["rep_nights"], rep_filts=rep["rep_filts"],
               replication_pass=rep["replication_pass"],
               perfilter=";".join(f"{f}:{p:.4f}" for f, p in sorted(pf.items())),
               perfilter_agree=",".join(pf_agree), perfilter_harmonic=",".join(pf_harm),
               oddP=halves[0]["P_best"], evenP=halves[1]["P_best"],
               odd_amp=halves[0]["amp"], even_amp=halves[1]["amp"],
               flag_excl_P=bf["P_best"], flag_excl_amp=bf["amp"],
               uncorr_P=bu["P_best"], uncorr_amp=bu["amp"], has_corrected_points=int(has_corr),
               n_wild_generic=len(wild_keys),
               wild_excl_P=bw["P_best"], wild_excl_amp=bw["amp"],
               p_scramble=p_scr, scramble_max_power=scr_max,
               aper_ratio_bright=ratio(ghi), aper_ratio_faint=ratio(glo), aper_ok=aper_ok,
               never_claim=int(rid in NEVER_CLAIM))
    # claim-ready evaluation (rules 1-9; pixel/latent sec.6 applied separately)
    if r0.kind == "passer":
        rule = int(rep["replication_pass"] and float(r0.phase_cov) >= 0.6
                   and p_scr < 0.01
                   and abs(bf["P_best"]-P0)/P0 < 0.03 and bf["amp"] >= 0.032
                   and (abs(bu["P_best"]-P0)/P0 < 0.05 if has_corr else True)
                   and (abs(bw["P_best"]-P0)/P0 < 0.03 if wild_keys else True)
                   and aper_ok and rid not in NEVER_CLAIM)
        row["claim_ready_prepixel"] = rule
    else:
        row["claim_ready_prepixel"] = 0
    rows.append(row)
    say(f"{r0.kind} rid {rid}: P={P0:.4f} pow={float(r0.power):.3f} amp={float(r0.amp):.3f} "
        f"repN={rep['n_nights_rep']} repF={rep['n_filts_rep']} pscr={p_scr} claimpre={row['claim_ready_prepixel']}")
    pd.DataFrame(rows).to_csv(f"{OUT}/vet_passers.csv", index=False)

pd.DataFrame(rows).to_csv(f"{OUT}/vet_passers.csv", index=False)
with open(f"{OUT}/vet_log.txt", "w") as fh: fh.write("\n".join(log) + "\n")
print("DONE04")
