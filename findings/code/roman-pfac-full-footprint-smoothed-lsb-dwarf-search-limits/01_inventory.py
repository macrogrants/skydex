import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import re, collections, pandas as pd

os.makedirs("work/muse_smoothpfsc/results", exist_ok=True)
catcells = set(f[:-8] for f in os.listdir("work/highz/cat/1084") if f.endswith(".parquet"))
# F158 coadds per cell -> visits; F106 likewise
f158 = collections.defaultdict(list)
f106 = collections.defaultdict(list)
sizes = {}
for line in open("data/index/keys.tsv"):
    if "/1084/L3/" not in line:
        continue
    parts = line.rstrip("\n").split("\t")
    k = parts[0]
    m = re.match(r"roman/public/1084/L3/r01084_p_(v[^_]+)_([^_]+)_f158_coadd\.asdf$", k)
    if m:
        f158[m.group(2)].append(m.group(1)); sizes[k] = int(parts[2]); continue
    m = re.match(r"roman/public/1084/L3/r01084_p_(v[^_]+)_([^_]+)_f106_coadd\.asdf$", k)
    if m:
        f106[m.group(2)].append(m.group(1))

def choose(cell, pref):
    vs = sorted(set(f158[cell]))
    return pref if pref in vs else vs[0]

def choose106(cell):
    if cell not in f106:
        return None
    vs = sorted(set(f106[cell]))
    return "v06001001001001" if "v06001001001001" in vs else vs[0]

rows = []
for cell in sorted(f158):
    rows.append(dict(cell=cell, in_cached_cat=cell in catcells, n_f158_visits=len(set(f158[cell])),
                     visit_chosen=choose(cell, "v02002001001001"),
                     f106_visit_chosen=choose106(cell) or "",
                     wave6_block=cell in [f"261p72x{x}y{y}" for x in range(34, 38) for y in range(64, 68)]))
df = pd.DataFrame(rows)
foot = df[df.in_cached_cat].copy()
foot.to_csv("work/muse_smoothpfsc/results/footprint.csv", index=False)
df[~df.in_cached_cat].to_csv("work/muse_smoothpfsc/results/excluded_no_cached_cat.csv", index=False)
excl = pd.DataFrame([dict(cell=c, reason="cached catalogue cell, no F158 coadd in keys.tsv") for c in sorted(catcells - set(f158))])
excl.to_csv("work/muse_smoothpfsc/results/excluded_no_f158_coadd.csv", index=False)
print(f"F158 distinct cells={len(df)} cached={len(catcells)} footprint(intersection)={len(foot)}")
print(f"excluded no-F158-coadd={len(excl)} excluded no-cache={int((~df.in_cached_cat).sum())}")
print("chosen visit counts (top):")
print(foot.visit_chosen.value_counts().head(15).to_string())
print("wave6 block cells in footprint:", int(foot.wave6_block.sum()))
print("cells with an F106 coadd:", int((foot.f106_visit_chosen != "").sum()))
foot.to_csv("work/muse_smoothpfsc/results/inventory_summary.csv", index=False)
