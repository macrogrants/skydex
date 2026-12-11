"""Merge the main-channel final list with the bright-channel objects that are not already in it:
work/bulge2/candidates_list.csv (id, ra, dec, tile, idx, cls, tier, S3, channel, tiles_dir) and
work/bulge2/select/s3_table_all.csv (both S3 tables, for the VVV baseline columns)."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
M = pd.read_csv(os.path.join(WORK, "final.csv"), low_memory=False).assign(channel="main", tiles_dir="tiles")
B = pd.read_csv(os.path.join(WORK, "final_bright.csv"), low_memory=False); new = pd.read_csv(os.path.join(WORK, "select_bright", "s4_new_targets.csv"))
B = B[B.id.isin(new.id)].assign(channel="bright", tiles_dir="tiles_sat")
C = pd.concat([M, B], ignore_index=True)[["id", "ra", "dec", "tile", "idx", "cls", "tier", "S3", "channel", "tiles_dir"]]
# the same star can be in two overlapping tiles: keep one entry per 0.3 arcsec
from scipy.spatial import cKDTree
xy = np.c_[C.ra * C0, C.dec] * 3600; keep = np.ones(len(C), bool)
for i, j in sorted(cKDTree(xy).query_pairs(0.3)):
    if keep[i]:
        keep[j] = False
print("duplicates removed:", C.id[~keep].tolist()); C = C[keep].reset_index(drop=True)
C.to_csv(os.path.join(WORK, "candidates_list.csv"), index=False)
a = pd.read_csv(os.path.join(WORK, "select", "s3_table.csv"), low_memory=False); b = pd.read_csv(os.path.join(WORK, "select_bright", "s3_table.csv"), low_memory=False)
pd.concat([a, b[b.id.isin(B.id)]], ignore_index=True).to_csv(os.path.join(WORK, "select", "s3_table_all.csv"), index=False)
print(C.groupby(["channel", "cls"]).size().to_string())
