"""Nearest-row match of the host against journal machine-readable tables (AAS MRT) that are not on VizieR:
Bhukta et al. 2024, ApJS 273, 30 (doi:10.3847/1538-4365/ad5184) and Manik et al. 2025, ApJS 281, 34 (doi:10.3847/1538-4365/ae0b52).
Tables without coordinates are scanned for a J1115+20 name instead. Usage: python -I 09c_mrt_match.py out.csv file1 file2 ..."""
import sys, csv, re, numpy as np
from astropy.io import ascii
from astropy.coordinates import SkyCoord
import astropy.units as u
HOST = SkyCoord(168.77462075*u.deg, 20.81253642*u.deg)   # parent finding
rows = []
for fn in sys.argv[2:]:
    r = dict(file=fn.split("/")[-2] + "/" + fn.split("/")[-1])
    try:
        t = ascii.read(fn, format="mrt"); r["n_rows"] = len(t); cn = t.colnames; r["title"] = " ".join(l.strip() for l in open(fn).readlines()[3:4])[:90]
        c = None
        if "RAdeg" in cn and "DEdeg" in cn: c = SkyCoord(np.array(t["RAdeg"], float)*u.deg, np.array(t["DEdeg"], float)*u.deg)
        elif "RAh" in cn and "DEd" in cn:
            sign = np.array([-1.0 if str(x).strip() == "-" else 1.0 for x in t["DE-"]]) if "DE-" in cn else 1.0
            ra = 15*(np.array(t["RAh"], float) + np.array(t["RAm"], float)/60 + (np.array(t["RAs"], float) if "RAs" in cn else 0)/3600)
            de = sign*(np.array(t["DEd"], float) + np.array(t["DEm"], float)/60 + (np.array(t["DEs"], float) if "DEs" in cn else 0)/3600)
            c = SkyCoord(ra*u.deg, de*u.deg)
        r["has_position"] = c is not None
        if c is not None:
            s = c.separation(HOST).arcmin; j = int(np.argmin(s)); r["nearest_host_arcmin"] = round(float(s[j]), 2); r["nearest_row"] = " | ".join(str(t[j][x]) for x in cn[:7])[:150]
            r["self_check_rows_within_5arcmin_of_row1"] = int((c.separation(c[0]).arcmin < 5).sum())
        hits = [str(x) for k in cn if t[k].dtype.kind in "US" for x in t[k] if re.search(r"J1115\+20|J111505|1115\+204", str(x))]
        r["name_hits_J1115+20"] = len(hits); r["status"] = "OK"
    except Exception as e:
        r["status"] = "FAIL"; r["note"] = repr(e)[:200]
    rows.append(r); print(r)
keys = ["file", "title", "status", "n_rows", "has_position", "nearest_host_arcmin", "nearest_row", "self_check_rows_within_5arcmin_of_row1", "name_hits_J1115+20", "note"]
with open(sys.argv[1], "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); [w.writerow({k: r.get(k, "") for k in keys}) for r in rows]
