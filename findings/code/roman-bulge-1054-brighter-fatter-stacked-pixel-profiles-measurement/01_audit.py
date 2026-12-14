#!/usr/bin/env python3
"""Audit only (counts/schema/exposure inventory; NO pixel profile, NO shape-vs-flux
statistic): candidate counts per flux bin under the frozen cuts (nn>2 mandatory,
plus nn>3 counts for C8 feasibility) for the frozen bulgebf 1054 subset,
detectors 1/9/18. Reads selection columns only, never a shape column. Run on kurn."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

WORK = "work/muse_bulgebfpixel"
SLIM = "work/muse_bulgebf/cat_slim1054"
SUBSET = "work/muse_bulgebf/exposures_1054_subset.csv"
DETS = [1, 9, 18]
BINS = [(17.0, 18.0), (18.0, 19.0), (19.0, 20.0), (20.0, 21.5)]

def main():
    os.makedirs(WORK, exist_ok=True)
    sub = pd.read_csv(SUBSET)
    plan = []
    for r in sub.itertuples():
        for det in DETS:
            fp = f"{SLIM}/{r.exp}_wfi{det:02d}_{r.filt.lower()}.parquet"
            plan.append(dict(exp=r.exp, filt=r.filt, sf=int(r.subfield), kind=r.kind,
                             start=r.start, det=det, fp=fp, exists=os.path.exists(fp)))
    missing = [p for p in plan if not p["exists"]]
    counts = []
    schema = None
    for p in plan:
        if not p["exists"]:
            continue
        t = pq.read_table(p["fp"], columns=["psf_flux", "psf_flux_err", "nn_distance",
                                            "is_extended", "x_psf", "y_psf"])
        if schema is None:
            schema = t.schema.names
        df = t.to_pandas()
        flux = df["psf_flux"].to_numpy(dtype=float)
        with np.errstate(divide="ignore", invalid="ignore"):
            mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
            sn = flux / df["psf_flux_err"].to_numpy(dtype=float)
        nn = df["nn_distance"].to_numpy(dtype=float)
        xs = df["x_psf"].to_numpy(dtype=float); ys = df["y_psf"].to_numpy(dtype=float)
        base = ((sn > 50) & (nn > 2.0)
                & (~df["is_extended"].fillna(True).to_numpy(dtype=bool))
                & (xs >= 25) & (xs <= 4063) & (ys >= 25) & (ys <= 4063))
        base3 = base & (nn > 3.0)
        for bi, (lo, hi) in enumerate(BINS):
            mb = (mag >= lo) & (mag < hi if bi < 3 else mag <= hi)
            counts.append(dict(exp=p["exp"], filt=p["filt"], sf=p["sf"], kind=p["kind"],
                               det=p["det"], bin=bi + 1, bin_lo=lo, bin_hi=hi,
                               n_nn2=int(np.sum(base & mb)), n_nn3=int(np.sum(base3 & mb)),
                               n_rows_file=int(len(df))))
        print(p["exp"], p["filt"], "sf", p["sf"], "det", p["det"], "rows", len(df), flush=True)
    c = pd.DataFrame(counts)
    c.to_csv(f"{WORK}/audit_bin_counts.csv", index=False)
    exptime = {}
    try:
        idx = pd.read_csv("data/index/exposures_1054.csv")
        m = idx[idx["exp"].isin(sub["exp"].unique())]
        exptime = {str(k): float(v) for k, v in zip(m["exp"], m["exptime"])}
    except Exception as e:
        exptime = {"error": str(e)}
    audit = dict(slim=SLIM, subset=SUBSET, n_plan_detexp=len(plan), n_missing_slim=len(missing),
                 missing=[p["fp"] for p in missing], schema_selection_columns=schema,
                 exptime_by_exp=exptime,
                 n_exposures=int(sub["exp"].nunique()),
                 groups=sorted(f"sf{int(s)}_F146" for s in sub[sub["filt"] == "F146"]["subfield"].unique())
                 + [f"other_{f}" for f in sorted(sub[sub["filt"] != "F146"]["filt"].unique())])
    with open(f"{WORK}/audit.json", "w") as fh:
        json.dump(audit, fh, indent=1)
    if len(c):
        print(c.groupby(["filt", "sf", "bin"])[["n_nn2", "n_nn3"]].sum().to_string())
    print("AUDIT_DONE missing=", len(missing))

if __name__ == "__main__":
    main()
