"""Job list for positive controls that are not in the parent table (known pair / dual members inside the footprints,
more than 0.5 arcsec from every parent). Same exposure rule as 04_targets.py. Output: work/qsopair/jobs_known.csv"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import cover, pandas as pd
os.chdir(ROOT)
A_ORDER = ["F158", "F146", "F129", "F184", "F106", "F213", "F087", "F062"]; B_ORDER = ["F062", "F087", "F106", "F129"]
K = pd.read_csv(WORK + "/known/known_in_footprint.csv")
K = K[~K.src.isin(["lenscat", "simbad"]) & (K.psep > 0.5)]
C = cover.coverage(K.kid.values, K.ra.values, K.dec.values, fields=set(K.field))
C = C.rename(columns={"id": "pid"}) if "id" in C else C
C["date"] = C.start.str[:10]
jobs = []
for pid, g in C.groupby("pid"):
    have = set(g.filt)
    fa = next((x for x in A_ORDER if x in have), None); fb = next((x for x in B_ORDER if x in have and x != fa), None)
    for role, ff in (("A", fa), ("B", fb)):
        if ff is None: continue
        gg = g[g.filt == ff]; pick = []
        for dte in gg.groupby("date").size().sort_values(ascending=False, kind="stable").index:
            pick += list(gg[gg.date == dte].sort_values("edge", ascending=False).index[:2])
            if len(pick) >= 4: break
        j = gg.loc[pick[:4]].copy(); j["role"] = role; jobs.append(j)
J = pd.concat(jobs, ignore_index=True).merge(K[["kid", "ra", "dec"]].rename(columns={"kid": "pid"}), on="pid")
J["rid"] = 1.0; J["tier"] = "K"
J.to_csv(WORK + "/jobs_known.csv", index=False)
print(J.groupby(["pid", "role", "filt"]).size().to_string())
