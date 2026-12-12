from pathlib import Path
import os
import csv,math,json
p=Path(__file__).with_name("photometry.csv")
r=[x for x in csv.DictReader(p.open()) if x["filter"]=="F150W"]
r.sort(key=lambda x:x["date_utc"])
f=[float(x["flux_uJy"])for x in r]
print(json.dumps({"dates":[x["date_utc"]for x in r],"flux_uJy":f,"ratio_2026_over_2025":f[1]/f[0],"delta_mag":-2.5*math.log10(f[1]/f[0]),"confidence_interval":None},indent=2))
