#!/usr/bin/env python3
"""Verify frozen 1061 sample keys exist in data/index/keys.tsv; write sample.csv.
Sample = muse_1061cosmic frozen mid-block pairs (RULES.md). No L2 pixel data here."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv

WORK = "work/muse_1061tracks"
os.makedirs(WORK, exist_ok=True)

EXP1061 = [
    ("f062", "r0106101001001004001_0018", "2026-10-26"),
    ("f062", "r0106101001001004001_0019", "2026-10-26"),
    ("f106", "r0106101001001005001_0009", "2026-10-27"),
    ("f106", "r0106101001001005001_0010", "2026-10-27"),
    ("f146", "r0106101001001007001_0009", "2026-10-27"),
    ("f146", "r0106101001001007001_0010", "2026-10-27"),
    ("f158", "r0106101001001006001_0009", "2026-10-27"),
    ("f158", "r0106101001001006001_0010", "2026-10-27"),
    ("f213", "r0106101001001003001_0009", "2026-10-26"),
    ("f213", "r0106101001001003001_0010", "2026-10-26"),
]
rows = []
for filt, exp, date in EXP1061:
    for d in range(1, 19):
        rows.append((1061, filt, date, exp, d))
print("sample det-exp:", len(rows))
assert len(rows) == 180, len(rows)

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
    fh.write("by filter: f062=36 f106=36 f146=36 f158=36 f213=36 (2 exp x 18 det each)\n")
    fh.write("pilot (excluded): f213 r0106101001001003001_0001 wfi01\n")
if missing:
    raise SystemExit(f"FAIL: {len(missing)} missing L2 keys")
print("INVENTORY_OK")
