import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import csv, re, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_1026gain"
os.makedirs(W, exist_ok=True)
lines = []
def log(s=""):
    lines.append(str(s)); print(s, flush=True)

# keys.tsv inventory (counts only)
kt = "data/index/keys.tsv"
log(f"keys.tsv exists={os.path.exists(kt)}")
n1026 = 0; levels = {}; cal_stems = set(); dets_by_level = {}
if os.path.exists(kt):
    with open(kt) as fh:
        hdr = fh.readline().strip().split("\t")
        log(f"keys header={hdr}")
        ki = hdr.index("key") if "key" in hdr else 0
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            k = parts[ki] if len(parts) > ki else parts[0]
            if "/1026/" in k:
                n1026 += 1
                m = re.search(r"/1026/(L\d)/", k)
                lev = m.group(1) if m else "?"
                levels[lev] = levels.get(lev, 0) + 1
                if lev == "L2" and k.endswith("_cal.asdf"):
                    cal_stems.add(k)
log(f"1026 keys total={n1026} by_level={levels}")
log(f"distinct L2 _cal keys={len(cal_stems)}")
for k in sorted(cal_stems)[:25]:
    log(f" cal {k.rsplit('/',1)[-1]}")
expids = set()
dets = set()
for k in cal_stems:
    b = k.rsplit("/",1)[-1]
    m = re.match(r"(r\d+)_(\d+)_(wfi\d+)_f146_cal\.asdf", b)
    if m:
        expids.add(m.group(1)+"_"+m.group(2)); dets.add(m.group(3))
log(f"distinct exposure ids in L2 cal keys={sorted(expids)}")
log(f"detectors={sorted(dets)} ndet={len(dets)}")

# frames metadata (no grid values)
fn = "work/muse_1026skyflat/frames_new.csv"
log(f"frames exists={os.path.exists(fn)}")
if os.path.exists(fn):
    with open(fn) as fh:
        rows = list(csv.DictReader(fh))
    log(f"frames rows={len(rows)}")
    for col in ("nblocks", "nblocks_bright"):
        vals = [float(r[col]) for r in rows if r.get(col)]
        log(f" {col} min={min(vals):.0f} median={float(np.median(vals)):.0f} max={max(vals):.0f}")
    log(f" status set={sorted(set(r.get('status','') for r in rows))} badq set={sorted(set((r.get('badq') or '') for r in rows))}")
    log(f" exptimes={sorted(set(r.get('exptime','') for r in rows))} dates={sorted(set(r.get('date','') for r in rows))}")
    log(f" dets={sorted(set(r.get('det','') for r in rows))}")

# grid file shapes only (no values read beyond keys/shape/dtype)
gdir = "work/muse_1026skyflat/grids"
files = sorted(os.listdir(gdir)) if os.path.isdir(gdir) else []
log(f"grid files={len(files)}")
for fn2 in files:
    z = np.load(os.path.join(gdir, fn2))
    info = {k: (z[k].shape, str(z[k].dtype)) for k in z.files}
    log(f" {fn2} {info}")
    break
log("AUDIT_DONE counts/metadata only; no G values summarised")
open(f"{W}/audit_report.txt", "w").write("\n".join(lines) + "\n")
