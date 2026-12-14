#!/usr/bin/env python3
"""Audit only (counts/schema/exposure inventory; NO pixel profile, NO shape-vs-flux
statistic): kepbf slim inventory, frozen first-12 exposure list, star counts per
flux bin under the candidate catalogue cuts, for detectors 1/9/18. Run on kurn."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob, json, re
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

WORK = "work/muse_kepbfpixel"
SOURCES = [("1087", "work/muse_kepbf/cat_slim1087")]
DETS = [1, 9, 18]
NEXP = 12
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
        all_exp = sorted(set(e for (f_, e) in exps if f_ == "146"))
        frozen = all_exp[:NEXP]
        audit[prog] = dict(n_files=len(files), n_exposures_slim=len(all_exp),
                           frozen_first12=frozen,
                           groups={"F146": frozen},
                           exptime_note="28.46223 s example in kepbf audit.json (first cached full-L4 header)")
        schema = None
        for filt in ["146"]:
            exp_list = sorted(e for (f_, e) in exps if f_ == filt)
            for e in frozen:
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
            print(prog, filt, "exposures_slim", len(exp_list), "frozen", frozen, flush=True)
        audit[prog]["schema_first"] = schema
    pd.DataFrame(counts).to_csv(f"{WORK}/audit_bin_counts.csv", index=False)
    with open(f"{WORK}/audit.json", "w") as fh:
        json.dump(audit, fh, indent=1)
    c = pd.DataFrame(counts)
    print(c.groupby(["prog", "filt", "bin_lo"])["n"].agg(["sum", "min", "max"]).to_string())
    print("AUDIT_DONE")

if __name__ == "__main__":
    main()
