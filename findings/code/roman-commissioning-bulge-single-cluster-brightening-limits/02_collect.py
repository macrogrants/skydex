"""Collect per-unit search outputs: stage counts real/inverted/shuffled,
dedup real passers, summary tables. RULES sec.8."""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work/muse_bulgesn"); R = os.path.join(W, "results")
os.makedirs(R, exist_ok=True)
metas = sorted(glob.glob(os.path.join(W, "search/*_meta.json")))
rows = []; tot = {}
for mp in metas:
    m = json.load(open(mp)); u = m["unit"]
    for mode, c in m["counts"].items():
        tot.setdefault(mode, dict(n_stars=0, n_usable=0, n_searched=0, n_C123=0, n_pass_C1C6=0, n_pass_allcat=0))
        for k in tot[mode]:
            tot[mode][k] += c.get(k, 0)
    cp = os.path.join(W, "search", u + ".csv")
    if os.path.exists(cp):
        df = pd.read_csv(cp); df["unit"] = u; rows.append(df)
allr = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
print("units:", len(metas)); print(tot)
json.dump(dict(n_units=len(metas), totals=tot), open(os.path.join(R, "stage_counts.json"), "w"), indent=1)
pd.DataFrame([dict(mode=k, **v) for k, v in tot.items()]).to_csv(os.path.join(R, "stage_counts.csv"), index=False)
if len(allr):
    allr.to_csv(os.path.join(R, "all_C123_rows.csv"), index=False)
real = allr[allr["mode"] == "real"].copy() if len(allr) else allr
real_pass = real[real["pass_C1_C6"] == 1].copy() if len(real) else real
real_pass.to_csv(os.path.join(R, "passers_C1C6.csv"), index=False)
real_all = real[real["pass_all_cat"] == 1].copy() if len(real) else real
real_all.to_csv(os.path.join(R, "passers_allcat.csv"), index=False)
# dedup by position <2 arcsec among C1C6 passers, keep highest S_c
def dedup(df):
    if len(df) == 0: return df
    df = df.sort_values("S_c", ascending=False)
    keep = []
    for _, r in df.iterrows():
        ok = True
        for k in keep:
            dra = (r["ra"] - df.loc[k, "ra"]) * np.cos(np.deg2rad(r["dec"])) * 3600
            ddec = (r["dec"] - df.loc[k, "dec"]) * 3600
            if np.hypot(dra, ddec) < 2.0: ok = False; break
        if ok: keep.append(r.name)
    return df.loc[keep].reset_index(drop=True)
dp = dedup(real_pass)
dp.to_csv(os.path.join(R, "passers_dedup.csv"), index=False)
with open(os.path.join(R, "summary_collect.txt"), "w") as f:
    f.write(f"units with meta: {len(metas)}\n")
    for k, v in tot.items(): f.write(f"{k}: {v}\n")
    f.write(f"real pass C1-C6 rows: {len(real_pass)}; dedup<2as: {len(dp)}; pass_allcat: {len(real_all)}\n")
    if len(dp):
        f.write(dp[["unit","sid","cluster","ra","dec","mag","sigma_frac","m_c","S_c","aper_m_c","m_prev","m_next","other_max"]].to_string(index=False) + "\n")
print(open(os.path.join(R, "summary_collect.txt")).read())
