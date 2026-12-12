"""Candidate list for the vetting steps: id (Gaia DR3 source_id as text), position and proper motion at 2016.0."""
import sys, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import OUT
s = pd.read_csv(OUT + "/excess_selected.csv", dtype={"source_id": str}); s["id"] = s.source_id
s[["id", "ra", "dec", "pmra", "pmdec", "region", "cls", "phot_g_mean_mag", "w1mpro", "w3mpro", "w4mpro", "R3", "S3", "R4", "S4"]].to_csv(OUT + "/cand.csv", index=False); print(len(s), "candidates;", s.groupby(["region", "cls"]).size().to_dict())
