"""Shared screen logic for muse_cvnovae per work/muse_cvnovae/RULES.md
(frozen 2026-12-13T14:04Z). Threads=1 FIRST (import-safe: callers set env
before numpy import; this module also sets it defensively at top)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd

ROOT = "."
DV = f"{ROOT}/work/muse_deepvar/results"
OUT = f"{ROOT}/work/muse_cvnovae/results"

# sec.8 dedupe claim-exclusion union (deepvar vet 11 + flare 61772/134116 +
# pfaceclipse 78397/819559 + microlens 202038), by rid
DEDUPE_RIDS = {18560, 29749, 61772, 67268, 72628, 84162, 99675, 126949,
               134116, 819559, 924680, 78397, 202038}
# sec.4a(ii) positive wild-cell exclusion list from deepvar vet table
WILD_EXCL = {(61772, "2026-10-14", "f087")}


def build_lc():
    """Deepvar curves -> normalized lc (flare sec.2 recipe). Returns lc df."""
    lc = pd.read_parquet(f"{DV}/lightcurves.parquet")
    cov = pd.read_csv(f"{DV}/lc_coverage.csv")
    jit = pd.read_csv(f"{DV}/jitter.csv").set_index("filt")["jitter"].to_dict()
    off = pd.read_csv(f"{DV}/ensemble_offsets.csv")
    corr = {(r.date, r.filt): (r.offset if pd.notna(r.offset) and abs(r.offset) >= 0.02 else 0.0)
            for r in off.itertuples()}
    searchable = set(cov[cov.searchable == True].rid.astype(int))  # noqa: E712
    lc = lc[lc.rid.astype(int).isin(searchable)].copy()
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
    return lc


def ensemble_tables():
    off = pd.read_csv(f"{DV}/ensemble_offsets.csv")
    offdict = {(r.date, r.filt): (r.offset if pd.notna(r.offset) else 0.0) for r in off.itertuples()}
    return offdict


def cell_stats(df, ycol="y"):
    """per (rid,date,filt) median y / count, aligned to df rows (positional)."""
    cs = df.groupby(["rid", "date", "filt"], observed=True)[ycol].agg(["median", "count"])
    idx = pd.MultiIndex.from_frame(df[["rid", "date", "filt"]])
    med_arr = cs["median"].reindex(idx).values
    cnt_arr = cs["count"].reindex(idx).values.astype(int)
    return med_arr, cnt_arr


def screen_star(d, med_arr, cnt_arr, offdict, mode):
    """d: one star sorted by mjd with columns y (signed), yapersigned in 'yaper',
    dyt, mjd, date, filt, exp, det, x_psf, y_psf, rid, ra, dec, fluxc, medflux, ie.
    med_arr/cnt_arr aligned to d rows (signed-y cell stats).
    Returns run dicts for maximal index-consecutive elevated runs with n>=2.
    Elevated: y>=0.30 and z>=6 (RULES sec.3)."""
    y = d.y.values; yap = d.yaper.values; dyt = d.dyt.values; mjd = d.mjd.values
    z = y / dyt
    elev = (y >= 0.30) & (z >= 6.0)
    idx = np.where(elev)[0]
    runs = []
    if len(idx) == 0:
        return runs
    # maximal index-consecutive sequences of elevated indices
    seqs = [[idx[0]]]
    for j in idx[1:]:
        if j == seqs[-1][-1] + 1:
            seqs[-1].append(j)
        else:
            seqs.append([j])
    dates_all = d.date.values.astype(str); filts_all = d.filt.values.astype(str)
    rid = int(d.rid.iloc[0])
    for cl in seqs:
        if len(cl) < 2:
            continue
        cl = np.array(cl)
        pk = cl[np.argmax(y[cl])]
        span_h = float(mjd[cl[-1]] - mjd[cl[0]]) * 24.0
        nd = len(set(dates_all[cl])); nf = len(set(filts_all[cl]))
        aper_ok_pt = (yap[cl] >= 0.15) & (yap[cl] >= 0.4 * y[cl])
        # wild veto (i): all points in one cell, n>=2, signed cell median>=0.25
        one_cell = (len(set(zip(dates_all[cl], filts_all[cl]))) == 1)
        wild_i = bool(one_cell and cnt_arr[pk] >= 2 and med_arr[pk] >= 0.25)
        # wild veto (ii): frozen positive exclusion list (real mode only)
        wild_ii = bool(mode == "real" and any(
            (rid, str(dates_all[k]), str(filts_all[k])) in WILD_EXCL for k in cl))
        ens_vals = [abs(offdict.get((str(dates_all[k]), str(filts_all[k])), 0.0)) for k in cl]
        rec = dict(
            mode=mode, rid=rid, ra=float(d.ra.iloc[0]), dec=float(d.dec.iloc[0]),
            exp=str(d.exp.iloc[pk]), date=str(dates_all[pk]), filt=str(filts_all[pk]),
            mjd=float(mjd[pk]), det=int(d.det.iloc[pk]),
            x_psf=float(d.x_psf.iloc[pk]), y_psf=float(d.y_psf.iloc[pk]),
            ie=int(d.ie.iloc[pk]) if "ie" in d else -1,
            peak_y=float(y[pk]), peak_z=float(z[pk]), peak_yaper=float(yap[pk]),
            peak_aper_ok=bool(aper_ok_pt[list(cl).index(pk)]),
            n_elev=int(len(cl)), n_aper_ok=int(aper_ok_pt.sum()),
            span_hours=span_h, n_dates=int(nd), n_filters=int(nf),
            median_elev_y=float(np.median(y[cl])),
            first_mjd=float(mjd[cl[0]]), last_mjd=float(mjd[cl[-1]]),
            first_date=str(dates_all[cl[0]]), last_date=str(dates_all[cl[-1]]),
            elev_ys=";".join(f"{v:+.3f}" for v in y[cl]),
            elev_mjds=";".join(f"{v:.5f}" for v in mjd[cl]),
            elev_exps=";".join(str(v) for v in d.exp.values[cl]),
            elev_dates=";".join(dates_all[cl]), elev_filts=";".join(filts_all[cl]),
            cell_median_peak=float(med_arr[pk]), cell_n_peak=int(cnt_arr[pk]),
            wild_singlecell=wild_i, wild_excl=wild_ii,
            wild_veto=bool(wild_i or wild_ii),
            ens_flag=bool(max(ens_vals) >= 0.02) if ens_vals else False,
            ens_fail=bool(max(ens_vals) >= 0.10) if ens_vals else False,
            ens_maxabs=float(max(ens_vals)) if ens_vals else 0.0,
            long_run=bool(nd > 3),
            peak_fluxc=float(d.fluxc.iloc[pk]) if "fluxc" in d else np.nan,
            med_flux=float(d.medflux.iloc[pk]) if "medflux" in d else np.nan,
            peak_image_flags=int(d.image_flags.iloc[pk]) if "image_flags" in d else -1,
            pre_y=float(y[cl[0] - 1]) if cl[0] > 0 else np.nan,
            post_y=float(y[cl[-1] + 1]) if cl[-1] < len(d) - 1 else np.nan,
            dedupe_rid=bool(rid in DEDUPE_RIDS),
        )
        # tier assignment (RULES sec.3a/3b), vetoes applied after
        breadth = (nf >= 2) or (nd >= 2)
        tierA_pre = bool(rec["n_elev"] >= 3 and span_h >= 3.0 and y[pk] >= 0.50
                         and z[pk] >= 8.0 and rec["median_elev_y"] >= 0.35
                         and breadth and nd <= 3 and rec["peak_aper_ok"]
                         and rec["n_aper_ok"] >= 2)
        tierB_pre = bool(rec["n_elev"] >= 3 and span_h >= 2.0 and y[pk] >= 0.30
                         and z[pk] >= 8.0 and rec["median_elev_y"] >= 0.30
                         and rec["peak_aper_ok"] and not tierA_pre)
        rec["tierA_preveto"] = tierA_pre; rec["tierB_preveto"] = tierB_pre
        veto = bool(rec["wild_veto"] or rec["ens_fail"])
        if tierA_pre and not veto:
            rec["tier"] = "A"
        elif tierB_pre and not veto:
            rec["tier"] = "B"
        else:
            rec["tier"] = ""
        rec["candidate_screen"] = bool(rec["tier"] in ("A", "B") and not rec["dedupe_rid"])
        rec["screen_pass_any"] = bool(rec["tier"] in ("A", "B"))  # incl dedupe rids
        runs.append(rec)
    return runs


def run_screen(df, offdict, mode):
    """df must have y/yaper already signed for the mode. Returns runs DataFrame."""
    med_arr, cnt_arr = cell_stats(df, "y")
    df = df.assign(_cm=med_arr, _cn=cnt_arr)
    allevents = []
    for rid, d in df.groupby("rid", observed=True):
        allevents.extend(screen_star(d, d._cm.values, d._cn.values, offdict, mode))
    out = pd.DataFrame(allevents)
    return out


def add_recurrence(runs):
    """RULES sec.3c: per star count distinct tier screen runs (post wild/ens
    veto, incl. dedupe rids) separated by >=1.0 d; flag recurring."""
    if not len(runs):
        runs = runs.copy(); runs["recurring"] = False; runs["n_screen_runs_star"] = 0
        return runs
    runs = runs.copy()
    runs["recurring"] = False
    runs["n_screen_runs_star"] = 0
    scr = runs[runs.screen_pass_any == True]  # noqa: E712
    for rid, g in scr.groupby("rid"):
        g = g.sort_values("first_mjd")
        cnt = 0; prev_last = None
        for _, r in g.iterrows():
            if prev_last is None or (r.first_mjd - prev_last) >= 1.0:
                cnt += 1
            prev_last = max(prev_last or r.last_mjd, r.last_mjd)
        runs.loc[g.index, "n_screen_runs_star"] = int(len(g))
        if cnt >= 2:
            runs.loc[g.index, "recurring"] = True
    return runs


def tier_of_injected(d, y, yap, offdict):
    """Screen one injected star curve (arrays aligned to d rows); return
    ('A'|'B'|'') best tier passing post-veto screen, mirroring screen_star."""
    tmp = d.copy(); tmp["y"] = y; tmp["yaper"] = yap
    med_arr, cnt_arr = cell_stats(tmp, "y")
    tmp = tmp.assign(_cm=med_arr, _cn=cnt_arr)
    runs = screen_star(tmp, tmp._cm.values, tmp._cn.values, offdict, "injected")
    tiers = [r["tier"] for r in runs]
    if "A" in tiers: return "A"
    if "B" in tiers: return "B"
    return ""
