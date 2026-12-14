#!/usr/bin/env python3
"""Verify frozen ecliptic sample keys exist in data/index/keys.tsv; write sample.csv.
No L2 pixel data read here (metadata/sample ids only, per RULES.md)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv

WORK = "work/muse_ecliptictracks"
os.makedirs(WORK, exist_ok=True)

# (cell, texp_class, prog, filt, texp_class_value, exposures)
CELLS = [
    ("A", "G307", 1020, "f062", 306.76, [f"r0102001002001001001_000{i}" for i in (1, 2, 3, 4)]),
    ("B", "G307", 1020, "f213", 306.76, [f"r0102001002001007001_000{i}" for i in (1, 2, 3, 4)]),
    ("C", "G120", 1020, "f062", 120.17, ["r0102005048001001001_0001", "r0102005048001001001_0002",
                                         "r0102005049001001001_0001", "r0102005049001001001_0002"]),
    ("D", "G120", 1020, "f213", 120.17, ["r0102005038001001001_0001", "r0102005038001001001_0002",
                                         "r0102005039001001001_0001", "r0102005039001001001_0002"]),
    ("E", "G294", 1083, "f062", 294.11, ["r0108303005001002001_0001", "r0108303005001002001_0002",
                                         "r0108303005001002001_0003", "r0108303005001002002_0001"]),
    ("F", "G294", 1083, "f158", 294.11, ["r0108303005001004001_0001", "r0108303005001004001_0002",
                                         "r0108303005001004001_0003", "r0108303005001004002_0001"]),
]
DETS = [1, 3, 5, 7, 9, 11, 13, 15, 17]

rows = []
for cell, tclass, prog, filt, texp, exps in CELLS:
    for exp in exps:
        for d in DETS:
            rows.append((cell, tclass, prog, filt, texp, exp, d))

print("sample det-exp:", len(rows))
assert len(rows) == 216, len(rows)

keys = set()
with open("data/index/keys.tsv") as fh:
    for line in fh:
        keys.add(line.split("\t")[0].strip())
print("keys loaded:", len(keys))

missing = []
for cell, tclass, prog, filt, texp, exp, d in rows:
    k = f"roman/public/{prog}/L2/{exp}_wfi{d:02d}_{filt}_cal.asdf"
    if k not in keys:
        missing.append(k)
print("missing keys:", len(missing))
for m in missing[:20]:
    print("MISSING", m)

with open(f"{WORK}/sample.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["cell", "tclass", "prog", "filt", "texp_class", "exp", "det"])
    w.writerows(rows)
with open(f"{WORK}/inventory.txt", "w") as fh:
    fh.write(f"sample det-exp {len(rows)}\nkeys loaded {len(keys)}\nmissing {len(missing)}\n")
    for m in missing:
        fh.write("MISSING " + m + "\n")
    fh.write("cells: A G307 1020 f062 306.76s; B G307 1020 f213 306.76s; "
             "C G120 1020 f062 120.17s; D G120 1020 f213 120.17s; "
             "E G294 1083 f062 294.11s; F G294 1083 f158 294.11s\n")
    fh.write("detectors odd 1,3,5,7,9,11,13,15,17; det-exp 216; cells 6; units 54\n")
    fh.write("pilots: A r0102001002001001001_0001 wfi01 f062; "
             "C r0102005048001001001_0001 wfi01 f062; "
             "E r0108303005001002001_0001 wfi01 f062\n")
if missing:
    raise SystemExit(f"FAIL: {len(missing)} missing L2 keys")
print("INVENTORY_OK")
