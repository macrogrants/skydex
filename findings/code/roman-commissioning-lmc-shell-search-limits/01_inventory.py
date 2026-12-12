import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
"""Inventory program 1018 L3 coadds in keys.tsv; choose one coadd per sky cell
(median visit-group token, frozen in work/muse_snr/RULES.md)."""
import collections, csv, re

cell_visits = collections.defaultdict(list)
cell_size = {}
for line in open("data/index/keys.tsv"):
    if "roman/public/1018/L3/" not in line or "_coadd.asdf" not in line:
        continue
    parts = line.strip().split()
    key = parts[0]
    m = re.search(r"_(v\d+)_([0-9a-z]+)_(f\d+)_coadd\.asdf$", key)
    if not m:
        continue
    visit, cell, filt = m.groups()
    cell_visits[cell].append((visit, key, int(parts[2])))
    assert filt == "f146"

rows = []
for cell in sorted(cell_visits):
    vlist = sorted(cell_visits[cell])
    visit, key, size = vlist[len(vlist) // 2]
    rows.append(dict(cell=cell, visit=visit, key=key, size_bytes=size,
                     n_tokens=len(vlist), filt="f146"))
os.makedirs("work/muse_snr", exist_ok=True)
with open("work/muse_snr/inventory.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(f"cells={len(rows)} tokens_total={sum(r['n_tokens'] for r in rows)}")
print("distinct chosen visits:", len(set(r['visit'] for r in rows)))
print("total chosen bytes GB:", sum(r['size_bytes'] for r in rows)/1e9)
