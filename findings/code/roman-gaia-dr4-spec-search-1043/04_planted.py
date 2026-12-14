import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Offline planted test of the matcher (mechanics only): plant synthetic Roman
# positions exactly on 20 DR4 QSO rows (chosen isolated from the real parent),
# and the same positions offset +30 arcsec in Dec. Recovery must be 20/20
# on-position and 0/20 (as the planted source_id) offset.
import math
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_gaiadr41043spec")
from gate import gate
gate("04_planted")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_gaiadr41043spec")
cat = pd.read_csv(os.path.join(W, "dr4_catalogue.csv"), dtype={"source_id": str})
par = pd.read_csv(os.path.join(ROOT, "work/muse_1043deepvar/parent.csv"))
cosd = math.cos(math.radians(46.3))
from scipy.spatial import cKDTree
pool = cat[(cat.dr4_class == "QSO") & cat.dr4_z.notna()].reset_index(drop=True)
ptree = cKDTree(np.c_[par.ra.to_numpy(float) * cosd, par.dec.to_numpy(float)])
dmin, _ = ptree.query(np.c_[pool.ra_prop.to_numpy(float) * cosd, pool.dec_prop.to_numpy(float)], k=1)
pool["sep_parent"] = dmin * 3600.0
cand = pool[pool.sep_parent > 10.0].reset_index(drop=True)
take = cand.iloc[np.linspace(0, len(cand) - 1, min(20, len(cand))).astype(int)] if len(cand) else cand
tree = cKDTree(np.c_[cat.ra_prop.to_numpy(float) * cosd, cat.dec_prop.to_numpy(float)])
cat_ids = cat.source_id.to_numpy()
def recover(ras, decs):
    d, idx = tree.query(np.c_[np.asarray(ras) * cosd, np.asarray(decs)], k=1)
    return d * 3600.0, cat_ids[idx]
lines = []
ok = True
if len(take) == 0:
    lines.append("PLANTED TEST NOT CHECKED: no isolated DR4 QSO rows in catalogue (pool=%d)" % len(pool))
    ok = False
else:
    sep0, ids0 = recover(take.ra_prop.to_numpy(float), take.dec_prop.to_numpy(float))
    hit0 = (sep0 <= 1.0) & (ids0 == take.source_id.to_numpy())
    lines.append("planted on-position: %d/%d recovered same source_id within 1arcsec (pool isolated=%d)" % (int(hit0.sum()), len(take), len(cand)))
    sep1, ids1 = recover(take.ra_prop.to_numpy(float), take.dec_prop.to_numpy(float) + 30 / 3600.0)
    hit1 = (sep1 <= 1.0) & (ids1 == take.source_id.to_numpy())
    lines.append("planted offset +30arcsec Dec: %d/%d recovered same source_id within 1arcsec (expect 0)" % (int(hit1.sum()), len(take)))
    ok = bool(hit0.all() and not hit1.any())
lines.append("PLANTED TEST PASS" if ok else "PLANTED TEST FAIL")
open(os.path.join(W, "planted_summary.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
if not ok:
    sys.exit(4)
