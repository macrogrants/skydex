#!/usr/bin/env python3
"""Verify frozen 1007 sample keys exist in data/index/keys.tsv; write sample.csv.
No L2 pixel data read here (RULES.md frozen 2026-12-14)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv

WORK = "work/muse_1007tracks"
os.makedirs(WORK, exist_ok=True)

# (cell, pointing, prog, filt, texp_class, stem) — repeats _0001.._0004 appended
CELLS = [
    ("A", 0, 1007, "f062", 66.41188, "r0100701001001003001"),
    ("B", 0, 1007, "f146", 60.08694, "r0100701001001013001"),
    ("C", 16, 1007, "f062", 66.41188, "r0100701001001004002"),
    ("D", 16, 1007, "f146", 60.08694, "r0100701001001014002"),
]
DETS = [1, 3, 5, 7, 9, 11, 13, 15, 17]

rows = []
for cell, ptg, prog, filt, texp, stem in CELLS:
    for rep in (1, 2, 3, 4):
        exp = f"{stem}_{rep:04d}"
        for d in DETS:
            rows.append((cell, ptg, prog, filt, texp, exp, d, rep))

print("sample det-exp:", len(rows))
assert len(rows) == 144, len(rows)

keys = set()
with open("data/index/keys.tsv") as fh:
    for line in fh:
        keys.add(line.split("\t")[0].strip())
print("keys loaded:", len(keys))

missing = []
for cell, ptg, prog, filt, texp, exp, d, rep in rows:
    k = f"roman/public/{prog}/L2/{exp}_wfi{d:02d}_{filt}_cal.asdf"
    if k not in keys:
        missing.append(k)
print("missing keys:", len(missing))
for m in missing[:20]:
    print("MISSING", m)

with open(f"{WORK}/sample.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["cell", "pointing", "prog", "filt", "texp_class", "exp", "det", "repeat"])
    w.writerows(rows)
with open(f"{WORK}/inventory.txt", "w") as fh:
    fh.write(f"sample det-exp {len(rows)}\nkeys loaded {len(keys)}\nmissing {len(missing)}\n")
    for m in missing:
        fh.write("MISSING " + m + "\n")
    fh.write("cells: A p00 f062 66.41188s r0100701001001003001_0001..4; "
             "B p00 f146 60.08694s r0100701001001013001_0001..4; "
             "C p16 f062 66.41188s r0100701001001004002_0001..4; "
             "D p16 f146 60.08694s r0100701001001014002_0001..4\n")
    fh.write("detectors odd 1,3,5,7,9,11,13,15,17; det-exp 144; cells 4; units 36\n")
    fh.write("pilots (census members): P1 A r0100701001001003001_0001 wfi01 f062; "
             "P2 D r0100701001001014002_0001 wfi01 f146\n")
if missing:
    raise SystemExit(f"FAIL: {len(missing)} missing L2 keys")
print("INVENTORY_OK")
