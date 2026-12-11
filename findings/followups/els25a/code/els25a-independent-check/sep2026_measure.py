"""Measure the Sep 2026 frames, one file per exposure (drops _ta duplicates of the same exposure).
Usage: sep2026_measure.py RESULTS FRAMES_DIR CAT_DIR"""
import sys, json
from pathlib import Path
import pixmeasure as measure
res, fdir, cdir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
frames = json.load(open(res / "sep2026_plan.json"))
seen, use = set(), []
for f in sorted(frames, key=lambda f: "_ta" in f["image"]):
    core = "_".join(f["image"].split("_")[:4])
    if core in seen or not (fdir / f["image"]).exists():
        continue
    seen.add(core); use.append(f)
groups = {}
for f in use:
    groups.setdefault((int(f["mjd"] - 0.5), f["filt"]), []).append(f)
out = []
for (night, filt), fr in sorted(groups.items()):
    g = dict(night=night, filt=filt, n=len(fr), frames=fr, pred_sd_arcsec=float(max(x["sd"] for x in fr)))
    row, st = measure.measure_group(g, fdir, cdir, expected_mag={"r": 23.7, "z": 23.1, "i": 23.5, "g": 24.3}.get(filt))
    row["images"] = [x["image"] for x in fr]
    out.append(row)
    print(night, filt, row["images"], row.get("verdict"), "T", row.get("T"), "p", row.get("p"), "offset", row.get("peak_offset_arcsec"),
          "R", row.get("R_arcsec"), "depth5", row.get("mag_5sigma_point"), "mag", row.get("mag_measured"), "power", row.get("has_power"))
json.dump(out, open(res / "sep2026_measure.json", "w"), indent=1, default=str)
