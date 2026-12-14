#!/usr/bin/env python3
"""Verify frozen 1043 sample keys exist in data/index/keys.tsv; write sample.csv.
Sample = muse_1043cosmic frozen subsample (RULES.md). No L2 pixel data here."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv

WORK = "work/muse_1043tracks"
os.makedirs(WORK, exist_ok=True)

# (epoch index, filt, visit stem, date)
VISITS = [
    (0, "f062", "r0104301001001001001", "2026-09-20"),
    (0, "f158", "r0104301001001004001", "2026-09-20"),
    (1, "f062", "r0104304003001002001", "2026-10-23"),
    (1, "f158", "r0104304003001005001", "2026-10-23"),
    (2, "f062", "r0104305003001002001", "2026-11-15"),
    (2, "f158", "r0104305003001005001", "2026-11-15"),
]
DETS = [1, 3, 5, 7, 9, 11, 13, 15, 17]
rows = []
for epoch, filt, stem, date in VISITS:
    for rep in (1, 2, 3, 4):
        exp = f"{stem}_{rep:04d}"
        for d in DETS:
            rows.append((1043, filt, date, exp, d, epoch))
print("sample det-exp:", len(rows))
assert len(rows) == 216, len(rows)

keys = set()
with open("data/index/keys.tsv") as fh:
    for line in fh:
        keys.add(line.split("\t")[0].strip())
print("keys loaded:", len(keys))

missing = []
for prog, filt, date, exp, d, epoch in rows:
    k = f"roman/public/{prog}/L2/{exp}_wfi{d:02d}_{filt}_cal.asdf"
    if k not in keys:
        missing.append(k)
print("missing keys:", len(missing))
for m in missing[:20]:
    print("MISSING", m)

with open(f"{WORK}/sample.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["prog", "filt", "date", "exp", "det", "epoch"])
    w.writerows(rows)
with open(f"{WORK}/inventory.txt", "w") as fh:
    fh.write(f"sample det-exp {len(rows)}\nkeys loaded {len(keys)}\nmissing {len(missing)}\n")
    for m in missing:
        fh.write("MISSING " + m + "\n")
    fh.write("by epoch/filter: e0f062=36 e0f158=36 e1f062=36 e1f158=36 e2f062=36 e2f158=36 (4 repeats x 9 odd det each)\n")
    fh.write("cells(epoch,filter,det)=54 x4 repeats; pilot (excluded planted): e0 f062 r0104301001001001001_0001 wfi01\n")
if missing:
    raise SystemExit(f"FAIL: {len(missing)} missing L2 keys")
print("INVENTORY_OK")
