#!/usr/bin/env python3
"""Run 08_vet.py for every member with a dim event (window = the deepest event), skipping those already vetted."""
import pandas as pd, subprocess, os, sys
E=pd.read_csv("data/member_events.csv"); E=E[E.sign=="dn"]
for sid,g in E.groupby("sid"):
    lab=f"m{sid}"
    if os.path.exists(f"vet/{lab}_vet.json"): continue
    e=g.sort_values("depth_r_max",ascending=False).iloc[0]
    with open(f"vet/{lab}.log","w") as f:
        subprocess.run([sys.executable,"scripts/08_vet.py",lab,repr(float(g.RA_ICRS.iloc[0])),repr(float(g.DE_ICRS.iloc[0])),f"{e.t0-0.5:.2f}",f"{e.t1+0.5:.2f}"],stdout=f,stderr=subprocess.STDOUT)
    print("vetted",lab,flush=True)
