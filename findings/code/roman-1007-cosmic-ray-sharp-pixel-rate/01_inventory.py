#!/usr/bin/env python3
"""Inventory ONLY for muse_1007cosmic: list public 1007 L2 _cal keys,
assign visits to pointings by clustering visit-index centres, apply the
frozen selection (RULES.md). No L2 pixel content is read."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv
import json
import sys
from collections import Counter, defaultdict

sys.path.insert(0, "code")
from s3util import ls  # noqa: E402

WORK = "work/muse_1007cosmic"
os.makedirs(WORK, exist_ok=True)
_, keys = ls("roman/public/1007/L2/")
rows = []
for k, m, s in keys:
    if not k.endswith("_cal.asdf"):
        continue
    base = os.path.basename(k)[:-len("_cal.asdf")]
    # base = <exp>_wfi<det>_<filt>
    expdet, filt = base.rsplit("_", 1)
    exp, detstr = expdet.rsplit("_wfi", 1)
    rows.append(dict(key=k, exp=exp, det=int(detstr), filt=filt.lower(), size=s, modified=m))
print(f"L2 cal keys: {len(rows)}", flush=True)

exps = sorted({r["exp"] for r in rows})
print(f"exposures: {len(exps)}", flush=True)
by_filt = Counter()
exp_filt = {}
for r in rows:
    exp_filt[r["exp"]] = r["filt"]
for e, f in exp_filt.items():
    by_filt[f] += 1
print("exposures per filter:", dict(by_filt), flush=True)

# Visit centres from the release visit index (first row per visit).
centres = {}
with open("work/transients/followup/CT1_third_roman_visits.csv") as fh:
    for rec in csv.DictReader(fh):
        if rec["prog"] == "1007" and rec["visit"] not in centres:
            centres[rec["visit"]] = (float(rec["ra_ref"]), float(rec["dec_ref"]), rec["filt"].lower(), float(rec["exptime"]))
print(f"1007 visits in visit index: {len(centres)}", flush=True)

visits = sorted({e.rsplit("_", 1)[0] for e in exps})
print(f"visits from keys: {len(visits)}", flush=True)
missing = [v for v in visits if v not in centres]
print(f"visits missing from visit index: {len(missing)}", flush=True)

# Greedy clustering of visit centres: new pointing if >0.01 deg from all centroids.
order = sorted(visits, key=lambda v: centres[v][:2])
centroids = []  # list of [ra, dec, [visits]]
visit_pointing = {}
for v in order:
    ra, dec = centres[v][:2]
    best, bd = None, 1e9
    for i, c in enumerate(centroids):
        d = ((ra - c[0]) ** 2 + (dec - c[1]) ** 2) ** 0.5
        if d < bd:
            best, bd = i, d
    if best is None or bd > 0.01:
        centroids.append([ra, dec, [v]])
        visit_pointing[v] = len(centroids) - 1
    else:
        centroids[best][2].append(v)
        visit_pointing[v] = best
        # update centroid (mean)
        vs = centroids[best][2]
        centroids[best][0] = sum(centres[x][0] for x in vs) / len(vs)
        centroids[best][1] = sum(centres[x][1] for x in vs) / len(vs)
print(f"pointings clustered: {len(centroids)}", flush=True)

# Order pointings by centroid (ra, dec); remap ids 0..n-1.
perm = sorted(range(len(centroids)), key=lambda i: (centroids[i][0], centroids[i][1]))
remap = {old: new for new, old in enumerate(perm)}
pointings = []
for old in perm:
    c = centroids[old]
    pointings.append(dict(pointing=remap[old], ra=c[0], dec=c[1], nvisits=len(c[2]),
                            visits=sorted(c[2])))
visit_pointing = {v: remap[p] for v, p in visit_pointing.items()}
for p in pointings:
    print(f"pointing {p['pointing']:02d} ra={p['ra']:.5f} dec={p['dec']:.5f} visits={p['nvisits']}", flush=True)

# Per (pointing, filter): visits and their exposures/repeats.
pf = defaultdict(list)
for v in visits:
    f = exp_filt[v + "_0001"] if (v + "_0001") in exp_filt else None
    pf[(visit_pointing[v], f)].append(v)
for k in sorted(pf):
    exps_in = []
    for v in sorted(pf[k]):
        exps_in += sorted(e for e in exps if e.startswith(v + "_"))
    print(f"pointing {k[0]:02d} filt {k[1]} visits={len(pf[k])} exposures={len(exps_in)} "
          f"repeats={[e.rsplit('_',1)[1] for e in exps_in]}", flush=True)

# Frozen selection (RULES.md): pointings 0 and 16 (sorted), filters f062/f146,
# detectors odd 1..17, repeats _0001.._0004.
SEL_P = [0, 16]
SEL_F = ["f062", "f146"]
SEL_D = [1, 3, 5, 7, 9, 11, 13, 15, 17]
sel = []
for p in SEL_P:
    for f in SEL_F:
        vs = pf.get((p, f), [])
        exps_in = []
        for v in sorted(vs):
            exps_in += sorted(e for e in exps if e.startswith(v + "_"))
        reps = [e.rsplit("_", 1)[1] for e in exps_in]
        sel += [(p, f, e) for e in exps_in]
        print(f"SELECTED pointing {p:02d} {f}: visits={vs} repeats={reps}", flush=True)
assert len(pointings) == 17, f"expected 17 pointings, got {len(pointings)}"
assert all(len([1 for (p, f, e) in sel if p == pp and f == ff]) == 4
           for pp in SEL_P for ff in SEL_F), "selected cell repeat count != 4; see RULES amendment rule"
pilot = sel[0][2]  # pointing 0, f062, _0001 (sorted order above)
print(f"pilot frame: pointing {sel[0][0]} {sel[0][1]} {pilot} wfi01", flush=True)

lines = [f"L2 cal keys {len(rows)}; exposures {len(exps)}; filters {dict(by_filt)}",
         f"visits {len(visits)}; pointings clustered {len(pointings)}"]
for p in pointings:
    lines.append(f"pointing {p['pointing']:02d} ra={p['ra']:.6f} dec={p['dec']:.6f} visits={p['nvisits']}")
lines.append("selected (pointings 0 and 16 sorted by centroid, f062/f146, _0001.._0004):")
for p, f, e in sel:
    lines.append(f" {p} {f} {e}")
lines.append(f"pilot {pilot} wfi01; detectors {[f'wfi{d:02d}' for d in SEL_D]}")
lines.append(f"detector-exposures {len(sel) * len(SEL_D)}")
with open(f"{WORK}/inventory.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
with open(f"{WORK}/selected_exposures.txt", "w") as fh:
    for p, f, e in sel:
        fh.write(f"{p} {f} {e}\n")
    fh.write(f"pilot {pilot}\n")
with open(f"{WORK}/l2_keys.json", "w") as fh:
    json.dump(dict(rows=rows, sel=sel, pilot=pilot, pointings=pointings,
                   visit_pointing=visit_pointing), fh)
print("INVENTORY_DONE", flush=True)
