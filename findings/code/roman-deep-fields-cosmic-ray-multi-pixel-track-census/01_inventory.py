#!/usr/bin/env python3
"""Verify frozen sample keys exist in data/index/keys.tsv; write sample.csv.
No L2 pixel data read here (metadata/sample ids only, per RULES.md)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv

WORK = "work/muse_deepcosmictracks"
os.makedirs(WORK, exist_ok=True)

rows = []  # prog, filt, date, exp, det
# 1084 F158 (PR923 sample)
for exp, date, dets in [
    ("r0108408002001001001_0001", "2026-10-14", range(1, 10)),
    ("r0108408002001001001_0002", "2026-10-14", range(10, 19)),
    ("r0108409001001001001_0001", "2026-10-29", range(10, 19)),
    ("r0108409001001001001_0002", "2026-10-29", range(1, 10)),
]:
    for d in dets:
        rows.append((1084, "f158", date, exp, d))
# 1049 F158 (PR923 sample)
for exp, dets in [
    ("r0104903003001002001_0001", range(1, 7)),
    ("r0104903003001002001_0002", range(7, 13)),
    ("r0104903003001002001_0003", range(13, 19)),
    ("r0104903003001002001_0004", range(1, 7)),
    ("r0104903003001002002_0001", range(7, 13)),
    ("r0104903003001002002_0002", range(13, 19)),
]:
    for d in dets:
        rows.append((1049, "f158", "2026-12-08", exp, d))
# 1062 six filters: muse_edfcosmic frozen procedural selection verbatim
exp1062 = [
    ("f062", "r0106201001001001002_0001", "2026-09-29"), ("f062", "r0106201001001001002_0002", "2026-09-29"),
    ("f062", "r0106202001001001002_0001", "2026-10-11"), ("f062", "r0106202001001001002_0002", "2026-10-11"),
    ("f087", "r0106201001001007002_0001", "2026-09-29"), ("f087", "r0106201001001007002_0002", "2026-09-29"),
    ("f087", "r0106202001001007002_0001", "2026-10-11"), ("f087", "r0106202001001007002_0002", "2026-10-11"),
    ("f106", "r0106201001001002002_0001", "2026-09-29"), ("f106", "r0106201001001002002_0002", "2026-09-29"),
    ("f106", "r0106202001001002002_0001", "2026-10-11"), ("f106", "r0106202001001002002_0002", "2026-10-11"),
    ("f129", "r0106201001001003002_0001", "2026-09-29"), ("f129", "r0106201001001003002_0002", "2026-09-29"),
    ("f129", "r0106202001001003002_0001", "2026-10-11"), ("f129", "r0106202001001003002_0002", "2026-10-11"),
    ("f158", "r0106201001001005002_0001", "2026-09-29"), ("f158", "r0106201001001005002_0002", "2026-09-29"),
    ("f158", "r0106202001001005002_0001", "2026-10-11"), ("f158", "r0106202001001005002_0002", "2026-10-11"),
    ("f184", "r0106201001001006002_0001", "2026-09-29"), ("f184", "r0106201001001006002_0002", "2026-09-29"),
    ("f184", "r0106202001001006002_0001", "2026-10-11"), ("f184", "r0106202001001006002_0002", "2026-10-11"),
]
for filt, exp, date in exp1062:
    for d in range(1, 19):
        rows.append((1062, filt, date, exp, d))

print("sample det-exp:", len(rows))
assert len(rows) == 504, len(rows)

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
    fh.write("by prog: 1049=36 1084=36 1062=432\n")
if missing:
    raise SystemExit(f"FAIL: {len(missing)} missing L2 keys")
print("INVENTORY_OK")
