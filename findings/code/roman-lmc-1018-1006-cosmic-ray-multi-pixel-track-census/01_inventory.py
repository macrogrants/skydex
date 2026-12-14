#!/usr/bin/env python3
"""Verify frozen LMC sample keys exist in data/index/keys.tsv; write sample.csv.
No L2 pixel data read here (RULES.md frozen before counting)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv

WORK = "work/muse_lmctracks"
os.makedirs(WORK, exist_ok=True)
rows = []  # stratum, prog, filt, date, exp, det
for exp in ["r0101801003001001002_0001", "r0101801003001001003_0001",
            "r0101801003001001004_0001", "r0101801003001001005_0001"]:
    for d in range(1, 19):
        rows.append(("A", 1018, "f146", "2026-11-17", exp, d))
for filt, exp in [("f062", "r0100601001001002001_0001"), ("f106", "r0100601001001003001_0001"),
                  ("f146", "r0100601001001007001_0001"), ("f213", "r0100601001001001001_0001")]:
    for d in range(1, 19):
        rows.append(("C", 1006, filt, "2026-11-09", exp, d))
for i in range(1, 5):
    exp = f"r010180200100100100{i}_0001"
    for d in range(1, 19):
        rows.append(("B", 1018, "f146", "2026-11-29", exp, d))
print("sample det-exp:", len(rows), flush=True)
assert len(rows) == 216, len(rows)
keys = set()
with open("data/index/keys.tsv") as fh:
    for line in fh:
        keys.add(line.split("\t")[0].strip())
print("keys loaded:", len(keys), flush=True)
missing = []
for stratum, prog, filt, date, exp, d in rows:
    k = f"roman/public/{prog}/L2/{exp}_wfi{d:02d}_{filt}_cal.asdf"
    if k not in keys:
        missing.append(k)
print("missing keys:", len(missing), flush=True)
with open(f"{WORK}/sample.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["stratum", "prog", "filt", "date", "exp", "det"])
    w.writerows(rows)
with open(f"{WORK}/inventory.txt", "w") as fh:
    fh.write(f"sample det-exp {len(rows)} (A=72 B=72 C=72)\nkeys loaded {len(keys)}\nmissing {len(missing)}\n")
    for m in missing:
        fh.write("MISSING " + m + "\n")
if missing:
    raise SystemExit(f"FAIL: {len(missing)} missing L2 keys")
print("INVENTORY_OK", flush=True)
