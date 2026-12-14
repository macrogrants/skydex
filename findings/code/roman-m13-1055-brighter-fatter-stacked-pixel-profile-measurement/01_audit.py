#!/usr/bin/env python3
"""Audit only (counts/schema/exposure inventory; NO pixel profile, NO
shape-vs-flux statistic): first-3 stride-subset exposures per date,
candidate counts per (date,exp,det,magbin,radialbin) under the frozen
nn>1 sample, is_extended fractions reported not cut. Run on kurn."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

WORK = "work/muse_m13bfpixel"
SLIM = "work/muse_m13bf/cat_slim1055"
SUBSET = "work/muse_m13bf/exposures_1055_subset.csv"
DETS = list(range(1, 19))
BINS = [(17.0, 18.0), (18.0, 19.0), (19.0, 20.0), (20.0, 21.5)]
RBINS = [(0.0, 60.0, "core60"), (60.0, 180.0, "inner60_180"), (180.0, 540.0, "mid180_540"), (540.0, 1e18, "outer540p")]
CRA, CDEC = 250.4218, 36.4599
NEXP = 3

def main():
    os.makedirs(WORK, exist_ok=True)
    sub = pd.read_csv(SUBSET)
    sel = {}
    for d, g in sub.groupby("date"):
        sel[int(d)] = sorted(g["exp"].unique())[:NEXP]
    rows = []; rrows = []; audit = {"exposures_per_date": {str(k): v for k, v in sel.items()}, "dets": DETS}
    schema = None
    for date, elist in sel.items():
        for e in elist:
            for det in DETS:
                fp = f"{SLIM}/{e}_wfi{det:02d}_f146.parquet"
                if not os.path.exists(fp):
                    rows.append(dict(date=date, exp=e, det=det, missing=1))
                    continue
                t = pq.read_table(fp)
                if schema is None: schema = t.schema.names
                df = t.to_pandas()
                flux = df["psf_flux"].to_numpy(dtype=float)
                with np.errstate(divide="ignore", invalid="ignore"):
                    mag = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
                    sn = flux / df["psf_flux_err"].to_numpy(dtype=float)
                xs = df["x_psf"].to_numpy(dtype=float); ys = df["y_psf"].to_numpy(dtype=float)
                nn = df["nn_distance"].to_numpy(dtype=float)
                ext = df["is_extended"].fillna(False).to_numpy(dtype=bool)
                r = np.hypot((df["ra_psf"].to_numpy(dtype=float) - CRA) * np.cos(np.deg2rad(CDEC)),
                             df["dec_psf"].to_numpy(dtype=float) - CDEC) * 3600.0
                base = ((sn > 50) & (nn > 1.0) & (xs >= 25) & (xs <= 4063) & (ys >= 25) & (ys <= 4063)
                        & (mag >= 17.0) & (mag <= 21.5) & np.isfinite(r))
                for bi, (lo, hi) in enumerate(BINS):
                    mb = base & (mag >= lo) & (mag < hi if bi < 3 else mag <= hi)
                    rows.append(dict(date=date, exp=e, det=det, bin=bi + 1, n=int(mb.sum()),
                                     n_notext=int((mb & ~ext).sum()), ext_frac_base=float(ext[mb].mean()) if mb.any() else np.nan,
                                     n_slim=len(df)))
                    for ri, (rlo, rhi, rname) in enumerate(RBINS):
                        m = mb & (r >= rlo) & (r < rhi)
                        rrows.append(dict(date=date, exp=e, det=det, bin=bi + 1, radial=rname, radial_idx=ri, n=int(m.sum())))
            print(date, e, flush=True)
    audit["schema_first"] = schema
    pd.DataFrame(rows).to_csv(f"{WORK}/audit_bin_counts.csv", index=False)
    pd.DataFrame(rrows).to_csv(f"{WORK}/audit_radial_counts.csv", index=False)
    with open(f"{WORK}/audit.json", "w") as fh:
        json.dump(audit, fh, indent=1)
    c = pd.DataFrame(rrows)
    print(c.groupby(["date", "radial", "bin"])["n"].sum().to_string())
    print("AUDIT_DONE")

if __name__ == "__main__":
    main()
