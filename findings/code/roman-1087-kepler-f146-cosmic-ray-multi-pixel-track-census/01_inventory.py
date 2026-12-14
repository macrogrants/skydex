#!/usr/bin/env python3
"""Verify frozen 1087 sample keys exist in data/index/keys.tsv; write sample.csv.
No L2 pixel data read here (metadata/sample ids only, per RULES.md)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv

WORK = "work/muse_keptracks"
os.makedirs(WORK, exist_ok=True)

rows = []
for exp, date in [
    ("r0108701001001001001_0001", "2026-10-09"),
    ("r0108701001001001001_0002", "2026-10-09"),
    ("r0108702029001001012_0001", "2026-11-03"),
    ("r0108702029001001012_0002", "2026-11-03"),
]:
    for d in range(1, 19):
        rows.append((1087, "f146", date, exp, d))

print("sample det-exp:", len(rows))
assert len(rows) == 72, len(rows)

keys = set()
with open("data/index/keys.tsv") as fh:
    for line in fh:
        keys.add(line.split("\t")[0].strip())
print("keys loaded:", len(keys))

missing = []
for prog, filt, date, exp, d in rows:
    k = f"roman/public/{prog}/L2/{exp}_wfi{d:02d}_{filt}_cal.asdf"
    if k not in keys:
        missing.append(k)
print("missing keys:", len(missing))
for m in missing[:20]:
    print("MISSING", m)

with open(f"{WORK}/sample.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["prog", "filt", "date", "exp", "det"])
    w.writerows(rows)
with open(f"{WORK}/inventory.txt", "w") as fh:
    fh.write(f"sample det-exp {len(rows)}\nkeys loaded {len(keys)}\nmissing {len(missing)}\n")
    for m in missing:
        fh.write("MISSING " + m + "\n")
    fh.write("prog 1087 f146 28.46223 s: 2026-10-09 x2 exp + 2026-11-03 x2 exp, 18 dets each = 72\n")
if missing:
    raise SystemExit(f"FAIL: {len(missing)} missing L2 keys")
print("INVENTORY_OK")
