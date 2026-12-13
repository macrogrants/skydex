"""04b: corrected per-filter pixel comparison from 04 measurements (Amendment A1)
+ labelled diagnostics (first-exposure / position / ensemble-rate). No downloads."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd

OUT = "work/muse_wdpuls/results"
pix = pd.read_csv(f"{OUT}/vet_pixel.csv")
lc = pd.read_parquet(f"{OUT}/lightcurves_prepared.parquet")
# catalogue normalised flux per point consistent with y: use y (per date-filter ref)
rows = []
for (rid, date), g in pix.groupby(["rid", "date"]):
    per_filt = []
    pix_ok_all = True; any_comp = False
    for filt, gf in g.groupby("filt"):
        dev = gf[gf.kind == "deviant"]; qui = gf[gf.kind == "quiet"]
        if len(dev) == 0 or len(qui) == 0: continue
        any_comp = True
        # catalogue fractional change from y: flux ratio =(1+y_dev)/(1+y_qui)-1 using medians of (1+y)
        cat_frac = float(np.median(1 + dev.cat_y.values) / np.median(1 + qui.cat_y.values) - 1)
        pix_frac = float(np.median(dev.pixel_aper.values) / np.median(qui.pixel_aper.values) - 1) if np.median(qui.pixel_aper.values) != 0 else np.nan
        ratio = pix_frac / cat_frac if cat_frac != 0 and np.isfinite(pix_frac) else np.nan
        ok = bool(np.isfinite(ratio) and 0.5 <= ratio <= 1.5 and np.sign(pix_frac) == np.sign(cat_frac))
        pix_ok_all &= ok
        per_filt.append(dict(filt=filt, n_dev=len(dev), n_qui=len(qui), cat_frac=cat_frac, pix_frac=pix_frac, ratio=ratio, filt_pass=int(ok)))
    # centroid: per-point offset from catalogue position
    g = g.assign(offx=(g.cent_x - g.x) * 0.11, offy=(g.cent_y - g.y) * 0.11)
    dev = g[g.kind == "deviant"]; qui = g[g.kind == "quiet"]
    doff = float(np.hypot(np.nanmedian(dev.offx) - np.nanmedian(qui.offx), np.nanmedian(dev.offy) - np.nanmedian(qui.offy))) if len(dev) and len(qui) else np.nan
    cent_ok = bool(np.isfinite(doff) and doff < 0.3)
    pix_pass = bool(any_comp and pix_ok_all and cent_ok)
    # diagnostics: deviant points are they first-2 exposures of the date (all stars in LC)?
    lg = lc[(lc.rid == rid) & (lc.date == date)].sort_values("mjd").reset_index(drop=True)
    time_rank = {str(e): i for i, e in enumerate(lg.exp.values)}
    dev_ranks = [time_rank.get(str(e), -1) for e in dev.exp.values]
    first2 = int(np.sum([0 <= r <= 1 for r in dev_ranks]))
    # position clustering of deviants: max pairwise distance in px on same detector
    pos_str = ";".join([f"det{int(r.det)}:{r.x:.0f},{r.y:.0f}" for _, r in dev.iterrows()])
    # ensemble rate in same exposures: fraction of ensemble stars with y deviating same direction >0.15 in those exps
    ens_rate = {}
    ens_lc = lc[~lc.is_sample]
    for e in dev.exp.unique():
        sub = ens_lc[ens_lc.exp == e]
        # y here is normalised per star-date-filter; use per-star overall? y in prepared is per (rid,date,filt) ref - comparable
        if len(sub):
            ens_rate[str(e)] = float(np.mean(sub.y.values < -0.15))
    # second peak gauge
    sec_ratio = float(np.nanmax(dev.second_peak.values) / np.nanmax(dev.pixel_peak.values)) if len(dev) and np.nanmax(dev.pixel_peak.values) > 0 else np.nan
    rows.append(dict(rid=int(rid), date=str(date), pixel_pass_corrected=int(pix_pass), any_comparable_filter=int(any_comp),
                     cent_diff_arcsec=doff, cent_ok=int(cent_ok), per_filter=";".join(
                         [f"{p['filt']}:cat{p['cat_frac']:+.2f}/pix{p['pix_frac']:+.2f}/r{p['ratio']:.2f}{'OK' if p['filt_pass'] else 'FAIL'}" for p in per_filt]),
                     n_dev_first2_of_date=first2, n_dev=len(dev), dev_positions=pos_str,
                     ens_frac_y_lt_m015_same_exp=str({k: round(v, 4) for k, v in ens_rate.items()}),
                     second_peak_ratio_max=sec_ratio))
    print(rows[-1], flush=True)
res = pd.DataFrame(rows)
res.to_csv(f"{OUT}/vet_pixel_corrected.csv", index=False)
print("DONE04b")
