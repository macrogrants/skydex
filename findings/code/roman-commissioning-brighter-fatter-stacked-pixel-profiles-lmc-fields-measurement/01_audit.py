#!/usr/bin/env python3
"""Audit only (counts/schema/exposure inventory; NO pixel profile, NO shape-vs-flux
statistic): the frozen muse_lmcbf slim inventory (read-only), per-group exposure
lists from exposures_subset.csv, star counts per flux bin under the candidate
catalogue cuts, for detectors 1/9/18. Run on kurn."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

WORK = "work/muse_lmcbfpixel"
SLIM = "work/muse_lmcbf/cat_slim"
SUBSET = "work/muse_lmcbf/exposures_subset.csv"
DETS = [1, 9, 18]
BINS = [(17.0, 18.0), (18.0, 19.0), (19.0, 20.0), (20.0, 21.5)]

def real_filt(tag):
    t = str(tag).upper()
    for suf in ("E1", "E2"):
        if t.endswith(suf):
            return t[:-len(suf)]
    return t

def main():
    os.makedirs(WORK, exist_ok=True)
    sub = pd.read_csv(SUBSET, dtype=str)
    audit = dict(subset_file=SUBSET, slim_dir=SLIM, n_exposures=len(sub),
                 groups={})
    counts = []
    schema = None
    for (prog, tag), g in sub.groupby(["prog", "filt"], sort=True):
        tag_s = str(tag); prog_s = str(prog)
        audit["groups"][f"{prog_s} {tag_s}"] = dict(
            real_filter=real_filt(tag_s),
            exposures=sorted(g["exp"].tolist()),
            segs={str(r.exp): str(r.seg) for r in g.itertuples()})
        for e in sorted(g["exp"].tolist()):
            for det in DETS:
                fp = os.path.join(SLIM, f"{e}_wfi{det:02d}_{tag_s.lower()}.parquet")
                if not os.path.exists(fp):
                    counts.append(dict(prog=prog_s, filt=tag_s, exp=e, det=det,
                                       bin_lo=np.nan, bin_hi=np.nan, n=-1))
                    continue
                t = pq.read_table(fp)
                if schema is None:
                    schema = t.schema.names
                df = t.to_pandas()
                flux = df["psf_flux"].to_numpy(dtype=float)
                with np.errstate(divide="ignore", invalid="ignore"):
                    mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
                    sn = flux / df["psf_flux_err"].to_numpy(dtype=float)
                base = ((sn > 50) & (df["nn_distance"].to_numpy(dtype=float) > 1.0)
                        & (~df["is_extended"].fillna(True).to_numpy(dtype=bool))
                        & (df["x_psf"].to_numpy(dtype=float) >= 25) & (df["x_psf"].to_numpy(dtype=float) <= 4063)
                        & (df["y_psf"].to_numpy(dtype=float) >= 25) & (df["y_psf"].to_numpy(dtype=float) <= 4063))
                for lo, hi in BINS:
                    n = int(np.sum(base & (mag >= lo) & (mag < hi if hi < 21.5 else mag <= hi)))
                    counts.append(dict(prog=prog_s, filt=tag_s, exp=e, det=det, bin_lo=lo, bin_hi=hi, n=n))
        print(prog_s, tag_s, "exposures", len(g), flush=True)
    audit["schema_first"] = schema
    audit["n_planned_det_exposures"] = int(len(sub) * len(DETS))
    audit["n_missing_slim_files"] = int(sum(1 for c in counts if c["n"] == -1))
    pd.DataFrame(counts).to_csv(f"{WORK}/audit_bin_counts.csv", index=False)
    with open(f"{WORK}/audit.json", "w") as fh:
        json.dump(audit, fh, indent=1)
    c = pd.DataFrame(counts)
    c = c[c["n"] >= 0]
    print(c.groupby(["prog", "filt", "bin_lo"])["n"].agg(["sum", "min", "max"]).to_string())
    print("AUDIT_DONE")

if __name__ == "__main__":
    main()
