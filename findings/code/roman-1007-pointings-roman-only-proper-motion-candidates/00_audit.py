import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, glob, csv, collections
warnings.simplefilter("ignore")
import asdf
from astropy.time import Time
import sys
sys.path.insert(0, "code")
from s3util import get
W = "work/muse_1007pmroman"
os.makedirs(W + "/wcs_scratch", exist_ok=True)
lines = []
def log(s):
    print(s, flush=True); lines.append(s)
# Exposure lists from the frozen release key listing (read-only).
def det_cats(prog):
    out = []
    for line in open("data/index/keys.tsv"):
        k = line.split("\t")[0]; p = k.split("/")
        if len(p) >= 5 and p[2] == prog and p[3] == "L4" and "_wfi" in p[4] and p[4].endswith("_f146_cat.parquet"):
            out.append(k)
    return sorted(out)
c1007 = det_cats("1007"); c1043 = det_cats("1043")
e1007 = sorted(set(c.split("/")[-1].split("_wfi")[0] for c in c1007))
e1043 = sorted(set(c.split("/")[-1].split("_wfi")[0] for c in c1043))
log("1007 F146 det cats %d exposures %d" % (len(c1007), len(e1007)))
log("1043 F146 det cats %d exposures %d" % (len(c1043), len(e1043)))
c1087 = sorted(glob.glob("work/pm/kepler1087/roman/*_f146.parquet"))
log("1087 pm-cache F146 det cats %d" % len(c1087))
# 1043 exposure MJDs from wcs headers (small files, deleted after parse).
def wcs_mjd(key):
    dest = W + "/wcs_scratch/tmp_wcs.asdf"
    if os.path.exists(dest): os.remove(dest)
    get(key, dest)
    with asdf.open(dest) as af:
        m = af["roman"]["meta"]["exposure"]
        t0 = Time(str(m["start_time"])).mjd; t1 = Time(str(m["end_time"])).mjd
    os.remove(dest)
    return 0.5 * (t0 + t1)
rows = []
for exp in e1043:
    mjd = wcs_mjd("roman/public/1043/L2/%s_wfi01_f146_wcs.asdf" % exp)
    grp = "EARLY" if mjd < 61340.0 else ("LATE" if mjd >= 61358.0 else "MID")
    rows.append(dict(exp=exp, mjd="%.6f" % mjd, date=str(Time(mjd, format="mjd").isot)[:10], group=grp))
with open(W + "/exposures_1043_f146.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["exp", "mjd", "date", "group"]); w.writeheader(); w.writerows(rows)
cnt = collections.Counter((r["group"], r["date"]) for r in rows)
for k in sorted(cnt): log("1043 %s %s exposures %d" % (k[0], k[1], cnt[k]))
sel = [r for r in rows if r["group"] in ("EARLY", "LATE")]
log("1043 selected EARLY+LATE exposures %d of %d (MID not fetched)" % (len(sel), len(rows)))
with open(W + "/exposures_1007_f146.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["exp"]); [w.writerow([e]) for e in e1007]
# Dedup / cache existence (no positions fitted here).
for p in ["work/pm/kepler1087/products/kepler_candidates.csv",
          "work/pm/kepler1087/footprint_det.csv",
          "work/muse_keppmroman/passers_gaia.csv",
          "work/muse_kepgaia4new/gaia/gaia4_1087.csv",
          "work/pm/kepler1087/gaia_all.parquet",
          "work/diff1007/HANDOFF.md"]:
    log("exists %s %s" % (p, os.path.exists(p)))
span = (min(r["mjd"] for r in rows), max(r["mjd"] for r in rows))
log("1043 F146 MJD span %s..%s" % span)
open(W + "/audit.txt", "w").write("\n".join(lines) + "\n")
log("AUDIT DONE")
