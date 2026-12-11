#!/usr/bin/env python
"""Follow-up step 16 (task 2, inputs): public reference data for the SED fits, fetched read-only.

  * SpeX-prism spectral standards M0-T9 (dwarf, d/sd, sd, esd) from the public SPLAT repository
    (github.com/aburgasser/splat; Burgasser & the SPLAT Development Team 2017)
  * Roman WFI and 2MASS filter transmission curves from the SVO Filter Profile Service
  * E. Mamajek's dwarf colour / absolute magnitude table (M_J, M_Ks per spectral type)
Outputs: work/lmc/followup/templates/
"""
import os, re, sys, io, requests, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import WORK
D = os.path.join(WORK, "followup", "templates") + "/"; os.makedirs(D, exist_ok=True)
H = {"User-Agent": "python-requests"}; RAW = "https://raw.githubusercontent.com/aburgasser/splat/master/src/splat/"


def get(url, out, timeout=120):
    if os.path.exists(out) and os.path.getsize(out) > 0: return True
    r = requests.get(url, headers=H, timeout=timeout)
    if r.status_code != 200: print("FAILED", r.status_code, url); return False
    open(out, "wb").write(r.content); return True


get(RAW + "initialize.py", D + "initialize.py"); get(RAW + "db/spectral_data.csv", D + "spectral_data.csv")
src = open(D + "initialize.py").read(); keys = {}
for nm in ("STDS_DWARF_SPEX_KEYS", "STDS_DSD_SPEX_KEYS", "STDS_SD_SPEX_KEYS", "STDS_ESD_SPEX_KEYS"):
    m = re.search(nm + r"\s*=\s*\{(.*?)\n\s*\}", src, re.S)
    for line in m.group(1).split("\n"):
        if line.strip().startswith("#"): continue
        q = re.search(r"'([^']+)':\s*(\d+)", line.split("#")[0])
        if q: keys[q.group(1)] = int(q.group(2))
S = pd.read_csv(D + "spectral_data.csv", encoding="utf-8-sig").set_index("DATA_KEY"); rows = []
for spt, k in keys.items():
    if k not in S.index: print("no data key", spt, k); continue
    f = S.loc[k, "DATA_FILE"]; ok = os.path.exists(D + f) or os.path.exists(D + f + ".gz")
    for ext in (".gz", ""):
        if ok: break
        ok = get(RAW + "resources/Spectra/Public/SPEX-PRISM/" + f + ext, D + f + ext)
    rows.append((spt, k, f, ok))
pd.DataFrame(rows, columns=["spt", "data_key", "file", "fetched"]).to_csv(D + "standards.csv", index=False)
print(len(rows), "standards,", sum(r[3] for r in rows), "fetched")
for fid in ["Roman/WFI.F062", "Roman/WFI.F087", "Roman/WFI.F106", "Roman/WFI.F129", "Roman/WFI.F146", "Roman/WFI.F158", "Roman/WFI.F184", "Roman/WFI.F213",
            "2MASS/2MASS.J", "2MASS/2MASS.H", "2MASS/2MASS.Ks"]:
    out = D + "filter_" + fid.replace("/", "_") + ".dat"
    if not get("http://svo2.cab.inta-csic.es/theory/fps/getdata.php?format=ascii&id=" + fid, out): continue
    print(fid, sum(1 for _ in open(out)), "lines")
get("https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt", D + "mamajek.txt")
print("mamajek", os.path.getsize(D + "mamajek.txt"))
