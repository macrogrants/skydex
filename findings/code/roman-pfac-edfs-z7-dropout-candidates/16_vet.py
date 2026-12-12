"""Stage C bookkeeping for the sources that pass rules B1-B3 (with or without B4/B5).
Collects, for one stage-B table (08_select.py output): catalogue shape in the reference filter (resolved or point-like), the visit-by-visit
record of the reference filter (dates, fluxes), duplicates of the same sky position in overlapping cells, and writes the list used by the
cutout, exposure-level and photo-z steps.
usage: 16_vet.py <label, e.g. real_1084> <stage-A/pass-2 csv> <visits tags, comma list>
output: work/highz/sel/<label>_survivors.csv (one row per unique source) and work/highz/sel/<label>_visits.csv (reference filter, per visit)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, json, numpy as np, pandas as pd
label, acsv, tags = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
EE = json.load(open("work/highz/ee_fractions.json"))
T = pd.read_csv("work/highz/sel/%s_all.csv" % label, dtype={"prog": str}); A = pd.read_csv(acsv, dtype={"prog": str}).set_index("cid")
S = T[T.status != "fail"].copy()
if not len(S): print(label, "no source passes B1-B3"); S.to_csv("work/highz/sel/%s_survivors.csv" % label, index=False); sys.exit(0)
for c in ("fwhm", "r50", "ext"):
    S["cat_%s_ref" % c] = [A.loc[cid, "%s_%s" % (c, ref)] if "%s_%s" % (c, ref) in A.columns else np.nan for cid, ref in zip(S.cid, S.ref)]
S["resolved"] = (S.cat_ext_ref >= 0.5) & (S.cat_r50_ref >= 0.20)
for c in [c for c in A.columns if c.startswith("eu_")]: S[c] = [A.loc[cid, c] for cid in S.cid]
# duplicates in overlapping cells: keep the first of each 0.3 arcsec group
S = S.sort_values("sn_ref", ascending=False).reset_index(drop=True); keep = np.ones(len(S), bool); cd = np.cos(np.radians(S.dec.median()))
for i in range(len(S)):
    if not keep[i]: continue
    d = 3600 * np.hypot((S.ra - S.ra[i]) * cd, S.dec - S.dec[i]); dup = (d < 0.3) & (np.arange(len(S)) > i); keep[dup.to_numpy()] = False
S["duplicate_of_brighter_row"] = ~keep
V = pd.concat([pd.read_parquet(f) for t in tags for f in glob.glob("work/highz/phot/%s_*_visits.parquet" % t)], ignore_index=True)
V = V[V.cid.isin(S.cid)].merge(S[["cid", "ref"]], on="cid"); V = V[V.filt == V.ref].copy()
V["flux_nJy"] = [f / EE[fl][1] for f, fl in zip(V.f2, V.filt)]; V["err_nJy"] = [e / EE[fl][1] for e, fl in zip(V.e2, V.filt)]; V["sn"] = V.f2 / V.e2
V["date"] = pd.to_datetime(V.mjd + 2400000.5, unit="D", origin="julian").dt.strftime("%Y-%m-%d")
V[["cid", "filt", "visit", "date", "mjd", "exptime", "flux_nJy", "err_nJy", "sn"]].round(3).to_csv("work/highz/sel/%s_visits.csv" % label, index=False)
g = V[np.isfinite(V.sn)].groupby("cid"); S = S.merge(g.agg(ref_ndates=("date", "nunique"), ref_dates=("date", lambda s: " ".join(sorted(set(s)))), ref_min_visit_sn=("sn", "min"), ref_max_visit_sn=("sn", "max")).reset_index(), on="cid", how="left")
S.to_csv("work/highz/sel/%s_survivors.csv" % label, index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 60)
cols = ["cid", "ra", "dec", "drop", "ref", "mag_ref", "sn_ref", "brk", "brk_is_limit", "n_det5", "c129_158", "c158_184", "status", "resolved", "cat_fwhm_ref", "ref_ndates", "duplicate_of_brighter_row"]
print(label, ": B1-B3", len(S), "| pass all", int((S.status == "pass").sum()), "| unique", int((~S.duplicate_of_brighter_row).sum())); print(S[[c for c in cols if c in S]].to_string(index=False))
