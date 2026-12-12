"""Merge both passes (cc_flags '00..' = pass 1, empty cc_flags = pass 2) and apply the Gaia veto.
Pass 1 was reduced earlier and its per-box files deleted: its tables are read from res/*_pass1.csv.
Writes res/stage3.csv (Gaia-free), res/stage3_gaia.csv, res/stage_counts.json, res/box_counts.csv
Usage: 02_stage.py raw_nullcc res boxes.txt"""
import sys, os, csv, glob, json
raw = sys.argv[1]; res = sys.argv[2]
boxes = {l.split()[0]: l.split() for l in open(sys.argv[3]) if not l.startswith("#")}
rd = lambda f: list(csv.DictReader(open(os.path.join(res, f))))
keep = {}; gaia = []; bc = []; tot = {}
for r in rd("stage3_pass1.csv"): r["cc_pass"] = "pass1"; keep[r["source_name"]] = r
for r in rd("stage3_gaia_pass1.csv"): r["cc_pass"] = "pass1"; gaia.append(r)
t = tot.setdefault("pass1", {})
for c in rd("box_counts_pass1.csv"):
    c["pass"] = "pass1"; bc.append(c)
    for k in ("cw_server", "s1", "vhs_any", "vhs_point_J", "vhs_colour", "vhs_pos", "gaia", "s3"): t[k] = t.get(k, 0) + int(c[k])
t["boxes"] = len(bc); t["area_b15_deg2"] = round(sum(float(boxes[c["box"]][6]) for c in bc), 1)
t = tot.setdefault("pass2", {}); nb = 0; area = 0.0
for f in sorted(glob.glob(os.path.join(raw, "b_*.json"))):
    c = json.load(open(f)); nb += 1; area += float(boxes[c["box"]][6]); c["pass"] = "pass2"; bc.append(c)
    for k, v in c.items():
        if isinstance(v, int): t[k] = t.get(k, 0) + v
    for r in csv.DictReader(open(f[:-5] + ".csv")):
        r["cc_pass"] = "pass2"
        if r["gaia_n"] != "0": gaia.append(r)
        elif r["source_name"] not in keep: keep[r["source_name"]] = r
t["boxes"] = nb; t["area_b15_deg2"] = round(area, 1); tot["s3_unique"] = len(keep)
for name, rows in (("stage3.csv", sorted(keep.values(), key=lambda r: r["source_name"])), ("stage3_gaia.csv", gaia), ("box_counts.csv", bc)):
    fields = []
    for r in rows:
        for k in r:
            if k not in fields: fields.append(k)
    with open(os.path.join(res, name), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, restval=""); w.writeheader(); w.writerows(rows)
json.dump(tot, open(os.path.join(res, "stage_counts.json"), "w"), indent=1); print(tot)
