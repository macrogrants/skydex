import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Assemble final tables: A3 passers, known matches, pixel classes, environment diagnostics.
import glob, json, numpy as np, pandas as pd
A = pd.read_csv("work/muse_compactgal/results/candidates_A3.csv", dtype={"prog": str})
P = A[A.A3_pass == True].copy()
P.to_csv("work/muse_compactgal/results/candidates_A3pass.csv", index=False)
print("A3 passers", len(P), P.groupby("prog").size().to_dict() if len(P) else {})
summ = {}
v2 = json.load(open("work/muse_compactgal/results/selection_summary_v2.json"))
env = json.load(open("work/muse_compactgal/results/env_summary.json")) if os.path.exists("work/muse_compactgal/results/env_summary.json") else {}
a3 = json.load(open("work/muse_compactgal/results/A3_summary.json")) if os.path.exists("work/muse_compactgal/results/A3_summary.json") else {}
for prog in ["1062", "1084", "1049", "1061"]:
    s = {}
    if prog in v2: s["v2"] = {k: v2[prog][k] for k in ["n_master", "n_Q", "n_Q_colour", "K1", "K2", "K3_starbox", "n_candidates"] if k in v2[prog]}
    if prog in env: s["A2_env"] = env[prog]
    if prog in a3: s["A3"] = a3[prog]
    if len(P): s["n_A3pass"] = int((P.prog == prog).sum())
    summ[prog] = s
json.dump(summ, open("work/muse_compactgal/results/final_summary.json", "w"), indent=1, default=float)
# merge pixel + known if present
pix = []
for f in sorted(glob.glob("work/muse_compactgal/results/pixel_*.csv")):
    pix.append(pd.read_csv(f))
if pix:
    X = pd.concat(pix, ignore_index=True)
    X.to_csv("work/muse_compactgal/results/pixel_all.csv", index=False)
    print("pixel classes:", X.pixel_class.value_counts().to_dict())
    cand = X[X.pixel_class == "compact-galaxy candidate"]
    print("pixel compact-galaxy candidates:", len(cand))
    if len(cand): print(cand.groupby("prog").size().to_dict())
print(json.dumps(summ, indent=1, default=float)[:4000])
