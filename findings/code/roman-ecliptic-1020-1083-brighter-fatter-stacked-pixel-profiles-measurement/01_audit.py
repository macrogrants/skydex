#!/usr/bin/env python3
"""Audit only (counts/schema/exposure inventory; NO pixel profile, NO shape-vs-flux
statistic): ecliptic slim inventories, frozen first-3 plan per (prog,tclass,filt),
star counts per flux bin under the candidate catalogue cuts, for detectors 1/9/18.
Writes plan_exposures.csv used verbatim by 03_measure.py. Run on kurn."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

WORK = "work/muse_eclipticbfpixel"
SEL = "work/muse_eclipticbf/selected_exposures.csv"
SOURCES = {"1020": "work/muse_eclipticbf/cat_slim/1020",
           "1083": "work/muse_eclipticbf/cat_slim/1083"}
DETS = [1, 9, 18]
NEXP = 3
BINS = [(17.0, 18.0), (18.0, 19.0), (19.0, 20.0), (20.0, 21.5)]

def main():
    os.makedirs(WORK, exist_ok=True)
    sel = pd.read_csv(SEL, dtype={"prog": str})
    sel["prog"] = sel["prog"].astype(str)
    sel = sel.sort_values(["prog", "tclass", "filt", "start", "exp"]).reset_index(drop=True)
    plan = []
    missing = []
    for (prog, tclass, filt), g in sel.groupby(["prog", "tclass", "filt"], sort=True):
        taken = 0
        for r in g.itertuples(index=False):
            if taken >= NEXP:
                break
            ok = True
            for det in DETS:
                fp = os.path.join(SOURCES[prog], f"{r.exp}_wfi{det:02d}_{filt.lower()}.parquet")
                if not os.path.exists(fp):
                    ok = False; missing.append(dict(prog=prog, tclass=tclass, filt=filt, exp=r.exp, det=det))
            if not ok:
                continue
            plan.append(dict(prog=prog, tclass=tclass, filt=filt, exp=r.exp, start=r.start,
                             exptime=float(r.exptime)))
            taken += 1
        print(prog, tclass, filt, "plan exposures", taken, flush=True)
    plan_df = pd.DataFrame(plan)
    plan_df.to_csv(f"{WORK}/plan_exposures.csv", index=False)
    audit = dict(n_plan_exposures=int(len(plan_df)),
                 n_groups=int(plan_df.groupby(["prog", "tclass", "filt"]).ngroups) if len(plan_df) else 0,
                 n_detector_exposures=int(len(plan_df) * len(DETS)),
                 missing_slim_files=missing,
                 schema_first=None)
    counts = []
    for r in plan_df.itertuples(index=False):
        for det in DETS:
            fp = os.path.join(SOURCES[r.prog], f"{r.exp}_wfi{det:02d}_{r.filt.lower()}.parquet")
            t = pq.read_table(fp)
            if audit["schema_first"] is None:
                audit["schema_first"] = t.schema.names
                # internal consistency check on the first plan file only (columns, not values)
                for col, want in (("prog", r.prog), ("tclass", r.tclass), ("filt", r.filt), ("exp", r.exp)):
                    got = sorted(set(t.column(col).to_pylist())) if col in t.schema.names else ["<missing>"]
                    print(f"schema check {col}: file values {got[:3]} plan {want}", flush=True)
            df = t.to_pandas()
            flux = df["psf_flux"].to_numpy(dtype=float)
            with np.errstate(divide="ignore", invalid="ignore"):
                mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
                sn = flux / df["psf_flux_err"].to_numpy(dtype=float)
            base = ((sn > 50) & (df["nn_distance"].to_numpy(dtype=float) > 2.0)
                    & (~df["is_extended"].fillna(True).to_numpy(dtype=bool))
                    & (df["x_psf"].to_numpy(dtype=float) >= 25) & (df["x_psf"].to_numpy(dtype=float) <= 4063)
                    & (df["y_psf"].to_numpy(dtype=float) >= 25) & (df["y_psf"].to_numpy(dtype=float) <= 4063))
            for bi, (lo, hi) in enumerate(BINS):
                n = int(np.sum(base & (mag >= lo) & (mag < hi if bi < 3 else mag <= hi)))
                counts.append(dict(prog=r.prog, tclass=r.tclass, filt=r.filt, exp=r.exp, det=det,
                                   bin=bi + 1, bin_lo=lo, bin_hi=hi, n=n))
    pd.DataFrame(counts).to_csv(f"{WORK}/audit_bin_counts.csv", index=False)
    with open(f"{WORK}/audit.json", "w") as fh:
        json.dump(audit, fh, indent=1)
    c = pd.DataFrame(counts)
    if len(c):
        print(c.groupby(["prog", "tclass", "filt", "bin"])["n"].agg(["sum", "min", "max"]).to_string())
    print(f"plan groups={audit['n_groups']} exposures={audit['n_plan_exposures']} det-exp={audit['n_detector_exposures']} missing={len(missing)}")
    print("AUDIT_DONE")

if __name__ == "__main__":
    main()
