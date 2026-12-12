import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import re, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import sys
sys.path.insert(0, "code/muse_bcgenvelope")
from bcg_lib import ANN_OTHER, ANN_ABELL, SIMBAD_BCG_ABELL

cf = pd.read_csv("work/muse_icl/results/clusters_chosen.csv", dtype={"prog": str})
fin = pd.read_csv("work/muse_icl/results/cluster_final.csv", dtype={"prog": str})
fin["cov_ann"] = pd.to_numeric(fin["cov_ann"], errors="coerce")
fin["Rvalid"] = pd.to_numeric(fin["Rvalid"], errors="coerce")

def get(cid):
    return cf[cf.cluster_id == cid].iloc[0]

sel = []
sel.append("Abell3128")
sel.append("1062_NAME_RRB2014_RM_J035250.8-492809.2")
f1084 = fin[(fin.prog == "1084") & (fin.Rvalid >= 290)]
sel += list(f1084.cid)
f1049 = fin[(fin.prog == "1049") & (fin.Rvalid >= 290)].sort_values("cov_ann", ascending=False).head(4)
sel += list(f1049.cid)
print("selected:", sel, flush=True)

rows = []
tiles_by_prog = {}
for cid in sel:
    r = get(cid)
    ab = (cid == "Abell3128")
    rows.append(dict(cluster_id=cid, prog=str(r.prog), name=r["name"], ra=float(r.ra), dec=float(r.dec),
                     is_abell=ab, centre_src="clusters_chosen (wave-1 verified centre)",
                     simbad_bcg_ra=(SIMBAD_BCG_ABELL[0] if ab else np.nan),
                     simbad_bcg_dec=(SIMBAD_BCG_ABELL[1] if ab else np.nan)))
B = pd.DataFrame(rows)
B.to_csv("work/muse_bcgenvelope/results/bcg_list.csv", index=False)
print(B.to_string(), flush=True)

visit_re = re.compile(r"_v(\d+)_")
for prog, g in B.groupby("prog"):
    T = pd.read_csv(f"work/muse_icl/results/tiles_{prog}.csv", dtype={"prog": str})
    keep = pd.Series(False, index=T.index)
    for _, c in g.iterrows():
        ann_outer = ANN_ABELL[1] if c.is_abell else ANN_OTHER[1]
        dra = (T.ra_c - c.ra + 180) % 360 - 180
        dra = dra * np.cos(np.radians(c.dec)) * 3600.0
        ddec = (T.dec_c - c.dec) * 3600.0
        keep |= (np.hypot(dra, ddec) < ann_outer + 250)
    T = T[keep].reset_index(drop=True)
    T["tile_idx"] = np.arange(len(T))
    T["visit"] = [ (visit_re.search(k).group(1) if visit_re.search(k) else "") for k in T.key ]
    T.to_csv(f"work/muse_bcgenvelope/results/tiles_bcg_{prog}.csv", index=False)
    print(prog, "tiles kept", len(T), "visits", sorted(T.visit.unique()), flush=True)
print("setup done")
