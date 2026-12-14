#!/usr/bin/env python3
"""Inventory ONLY for muse_edfcosmic: list public 1062 L2 _cal keys, read _wcs
headers (wfi01) for every imaging exposure to get UTC start date, apply frozen
selection (RULES.md: per (filter,date), repeat pairs by id prefix, take pair
index len//2-1). No SCI pixel counted."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, json, sys
from collections import Counter, defaultdict
sys.path.insert(0, "code")
from s3util import get, ls
import asdf

WORK = "work/muse_edfcosmic"
os.makedirs(WORK, exist_ok=True)
IMAGING = ["f062", "f087", "f106", "f129", "f158", "f184"]
_, keys = ls("roman/public/1062/L2/")
rows = []
for k, m, s in keys:
    if not k.endswith("_cal.asdf"):
        continue
    base = os.path.basename(k)[:-len("_cal.asdf")]
    parts = base.rsplit("_", 2)
    if len(parts) != 3:
        print("UNPARSED", k, flush=True); continue
    exp, det, filt = parts
    rows.append(dict(key=k, exp=exp, det=det, filt=filt.lower(), size=s, modified=m))
print(f"L2 cal keys: {len(rows)}", flush=True)
byfilt = Counter(r["filt"] for r in rows)
print("keys per filt token:", dict(sorted(byfilt.items())), flush=True)
exps_by_filt = {f: sorted({r["exp"] for r in rows if r["filt"] == f}) for f in IMAGING}

def wcs_meta(exp, filt):
    key = f"roman/public/1062/L2/{exp}_wfi01_{filt}_wcs.asdf"
    dest = f"{WORK}/cal/{exp}_wfi01_{filt}_wcs.asdf"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    get(key, dest)
    with asdf.open(dest) as af:
        m = af["roman"]["meta"]
        return dict(exp=exp, filt=filt, start=str(m["exposure"]["start_time"]),
                    exptime=float(m["exposure"]["effective_exposure_time"]),
                    optical_element=str(m["instrument"]["optical_element"]),
                    target_ra=float(m["pointing"]["target_ra"]),
                    target_dec=float(m["pointing"]["target_dec"]))

meta_all = {}
for f in IMAGING:
    for e in exps_by_filt[f]:
        mm = wcs_meta(e, f); meta_all[e] = mm
        print("META", mm, flush=True)

groups = defaultdict(list)
for e, mm in meta_all.items():
    groups[(mm["filt"], mm["start"][:10])].append(e)

sel = []  # (filt, exp, date)
sel_meta = []
group_info = []
for (f, date) in sorted(groups):
    exps = sorted(groups[(f, date)])
    pairs = {}
    for e in exps:
        pairs.setdefault(e.rsplit("_", 1)[0], []).append(e)
    pair_list = [sorted(pairs[k]) for k in sorted(pairs)]
    assert all(len(p) == 2 for p in pair_list), (f, date, pair_list)
    idx = len(pair_list)//2 - 1
    picked = pair_list[idx]
    group_info.append(f"{f} {date}: n={len(exps)} pairs={len(pair_list)} picked_pair_index={idx} {picked}")
    print(group_info[-1], flush=True)
    for e in picked:
        sel.append((f, e, date)); sel_meta.append(meta_all[e])

assert len(sel) == 24, sel
pilot_exp = sorted(groups[("f062", "2026-09-29")])[0]
pilot_meta = meta_all[pilot_exp]
print(f"pilot (excluded): f062 {pilot_exp} wfi01 {pilot_meta}", flush=True)

with open(f"{WORK}/inventory_selected.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(sel_meta[0])); w.writeheader(); w.writerows(sel_meta)

lines = [f"L2 cal keys {len(rows)}; keys per filt token {dict(sorted(byfilt.items()))}",
         "imaging filters in scope: f062 f087 f106 f129 f158 f184 (other tokens excluded by RULES)",
         "groups and frozen selection (per filter,date: repeat pair index len//2-1):"]
lines += group_info
lines.append("selected (24 exposures):")
for f, e, d in sel:
    lines.append(f" {f} {e} {d}")
lines.append(f"pilot excluded: f062 {pilot_exp} wfi01")
for r in sel_meta:
    lines.append(f"meta {r['filt']} {r['exp']} start={r['start']} exptime={r['exptime']:.5f} "
                 f"optical={r['optical_element']} target=({r['target_ra']:.5f},{r['target_dec']:.5f})")
lines.append(f"pilot meta f062 {pilot_meta['exp']} start={pilot_meta['start']} exptime={pilot_meta['exptime']:.5f} "
             f"target=({pilot_meta['target_ra']:.5f},{pilot_meta['target_dec']:.5f})")
with open(f"{WORK}/inventory.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
with open(f"{WORK}/selected_exposures.txt", "w") as fh:
    for f, e, d in sel:
        fh.write(f"{f} {e} {d}\n")
    fh.write(f"pilot f062 {pilot_exp}\n")
with open(f"{WORK}/l2_keys.json", "w") as fh:
    json.dump(dict(rows=rows, sel=sel, pilot=pilot_exp, pilot_meta=pilot_meta, meta=sel_meta,
                   group_info=group_info), fh)
print("INVENTORY_DONE", flush=True)
