"""Flare screen per work/muse_flare/RULES.md (frozen 2026-12-13T02:02Z).
Real / scrambled / inverted modes through identical code, plus ensemble stats.
Read-only reuse of deepvar lightcurves/jitter/offsets. Threads=1 FIRST."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd

ROOT = "."
DV = f"{ROOT}/work/muse_deepvar/results"
OUT = f"{ROOT}/work/muse_flare/results"
os.makedirs(OUT, exist_ok=True)
log = []
def say(s):
    print(s, flush=True); log.append(str(s))

lc = pd.read_parquet(f"{DV}/lightcurves.parquet")
samp = pd.read_csv(f"{DV}/sample.csv")
cov = pd.read_csv(f"{DV}/lc_coverage.csv")
jit = pd.read_csv(f"{DV}/jitter.csv").set_index("filt")["jitter"].to_dict()
off = pd.read_csv(f"{DV}/ensemble_offsets.csv")
corr = {(r.date, r.filt): (r.offset if pd.notna(r.offset) and abs(r.offset) >= 0.02 else 0.0)
        for r in off.itertuples()}
offdict = {(r.date, r.filt): r.offset for r in off.itertuples()}
searchable = set(cov[cov.searchable == True].rid.astype(int))  # noqa: E712
lc = lc[lc.rid.astype(int).isin(searchable)].copy()
say(f"points={len(lc)} stars={lc.rid.nunique()} sample_rows={len(samp)} searchable={len(searchable)}")
lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
lc["fluxc"] = lc.flux.values / (1 + lc.c.values)
lc["errc"] = lc.err.values / (1 + lc.c.values)
lc["aperc"] = lc.aper02.values / (1 + lc.c.values)
med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
mamed = lc.groupby(["rid", "filt"], observed=True)["aperc"].transform("median")
lc["y"] = lc.fluxc.values / med.values - 1.0
lc["dy"] = lc.errc.values / med.values
lc["dyt"] = np.sqrt(lc.dy.values**2 + np.array([jit[x] for x in lc.filt.values])**2)
lc["yaper"] = lc.aperc.values / mamed.values - 1.0
lc["medflux"] = med.values
lc = lc.sort_values(["rid", "mjd"]).reset_index(drop=True)
lc.to_parquet(f"{OUT}/lc_norm.parquet", index=False)

# ensemble (constant-star bulk) stats
g = lc.groupby("rid", observed=True)
ens = g["y"].agg(["count", lambda s: np.median(s), lambda s: 1.4826*np.median(np.abs(s-np.median(s)))]).reset_index()
ens.columns = ["rid", "n", "y_med", "y_mad_sigma"]
ens["y_max"] = g["y"].max().values
ens["z_max"] = (lc.assign(z=lc.y.values/lc.dyt.values).groupby("rid", observed=True)["z"].max().values)
ens.to_csv(f"{OUT}/ensemble_stars.csv", index=False)
say(f"ensemble: median MAD-sigma={ens.y_mad_sigma.median():.4f} p99={ens.y_mad_sigma.quantile(0.99):.4f} "
    f"max={ens.y_mad_sigma.max():.4f}; frac MAD<0.05={float((ens.y_mad_sigma<0.05).mean()):.3f}")

def cell_stats(df):
    """per (rid,date,filt) median y and n, returned as dict keyed by row index position arrays."""
    cs = df.groupby(["rid", "date", "filt"], observed=True)["y"].agg(["median", "count"])
    key = list(zip(df.rid.values.astype(int), df.date.values, df.filt.values.astype(str)))
    med_map = cs["median"].to_dict(); cnt_map = cs["count"].to_dict()
    # groupby keys are (rid, date, filt-cat); rebuild with string filt
    med_arr = np.empty(len(df)); cnt_arr = np.empty(len(df), dtype=int)
    # faster: map via MultiIndex lookup
    idx = pd.MultiIndex.from_frame(df[["rid", "date", "filt"]])
    med_arr = cs["median"].reindex(idx).values
    cnt_arr = cs["count"].reindex(idx).values.astype(int)
    return med_arr, cnt_arr

def screen_star(d, med_arr, cnt_arr, mode):
    """d: one star's rows sorted by mjd (positional slices into full arrays handled by caller via indices).
    Here d is a DataFrame slice with columns y,dyt,yaper,mjd,date,filt,exp,det,x_psf,y_psf,rid
    and med_arr/cnt_arr aligned to d rows. Returns list of event dicts (all with peak>=0.30 & z>=8)."""
    y = d.y.values; dyt = d.dyt.values; mjd = d.mjd.values; ya = d.yaper.values
    z = y / dyt
    elev = (y >= 0.15) & (z >= 5.0)
    idx = np.where(elev)[0]
    events = []
    if len(idx) == 0:
        return events
    # cluster elevated by <=0.5d gaps (consecutive elevated indices)
    clusters = [[idx[0]]]
    for j in idx[1:]:
        if mjd[j] - mjd[clusters[-1][-1]] <= 0.5:
            clusters[-1].append(j)
        else:
            clusters.append([j])
    for cl in clusters:
        cl = np.array(cl)
        pk = cl[np.argmax(y[cl])]
        rec = dict(mode=mode, rid=int(d.rid.iloc[0]), ra=float(d.ra.iloc[0]), dec=float(d.dec.iloc[0]),
                   exp=str(d.exp.iloc[pk]), date=str(d.date.iloc[pk]), filt=str(d.filt.iloc[pk]),
                   mjd=float(mjd[pk]), det=int(d.det.iloc[pk]), x_psf=float(d.x_psf.iloc[pk]),
                   y_psf=float(d.y_psf.iloc[pk]), peak_y=float(y[pk]), peak_z=float(z[pk]),
                   peak_yaper=float(ya[pk]), n_elev=int(len(cl)), n_pre=int((cl < pk).sum()),
                   first_mjd=float(mjd[cl[0]]), last_mjd=float(mjd[cl[-1]]),
                   cell_median_y=float(med_arr[pk]), cell_n=int(cnt_arr[pk]),
                   ens_offset=float(offdict.get((str(d.date.iloc[pk]), str(d.filt.iloc[pk])), np.nan) or 0.0),
                   peak_fluxc=float(d.fluxc.iloc[pk]) if "fluxc" in d else np.nan,
                   med_flux=float(d.medflux.iloc[pk]) if "medflux" in d else np.nan,
                   ie=int(d.ie.iloc[pk]) if "ie" in d else -1,
                   elev_ys=";".join(f"{v:+.3f}" for v in y[cl]),
                   elev_mjds=";".join(f"{v:.5f}" for v in mjd[cl]))
        if not (y[pk] >= 0.30 and z[pk] >= 8.0):
            rec.update(pass_peak="fail"); events.append(rec); 
            # still record near events? Only record peak-passing below; here mark and skip append
            events.pop(); continue
        rec["pass_peak"] = "pass"
        # isolation: points within 0.5d of event span, excluding event points
        in_span = np.zeros(len(d), dtype=bool); in_span[cl] = True
        near = (~in_span) & (mjd >= mjd[cl[0]] - 0.5) & (mjd <= mjd[cl[-1]] + 0.5)
        rec["iso_fail"] = bool(near.any() and np.nanmax(y[near]) >= 0.15)
        rec["near_max_y"] = float(np.nanmax(y[near])) if near.any() else np.nan
        # shape
        shape_ok = True; shape_why = ""
        if len(cl) == 1:
            shape_why = "single"
        else:
            pos = int(np.where(cl == pk)[0][0])
            if rec["n_pre"] > 1:
                shape_ok = False; shape_why = "multi_pre>1"
            else:
                for k in range(pos + 1, len(cl)):
                    tol = np.sqrt(dyt[cl[k]]**2 + dyt[cl[k-1]]**2)
                    if y[cl[k]] > y[cl[k-1]] + tol:
                        shape_ok = False; shape_why = "multi_rising"; break
                if shape_ok and not (y[cl[-1]] <= 0.6 * y[pk] + 0.05):
                    shape_ok = False; shape_why = "multi_notdecaying"
                if shape_ok: shape_why = "multi_decay"
        rec["shape_ok"] = bool(shape_ok); rec["shape"] = shape_why
        rec["aper_ok"] = bool(ya[pk] >= 0.15 and ya[pk] >= 0.4 * y[pk])
        rec["wild_cell"] = bool(cnt_arr[pk] >= 2 and med_arr[pk] >= 0.25)
        rec["ens_flag"] = bool(abs(rec["ens_offset"]) >= 0.02)
        rec["ens_fail"] = bool(abs(rec["ens_offset"]) >= 0.10)
        rec["screen_pass"] = bool(shape_ok and rec["aper_ok"] and not rec["iso_fail"])
        rec["candidate_screen"] = bool(rec["screen_pass"] and not rec["wild_cell"] and not rec["ens_fail"])
        events.append(rec)
    return events

def run_mode(mode, df):
    med_arr_all, cnt_arr_all = cell_stats(df)
    df = df.assign(_cm=med_arr_all, _cn=cnt_arr_all)
    allevents = []; npk = 0
    for rid, d in df.groupby("rid", observed=True):
        evs = screen_star(d, d._cm.values, d._cn.values, mode)
        allevents.extend(evs); npk += len(evs)
    out = pd.DataFrame(allevents)
    out.to_csv(f"{OUT}/events_{mode}.csv", index=False)
    if len(out):
        say(f"[{mode}] events_peakpass={len(out)} screen_pass(3.1-3.4)={int(out.screen_pass.sum())} "
            f"wild={int(out.wild_cell.sum())} iso_fail={int(out.iso_fail.sum())} aper_fail={int((~out.aper_ok).sum())} "
            f"shape_fail={int((~out.shape_ok).sum())} candidates={int(out.candidate_screen.sum())} "
            f"stars={out.rid.nunique()}")
    else:
        say(f"[{mode}] events_peakpass=0")
    return out

real = run_mode("real", lc)

# scrambled: permute y, yap within star-filter
rng = np.random.default_rng(20261213)
scr = lc.copy()
for _, idxs in scr.groupby(["rid", "filt"], observed=True).groups.items():
    idxs = np.array(list(idxs))
    perm = rng.permutation(len(idxs))
    scr.loc[idxs, "y"] = scr.loc[idxs, "y"].values[perm]
    scr.loc[idxs, "yaper"] = scr.loc[idxs, "yaper"].values[perm]
scr_ev = run_mode("scrambled", scr)

inv = lc.copy(); inv["y"] = -inv["y"].values; inv["yaper"] = -inv["yaper"].values
inv_ev = run_mode("inverted", inv)

# star-hours: sum over stars of (last-first mjd); also exposure-based: n_points * median cadence proxy reported as-is
span = lc.groupby("rid", observed=True)["mjd"].agg(lambda s: s.max()-s.min())
star_days = float(span.sum()); star_hours = star_days * 24.0
npts = len(lc)
say(f"STARHOURS span_sum_days={star_days:.1f} star_hours={star_hours:.0f} points={npts} "
    f"median span/star={span.median():.1f}d")
with open(f"{OUT}/screen_summary.txt", "w") as f:
    f.write("\n".join(log) + f"\nstar_hours={star_hours:.1f}\n")
print("DONE01")
