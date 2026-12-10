#!/usr/bin/env python
"""clusters.py outdir tic [minsnr] : cluster search events in time across products/durations."""
import sys, csv, json, numpy as np
out, tic = sys.argv[1], sys.argv[2]; minsnr = float(sys.argv[3]) if len(sys.argv) > 3 else 6
S = json.load(open(f"{out}/summary_{tic}.json")); t0 = S["t0"]
for nm in ("events", "inv_events"):
    ev = [e for e in csv.DictReader(open(f"{out}/{nm}_{tic}.csv"))]
    for e in ev: e["tc"] = float(e["tc"]); e["snr"] = float(e["snr"]); e["depth_ppm"] = float(e["depth_ppm"])
    ev.sort(key=lambda e: e["tc"]); cl = []
    for e in ev:
        if cl and e["tc"] - cl[-1][-1]["tc"] < 0.35: cl[-1].append(e)
        else: cl.append([e])
    rows = []
    for c in cl:
        b = max(c, key=lambda e: e["snr"])
        fam = sorted(set(e["author"] for e in c))
        if b["snr"] >= minsnr: rows.append((b["tc"], b["snr"], b["depth_ppm"], b["dur_h"], b["sector"], fam, b["dist_edge_d"], b["is_parent_event"]))
    print(f"== {tic} {nm}: {len(cl)} clusters, {len(rows)} with snr>={minsnr}; dref {S['depth_ref_ppm']} ppm")
    if nm == "events" or "-v" in sys.argv:
        for r in rows: print("  tc %.3f dt %+9.3f snr %5.1f depth %7.0f dur %s s%s %s edge %s %s" % (r[0], r[0] - t0, r[1], r[2], r[3], r[4], ",".join(r[5]), r[6], "PARENT" if r[7] == "True" else ""))
