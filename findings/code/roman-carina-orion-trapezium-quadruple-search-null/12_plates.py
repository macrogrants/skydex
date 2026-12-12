"""Plates for the listed quartets: clean crop, annotated crop and diagnostic panel (see plates.py).

Which quartets get plates: the top two of each track where any pass; otherwise the two best-documented failing systems of
that track, with the failure written in the plate title (they are NOT presented as candidates).

Inputs : work/trapezium/plate_targets.json  (list of dicts: name, file_stem, title, source_ids[4] ordered A..D, dpc, note)
Outputs: deliverables/plates/<stem>_clean.png (native pixels), <stem>_clean_x4.png|_x6.png (enlarged), <stem>_annotated.png,
         <stem>_diagnostics.png ; work/trapezium/plates_meta.json
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/12_plates.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plates import *

targets = json.load(open(os.path.join(W, "plate_targets.json")))
cat = Cat(load_gaia())
pos = {int(s): i for i, s in enumerate(cat.sid)}
wj = json.load(open(os.path.join(DELIV, "roman_release_wcs.json")))
credit = wj["credit"]
PL = os.path.join(DELIV, "plates"); os.makedirs(PL, exist_ok=True)
meta = {}
for tg in targets:
    idx = np.array([pos[int(s)] for s in tg["source_ids"]])
    cf, T = search(cat, Q=np.array([idx]), return_table=True, keep="all")
    r = T.iloc[0]
    dpc = float(tg.get("dpc") or r.dpc)
    stem = os.path.join(PL, tg["file_stem"])
    m = crop_plates(cat, idx, stem + "_clean.png", stem + "_annotated.png", tg["title"], dpc, fov_arcsec=tg.get("fov_arcsec"), credit=credit,
                    note="WCS rms %.2f px. %s" % (wj["fit"]["rms_radial_px"], tg.get("note", "")))
    m.update(diagnostic_panel(cat, idx, stem + "_diagnostics.png", tg["title"] + "  -  Gaia DR3 astrometry and photometry; grey: other Gaia sources within 2'", dpc, kin_row=r))
    m["x_px"] = [float(v) for v in cat.xpix[idx]]; m["y_px"] = [float(v) for v in cat.ypix[idx]]
    meta[tg["file_stem"]] = m
    print(tg["file_stem"], m)
json.dump(meta, open(os.path.join(W, "plates_meta.json"), "w"), indent=1)
