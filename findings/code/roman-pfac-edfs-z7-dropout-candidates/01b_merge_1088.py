"""Program 1088 observed part of the program-1084 field in F106 (same sky cells).  Its visit catalogues are appended to the program-1084
cell files so that the master list and the forced photometry treat them as further F106 visits of the field.  The visit identifier gets the
prefix '88' (16 characters) so it cannot collide with a 1084 visit; the `key` column keeps the true object key in the 1088 tree.
Run once, after 01_fetch_l3cat.py 1084 and 1088 have finished and before 04_master.py 1084.  Idempotent."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, pandas as pd
m = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in glob.glob("work/highz/cat/1088/meta_*.csv")], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
m["visit"] = "88" + m.visit; nadd = 0; ncell = 0
for cell, g in m.groupby("cell"):
    src = "work/highz/cat/1088/%s.parquet" % cell; dst = "work/highz/cat/1084/%s.parquet" % cell
    if not os.path.exists(src): continue
    a = pd.read_parquet(src); a["visit"] = "88" + a["visit"].astype(str)
    if os.path.exists(dst):
        b = pd.read_parquet(dst); b["visit"] = b["visit"].astype(str); b = b[~b.visit.str.startswith("88") | (b.visit.str.len() != 16)]
        a = pd.concat([b, a], ignore_index=True)
    a.to_parquet(dst, index=False); nadd += len(g); ncell += 1
m.to_csv("work/highz/cat/1084/meta_1088.csv", index=False)
print("appended", nadd, "program-1088 F106 visit catalogues to", ncell, "cells of 1084")
