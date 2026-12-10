#!/usr/bin/env python
"""List and download every public TESS light-curve product at MAST for each target.
Usage: fetch.py targets.csv outdir   (generic client; no personal identifiers sent)"""
import sys, csv, os, json, time, warnings
warnings.filterwarnings("ignore")
import lightkurve as lk
from astroquery.mast import Tesscut
from astropy.coordinates import SkyCoord
import astropy.units as u
KEEP = {"SPOC", "TESS-SPOC", "QLP", "TGLC"}
tg = list(csv.DictReader(open(sys.argv[1]))); out = sys.argv[2]
os.makedirs(out, exist_ok=True)
inv = []
for t in tg:
    tic = t["tic"]; d = os.path.join(out, tic); os.makedirs(d, exist_ok=True)
    rec = {"tic": tic, "status": "ok"}
    for attempt in range(3):
        try:
            sr = lk.search_lightcurve(f"TIC {tic}")
            break
        except Exception as e:
            rec["status"] = f"search failed: {e}"; sr = None; time.sleep(10)
    try:
        sc = Tesscut.get_sectors(coordinates=SkyCoord(float(t["ra"]), float(t["dec"]), unit="deg"))
        rec["tesscut_sectors"] = sorted(int(s) for s in sc["sector"])
    except Exception as e:
        rec["tesscut_sectors"] = None; rec["tesscut_err"] = str(e)
    rows = []
    if sr is not None:
        tb = sr.table
        for i in range(len(tb)):
            if str(tb["target_name"][i]).lstrip("0") != tic: continue
            a = str(tb["author"][i]); 
            row = dict(author=a, sector=int(tb["sequence_number"][i]), exptime=float(tb["exptime"][i]), file=None)
            if a in KEEP:
                try:
                    lc = sr[i].download(download_dir=d, quality_bitmask="none")
                    row["file"] = lc.meta.get("FILENAME") or getattr(lc, "filename", None)
                except Exception as e:
                    row["err"] = str(e)[:200]
            rows.append(row)
    rec["products"] = rows
    inv.append(rec)
    print(tic, len(rows), "products; tesscut:", rec["tesscut_sectors"], flush=True)
    json.dump(inv, open(os.path.join(out, "inventory.json"), "w"), indent=1)
