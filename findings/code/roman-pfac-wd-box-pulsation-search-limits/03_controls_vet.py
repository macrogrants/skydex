"""03: scramble survey (rerun subset), within-visit injections, catalogue-level
vetting of sample primary passers + secondary-repeat stars (RULES sec.4-5)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
sys.path.insert(0, "code/muse_wdpuls")
import numpy as np, pandas as pd
from scipy import stats
from lccommon import group_stats, primary_pass, secondary_pass, ls_stats

OUT = "work/muse_wdpuls/results"
rng = np.random.default_rng(20261212)
lc = pd.read_parquet(f"{OUT}/lightcurves_prepared.parquet")
gs = pd.read_parquet(f"{OUT}/group_stats.parquet")
samp = pd.read_csv(f"{OUT}/sample_box.csv").set_index("rid")

# ---------- passer identification ----------
pool_s = gs[(gs.is_sample) & (gs.kind == "pooled")]
prim_rids = sorted(pool_s.loc[pool_s.primary_pass == 1, "rid"].astype(int).unique())
sec_counts = pool_s.loc[pool_s.secondary_pass == 1].groupby("rid").size()
sec_repeat = sorted(sec_counts[sec_counts >= 2].index.astype(int).tolist())
print(f"sample primary pooled passer stars={prim_rids}", flush=True)
print(f"sample secondary-repeat (>=2 dates) stars={sec_repeat} counts={sec_counts[sec_counts>=2].to_dict()}", flush=True)
vet_rids = sorted(set(prim_rids) | set(sec_repeat))

def chi2_p_of(y, dy):
    y = np.asarray(y, float); dy = np.asarray(dy, float)
    if len(y) < 2: return np.nan, np.nan
    w = 1 / dy ** 2; wm = np.sum(w * y) / np.sum(w)
    c = np.sum(((y - wm) / dy) ** 2)
    return float(stats.chi2.sf(c, len(y) - 1)), float(np.sign((y - wm)[np.argmax(np.abs((y - wm) / dy))]))

def ls_max_power(t, y, dy):
    r = ls_stats(t, y, dy)
    return r["ls_power"]

vet_rows = []
for rid in vet_rids:
    dates_prim = sorted(pool_s.loc[(pool_s.rid == rid) & (pool_s.primary_pass == 1), "date"].astype(str).unique())
    dates_sec = sorted(pool_s.loc[(pool_s.rid == rid) & (pool_s.secondary_pass == 1), "date"].astype(str).unique())
    # evaluate each primary date (or, if none, each secondary date flagged)
    eval_dates = dates_prim if dates_prim else dates_sec
    for date in eval_dates:
        g = lc[(lc.rid == rid) & (lc.date == date)].sort_values("mjd").reset_index(drop=True)
        st = group_stats(g, do_ls=True)
        is_prim = primary_pass(st, "pooled")
        # split halves odd/even by time order
        p0, s0 = chi2_p_of(g.y.values[0::2], g.dyt.values[0::2])
        p1, s1 = chi2_p_of(g.y.values[1::2], g.dyt.values[1::2])
        split_ok = bool(np.isfinite(p0) and np.isfinite(p1) and p0 < 0.01 and p1 < 0.01 and s0 == s1 and s0 != 0)
        # flag sensitivity
        mask = (((g.image_flags.values.astype(np.int64) >> 30) & 1) == 0) & ((g.image_flags.values.astype(np.int64) & 1) == 0)
        gf = g[mask]
        st_f = group_stats(gf, do_ls=False) if len(gf) else dict(n=0)
        flag_ok = bool(primary_pass(st_f, "pooled")) if dates_prim else bool(secondary_pass(st_f))
        # uncorrected sensitivity
        st_u = group_stats(g, ycol="yu", dycol="dytu", do_ls=False)
        unc_ok = bool(primary_pass(st_u, "pooled")) if dates_prim else bool(secondary_pass(st_u))
        # aperture consistency: brightest vs faintest quartile of y (pooled group)
        aper_ratio_ok = np.nan; aper_r = np.nan
        if len(g) >= 8 and np.all(np.isfinite(g.aper02.values)) and np.all(np.isfinite(g.flux.values)) and np.all(g.flux.values != 0):
            q = max(1, len(g) // 4)
            order = np.argsort(g.y.values)
            faint = order[:q]; bright = order[-q:]
            r_faint = float(np.median(g.aper02.values[faint] / g.flux.values[faint]))
            r_bright = float(np.median(g.aper02.values[bright] / g.flux.values[bright]))
            aper_r = r_bright / r_faint if r_faint != 0 else np.nan
            aper_ratio_ok = bool(abs(aper_r - 1) <= 0.25) if np.isfinite(aper_r) else False
        # per-filter primary passes same date
        pf_rows = gs[(gs.rid == rid) & (gs.date == date) & (gs.kind != "pooled")]
        pf_prim = pf_rows.loc[pf_rows.primary_pass == 1, "kind"].astype(str).tolist()
        # LS scramble 200 within filter
        ls_p_emp = np.nan; ls_note = "not_applicable_phasecov_lt_0.5_or_n_lt_6"
        if st.get("ls_phase_cov", 0) >= 0.5 and st.get("n", 0) >= 6 and np.isfinite(st.get("ls_power", np.nan)):
            real_pow = st["ls_power"]; cnt = 0
            filts = g.filt.values
            for i in range(200):
                ys = g.y.values.copy()
                for f in np.unique(filts):
                    m = filts == f
                    ys[m] = rng.permutation(ys[m])
                sp = ls_max_power(g.mjd.values, ys, g.dyt.values)
                if np.isfinite(sp) and sp >= real_pow: cnt += 1
            ls_p_emp = (1 + cnt) / 201.0; ls_note = "200 within-filter scrambles"
        # most deviant points (for inspection table)
        w = 1 / g.dyt.values ** 2; wm = np.sum(w * g.y.values) / np.sum(w)
        dev = (g.y.values - wm) / g.dyt.values
        top = np.argsort(-np.abs(dev))[:5]
        dev_str = ";".join([f"{g.filt.values[i]}:y={g.y.values[i]:+.3f},dev={dev[i]:+.1f}s" for i in top])
        rec = dict(rid=int(rid), ra=float(samp.loc[rid, "ra"]) if rid in samp.index else np.nan,
                   dec=float(samp.loc[rid, "dec"]) if rid in samp.index else np.nan, date=date,
                   n=int(st.get("n", 0)), chi2_p=float(st.get("chi2_p", np.nan)), semi_range=float(st.get("semi_range", np.nan)),
                   primary_pass_pooled=int(is_prim), secondary_pass_pooled=int(secondary_pass(st)),
                   n_primary_dates=len(dates_prim), n_secondary_dates=len(dates_sec),
                   perfilter_primary_same_date=";".join(pf_prim), split_half_ok=int(split_ok),
                   split_p0=p0, split_p1=p1, flag_ok=int(flag_ok), uncorr_ok=int(unc_ok),
                   aper_ratio_bright_faint=aper_r, aper_ok_flag=aper_ratio_ok,
                   ls_P=st.get("ls_P"), ls_power=st.get("ls_power"), ls_phase_cov=st.get("ls_phase_cov"),
                   ls_scramble_p=ls_p_emp, ls_note=ls_note, top_deviants=dev_str,
                   n_points_flagged=int((~mask).sum()))
        vet_rows.append(rec)
        print(f"VET rid={rid} {date} prim={is_prim} sec={secondary_pass(st)} split={split_ok}({p0:.2g},{p1:.2g}) "
              f"flag={flag_ok} uncorr={unc_ok} aper_ok={aper_ratio_ok} pf={pf_prim} ls_p={ls_p_emp} dev={dev_str}", flush=True)
vet = pd.DataFrame(vet_rows)
vet.to_csv(f"{OUT}/vet_passers.csv", index=False)

# ---------- scramble survey on non-box ensemble pooled groups (RULES sec.5) ----------
pool_e = gs[(~gs.is_sample) & (gs.kind == "pooled") & (gs.n >= 6)].reset_index(drop=True)
draw = pool_e.sample(n=min(200, len(pool_e)), random_state=20261212)
scr_rows = []
groups_lc = {(int(r), str(d)): g for (r, d), g in lc[~lc.is_sample].groupby(["rid", "date"], observed=True)}
t0 = time.time()
for _, row in draw.iterrows():
    g = groups_lc.get((int(row.rid), str(row.date)))
    if g is None or len(g) < 6: continue
    g = g.sort_values("mjd")
    filts = g.filt.values
    for i in range(5):
        ys = g.y.values.copy()
        for f in np.unique(filts):
            m = filts == f; ys[m] = rng.permutation(ys[m])
        sp = ls_max_power(g.mjd.values, ys, g.dyt.values)
        scr_rows.append(dict(rid=int(row.rid), date=str(row.date), scr=i, ls_power_scr=float(sp) if sp is not None else np.nan))
scr = pd.DataFrame(scr_rows); scr.to_csv(f"{OUT}/scramble_survey.csv", index=False)
print(f"scramble survey n={len(scr)} max={scr.ls_power_scr.max():.3f} p99={scr.ls_power_scr.quantile(0.99):.3f} median={scr.ls_power_scr.median():.3f} elapsed={time.time()-t0:.0f}s", flush=True)

# ---------- within-visit injections (RULES sec.5) ----------
# eligible ensemble stars: >=3 testable pooled groups
cnt = pool_e.groupby("rid").size()
elig = cnt[cnt >= 3].index.astype(int).tolist()
perm = rng.permutation(elig)
chosen = []
for r in perm:
    if len(chosen) >= 60: break
    chosen.append(int(r))
print(f"injection stars chosen={len(chosen)} (eligible={len(elig)})", flush=True)
inj_rows = []
for rid in chosen:
    sub = pool_e[pool_e.rid == rid]
    for _, row in sub.iterrows():
        g = groups_lc.get((rid, str(row.date)))
        if g is None or len(g) < 6: continue
        g = g.sort_values("mjd")
        for A in (0.10, 0.20, 0.40):
            for P in (0.02, 0.05, 0.15):
                phi = rng.uniform(0, 2 * np.pi)
                yinj = A * np.sin(2 * np.pi * g.mjd.values / P + phi)
                gg = g.assign(y=yinj)
                st = group_stats(gg, do_ls=False)
                inj_rows.append(dict(rid=rid, date=str(row.date), A=A, P=P, n=int(st.get("n", 0)),
                                     primary_pass=int(primary_pass(st, "pooled"))))
inj = pd.DataFrame(inj_rows); inj.to_csv(f"{OUT}/injections_withinvisit.csv", index=False)
if len(inj):
    summ = inj.groupby(["A", "P"])["primary_pass"].agg(["mean", "count"]).reset_index()
    print(summ.to_string(index=False), flush=True)
    summ.to_csv(f"{OUT}/injections_summary.csv", index=False)
print("DONE03")
