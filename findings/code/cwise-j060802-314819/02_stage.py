"""Concatenate per-box results of both passes (cc_flags '00..' and empty cc_flags); apply the Gaia veto.
Writes res/stage3.csv (Gaia-free), res/stage3_gaia.csv, res/stage_counts.json, res/box_counts.csv
Usage: 02_stage.py rawdir1,rawdir2 res boxes.txt"""
import sys, os, csv, glob, json
raws = sys.argv[1].split(","); res = sys.argv[2]; os.makedirs(res, exist_ok=True)
boxes = {l.split()[0]: l.split() for l in open(sys.argv[3]) if not l.startswith("#")}
tot = {}; keep = {}; gaia = []; bc = []
for raw in raws:
    tag = os.path.basename(raw.rstrip("/")); t = tot.setdefault(tag, {}); nb = 0; area = 0.0
    for f in sorted(glob.glob(os.path.join(raw, "b_*.json"))):
        c = json.load(open(f)); nb += 1; area += float(boxes[c["box"]][6]); c["pass"] = tag; bc.append(c)
        for k, v in c.items():
            if isinstance(v, int): t[k] = t.get(k, 0) + v
        for r in csv.DictReader(open(f[:-5] + ".csv")):
            r["cc_pass"] = tag
            if r["gaia_n"] != "0": gaia.append(r)
            else: keep[r["source_name"]] = r
    t["boxes"] = nb; t["area_b15_deg2"] = round(area, 1)
tot["s3_unique"] = len(keep)
for name, rows in (("stage3.csv", sorted(keep.values(), key=lambda r: r["source_name"])), ("stage3_gaia.csv", gaia), ("box_counts.csv", bc)):
    if rows:
        with open(os.path.join(res, name), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
json.dump(tot, open(os.path.join(res, "stage_counts.json"), "w"), indent=1); print(tot)
