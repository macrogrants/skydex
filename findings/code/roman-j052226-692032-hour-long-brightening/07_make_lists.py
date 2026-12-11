#!/usr/bin/env python
"""Build the input lists for vetting (07_vet.py) and catalogue cross-match (08_crossmatch.py)
from the outputs of 04_select.py and 06_variables.py.

  vet_list_cand.csv        union of real-sample survivors of the refined, E and EnoC11 selections
  vet_list_dipcontrol.csv  3 inverted-sample survivors (dips) that coincide with known OGLE eclipsing
                           binaries: positive control of the pixel-level method (run with --sign -1)
  vet_list_bycatch.csv     flare-like real events (by-catch), strongest 6
  xmatch_input.csv         candidates + vetted by-catch (name, ra, dec)
"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
RES = os.path.join(WORK, "results")

fr = []
for nm in ("refined", "E", "EnoC11"):
    p = os.path.join(RES, f"survivors_{nm}_real.csv")
    if os.path.exists(p):
        d = pd.read_csv(p); d["selection"] = nm; fr.append(d)
c = pd.concat(fr, ignore_index=True) if fr else pd.DataFrame()
if len(c):
    sel = c.groupby(["det", "date", "sid"]).selection.apply(lambda s: "+".join(s)).rename("selections").reset_index()
    c = c.drop_duplicates(["det", "date", "sid"]).drop(columns=["selection"]).merge(sel, on=["det", "date", "sid"])
c.to_csv(os.path.join(RES, "vet_list_cand.csv"), index=False)
print("candidates to vet:", len(c))

rows = []
if len(c):
    for i, r in c.iterrows():
        rows.append(dict(name=f"cand_{r.det}_d{'AB'[int(r.date)]}_{int(r.sid)}", ra=r.ra, dec=r.dec))
p = os.path.join(RES, "bycatch_eclipses.csv")
if os.path.exists(p):
    e = pd.read_csv(p)
    k = e[e.cls.eq("ecl") & (e.date == 1)].sort_values("dchi2", ascending=False).head(3)
    inv = pd.read_csv(os.path.join(RES, "survivors_E_inv.csv"))
    k = inv.merge(k[["det", "date", "sid"]], on=["det", "date", "sid"])
    k.to_csv(os.path.join(RES, "vet_list_dipcontrol.csv"), index=False)
    for i, r in k.iterrows(): rows.append(dict(name=f"dipcontrol_{r.det}_d{'AB'[int(r.date)]}_{int(r.sid)}", ra=r.ra, dec=r.dec))
p = os.path.join(RES, "bycatch_flares.csv")
if os.path.exists(p):
    f = pd.read_csv(p).sort_values("dchi2", ascending=False).head(6)
    ev = pd.read_parquet(os.path.join(RES, "evaluated_real.parquet"))
    k = ev.merge(f[["det", "date", "sid"]], on=["det", "date", "sid"])
    k.to_csv(os.path.join(RES, "vet_list_bycatch.csv"), index=False)
    for i, r in k.iterrows(): rows.append(dict(name=f"flare_{r.det}_d{'AB'[int(r.date)]}_{int(r.sid)}", ra=r.ra, dec=r.dec))
pd.DataFrame(rows, columns=["name", "ra", "dec"]).to_csv(os.path.join(RES, "xmatch_input.csv"), index=False)
print("cross-match list:", len(rows))
