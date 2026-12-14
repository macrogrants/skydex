#!/usr/bin/env python3
"""Audit only (counts/schema/exposure inventory; NO pixel profile, NO shape-vs-flux
statistic): slim inventories, per-group exposure lists, star counts per flux bin
under the candidate catalogue cuts, for detectors 1/9/18. Run on kurn."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json, re
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

WORK = "work/muse_bfpixelstacksdeep"
SOURCES = [("1049", "work/muse_binaries/cat_slim/1049"),
           ("1062", "work/muse_psfshape/cat_slim/1062"),
           ("1084", "work/muse_bfdeepfields/cat_slim1084")]
DETS = [1, 9, 18]
BINS = [(17.0, 18.0), (18.0, 19.0), (19.0, 20.0), (20.0, 21.5)]

def parse(fn):
    m = re.match(r"(.+)_wfi(\d\d)_f(\w+)\.parquet$", os.path.basename(fn))
    return m.group(1), int(m.group(2)), m.group(3).upper()

def main():
    os.makedirs(WORK, exist_ok=True)
    audit = {}; counts = []
    for prog, d in SOURCES:
        files = sorted(glob.glob(os.path.join(d, "*.parquet")))
        exps = {}
        for f in files:
            e, det, filt = parse(f)
            exps.setdefault((filt, e), []).append(det)
        audit[prog] = dict(n_files=len(files),
                           groups={f"{k[0]}": sorted(set(x[1] for x in exps if x[0] == k[0])) for k in exps},
                           exptime_note="from exposure index")
        schema = None
        for filt in sorted(set(k[0] for k in exps)):
            exp_list = sorted(e for (f_, e) in exps if f_ == filt)
            for e in exp_list[:3]:  # first 3 exposures per filter (candidate frozen subset)
                for det in DETS:
                    fp = os.path.join(d, f"{e}_wfi{det:02d}_f{filt.lower()}.parquet")
                    if not os.path.exists(fp):
                        continue
                    t = pq.read_table(fp)
                    if schema is None: schema = t.schema.names
                    df = t.to_pandas()
                    flux = df["psf_flux"].to_numpy(dtype=float)
                    with np.errstate(divide="ignore", invalid="ignore"):
                        mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
                        sn = flux / df["psf_flux_err"].to_numpy(dtype=float)
                    base = ((sn > 50) & (df["nn_distance"].to_numpy(dtype=float) > 2.0)
                            & (~df["is_extended"].fillna(True).to_numpy(dtype=bool))
                            & (df["x_psf"].to_numpy(dtype=float) >= 25) & (df["x_psf"].to_numpy(dtype=float) <= 4063)
                            & (df["y_psf"].to_numpy(dtype=float) >= 25) & (df["y_psf"].to_numpy(dtype=float) <= 4063))
                    for lo, hi in BINS:
                        n = int(np.sum(base & (mag >= lo) & (mag < hi if hi < 21.5 else mag <= hi)))
                        counts.append(dict(prog=prog, filt=filt, exp=e, det=det, bin_lo=lo, bin_hi=hi, n=n))
            print(prog, filt, "exposures", len(exp_list), exp_list[:4], flush=True)
        audit[prog]["schema_first"] = schema
    pd.DataFrame(counts).to_csv(f"{WORK}/audit_bin_counts.csv", index=False)
    with open(f"{WORK}/audit.json", "w") as fh:
        json.dump(audit, fh, indent=1)
    c = pd.DataFrame(counts)
    print(c.groupby(["prog", "filt", "bin_lo"])["n"].agg(["sum", "min", "max"]).to_string())
    print("AUDIT_DONE")

if __name__ == "__main__":
    main()
