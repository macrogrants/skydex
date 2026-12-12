"""Resolved or point-like?  Curve-of-growth ratio of the vetted sources against stars measured with the same code.
R = [flux(r = 0.4 arcsec) / EE(0.4)] / [flux(r = 0.2 arcsec) / EE(0.2)] from the stacked strip photometry (06_forced.py, 06b_stack.py).
Reference: unsaturated stars (F158 21.5-23.5, catalogue half-light radius on the stellar locus, not flagged extended) in the same sky cells
(work/highz/sel/stars_ref.csv, photometry tag 'stars'); their median R per program and filter is the point-source value and their robust
scatter is added to each source's error.  The error of a source's R treats the two apertures as independent (an overestimate: they are nested).
excess = weighted mean over the red filters with S/N >= 5 of (R - R_star); 'resolved' when excess / error >= 3.
usage: 18_concentration.py   -> work/highz/sel/cand_concentration.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, numpy as np, pandas as pd
EE = json.load(open("work/highz/ee_fractions.json")); RED = ["f106", "f129", "f158", "f184"]
def ratio(S): return (S.f4 / [EE[f][2] for f in S.filt]) / (S.f2 / [EE[f][1] for f in S.filt])
S = pd.read_parquet("work/highz/phot/stars_stack.parquet"); S["prog"] = S.cid.str[1:5]; S["R"] = ratio(S); S = S[(S.f2 / S.e2 > 50) & np.isfinite(S.R)]
loc = {}; rows = []
for (p, f), g in S.groupby(["prog", "filt"]):
    med = float(g.R.median()); sd = float(1.4826 * np.median(np.abs(g.R - med))); loc[(p, f)] = (med, sd)
    rows.append(dict(cid="STARS %s %s (n = %d)" % (p, f, len(g)), **{"R_" + f: round(med, 3), "eR_" + f: round(sd, 3)}))
V = pd.read_csv("work/highz/sel/vet_l2.csv", dtype={"prog": str}); V = V[V.visual != "artefact"]
for tag in ("all_1084", "all_1062"):
    A = pd.read_parquet("work/highz/phot/%s_stack.parquet" % tag); A = A[A.cid.isin(V.cid) & A.filt.isin(RED)].copy()
    A["R"] = ratio(A); A["eR"] = A.R * np.hypot(A.e4 / A.f4, A.e2 / A.f2); A = A[(A.f2 / A.e2 >= 5) & np.isfinite(A.R)]
    for cid, g in A.groupby("cid"):
        p = cid[1:5]; ref = np.array([loc[(p, f)][0] for f in g.filt]); et = np.hypot(g.eR, [loc[(p, f)][1] for f in g.filt]); w = 1 / et ** 2
        ex = float(((g.R - ref) * w).sum() / w.sum()); ee = float(1 / np.sqrt(w.sum()))
        rows.append(dict(cid=cid, **{"R_" + f: round(r, 2) for f, r in zip(g.filt, g.R)}, **{"eR_" + f: round(r, 2) for f, r in zip(g.filt, g.eR)},
                         excess=round(ex, 3), excess_err=round(ee, 3), excess_sigma=round(ex / ee, 1), resolved=bool(ex / ee >= 3)))
O = pd.DataFrame(rows); O.to_csv("work/highz/sel/cand_concentration.csv", index=False)
pd.set_option("display.width", 250); print(O.to_string(index=False))
