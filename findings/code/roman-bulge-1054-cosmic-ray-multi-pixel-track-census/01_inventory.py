#!/usr/bin/env python3
"""Verify frozen 279 det-exp sample keys exist in data/index/keys.tsv; write
sample.csv. No L2 pixel data read here (RULES.md frozen 2026-12-14T17:12Z)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv

WORK = "work/muse_bulgetracks"
os.makedirs(WORK, exist_ok=True)

rows = []  # prog, filt, date, exp, det, grp, sf, pair_exp
A = [  # sf, exp
    (0, "r0105402002001002006_0001"), (1, "r0105402002001002005_0001"),
    (2, "r0105402002001002004_0001"), (3, "r0105402002001002003_0001"),
    (4, "r0105402002001002002_0001"), (5, "r0105402002001002001_0001"),
]
for sf, exp in A:
    bexp = exp.rsplit("_", 1)[0] + "_0003"
    for d in range(1, 19):
        rows.append((1054, "f146", "2026-09-29", exp, d, "A", sf, bexp))
    for d in range(1, 19):
        rows.append((1054, "f146", "2026-09-29", bexp, d, "B", sf, exp))
C = [  # filt, date, exp
    ("f062", "2026-10-07", "r0105403003001001004_0003"),
    ("f087", "2026-09-30", "r0105402002001005004_0001"),
    ("f106", "2026-10-12", "r0105404005001001005_0003"),
    ("f129", "2026-10-12", "r0105404006001001005_0003"),
    ("f158", "2026-10-12", "r0105404007001001005_0003"),
    ("f184", "2026-10-07", "r0105403008001001004_0003"),
    ("f213", "2026-09-30", "r0105402002001007004_0001"),
]
for filt, date, exp in C:
    for d in range(1, 18, 2):
        rows.append((1054, filt, date, exp, d, "C", 2, ""))

print("sample det-exp:", len(rows))
assert len(rows) == 279, len(rows)

keys = set()
with open("data/index/keys.tsv") as fh:
    for line in fh:
        keys.add(line.split("\t")[0].strip())
print("keys loaded:", len(keys))

missing = []
for prog, filt, date, exp, d, grp, sf, pair in rows:
    k = f"roman/public/{prog}/L2/{exp}_wfi{d:02d}_{filt}_cal.asdf"
    if k not in keys:
        missing.append(k)
print("missing keys:", len(missing))
for m in missing[:20]:
    print("MISSING", m)

with open(f"{WORK}/sample.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["prog", "filt", "date", "exp", "det", "grp", "sf", "pair_exp"])
    w.writerows(rows)
with open(f"{WORK}/inventory.txt", "w") as fh:
    fh.write(f"sample det-exp {len(rows)}\nkeys loaded {len(keys)}\nmissing {len(missing)}\n")
    for m in missing:
        fh.write("MISSING " + m + "\n")
    fh.write("A F146 108 + B F146 mates 108 + C 7 filters x 9 odd dets 63 = 279\n")
if missing:
    raise SystemExit(f"FAIL: {len(missing)} missing L2 keys")
print("INVENTORY_OK")
