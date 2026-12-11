# Supplementary truth list for the 100-150 pc recovery test: dal Ponte et al. 2020 (MNRAS 499, 5302; VizieR
# J/MNRAS/499/5302/table1, CfA mirror), ultracool dwarfs in wide binaries. Companion (B) positions are used.
# Appended to the Rothermich+2024 / Deacon+2014 list from 04_truth.py -> raw/truth_ext.csv
import numpy as np
from astropy.table import Table, vstack
txt = open("raw/known/J_MNRAS_499_5302.tsv").read()
lines = [l for l in txt.split("\n") if l and not l.startswith("#")]
hdr = lines[0].split("\t"); rows = []
for l in lines[3:]:
    v = [x.strip() for x in l.split("\t")]
    if len(v) != len(hdr): continue
    d = dict(zip(hdr, v))
    try: rows.append(dict(ref="dalPonte+2020", name="dP20 " + d["ID"], ra=float(d["RABdeg"]), dec=float(d["DEBdeg"]), spt=d["SpTypeB"], sep=float(d["Dtheta"]), host="dist_A=" + d["DistA"], epoch=2005.0))
    except ValueError: pass
t0 = Table.read("raw/truth.csv"); t0["host"] = t0["host"].astype(str); t1 = Table(rows=rows)
T = vstack([t0, t1]); T.write("raw/truth_ext.csv", overwrite=True); print("base", len(t0), "dal Ponte", len(t1), "total", len(T))
