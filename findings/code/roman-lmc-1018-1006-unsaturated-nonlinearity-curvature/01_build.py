import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
"""Eligible source list + cut-flow. Frozen RULES 2026-12-14 (no residuals here)."""
import json
import numpy as np, pandas as pd
import pyarrow.parquet as pq

W = "work/muse_lmcnonlin"
P = pd.read_parquet("work/muse_lmcdr4new/roman_parentS.parquet")
M = pq.read_table("work/muse_lmcdr4new/match_real.parquet",
                  columns=["sid", "det", "dr4_id", "dr4_sep", "dr4_matched1"]).to_pandas()
print("parentS rows", len(P), "match rows", len(M), flush=True)
df = P.merge(M, on=["sid", "det"], how="left", validate="one_to_one")
print("merged rows", len(df), "unmatched det/sid:", int(df["dr4_id"].isna().sum()), flush=True)
nnq = np.nanpercentile(df["nn"].astype(float), [1, 25, 50, 75, 99])
print("nn quantiles [1,25,50,75,99]:", np.round(nnq, 3), flush=True)
if not (0.5 < nnq[2] < 60):
    raise SystemExit(f"STOP nn units check failed: median nn={nnq[2]} not plausible arcsec; inspect before applying nn>=3 cut")
G = pd.read_csv("work/muse_romanredorphan/gaia/gaia_DR4_LMC.csv",
                usecols=["source_id", "phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag"])
G["bp_rp"] = G["phot_bp_mean_mag"] - G["phot_rp_mean_mag"]
df = df.merge(G, left_on="dr4_id", right_on="source_id", how="left")
df = df.rename(columns={"phot_g_mean_mag": "G"})
flow = []
def step(name, mask):
    flow.append({"step": name, "n": int(np.asarray(mask).sum())}); return np.asarray(mask, dtype=bool)
n0 = len(df); flow.append({"step": "parentS+match+gaia joined", "n": int(n0)})
c1 = step("dr4_matched1", (df["dr4_matched1"] == True).to_numpy())
c2 = step("dr4_sep<=0.3as", c1 & (df["dr4_sep"] <= 0.3).to_numpy())
c3 = step("finite G and bp_rp", c2 & np.isfinite(df["G"]) & np.isfinite(df["bp_rp"]))
c4 = step("nn>=0.6 (Amendment A1)", c3 & (df["nn"].astype(float) >= 0.6).to_numpy())
if int(c4.sum()) == 0:
    raise SystemExit("STOP: eligible==0 after nn cut; see cutflow/nn quantiles")
cols = ["det", "sid", "ra", "dec", "nn", "sharp", "dr4_id", "dr4_sep", "G", "bp_rp"]
S = df.loc[c4, cols].copy().reset_index(drop=True)
S["src"] = np.arange(len(S))
S.to_parquet(f"{W}/sources.parquet", index=False)
pd.DataFrame(flow).to_csv(f"{W}/cutflow.csv", index=False)
print(pd.DataFrame(flow).to_string()); print("eligible sources:", len(S))
print("DONE 01_build")
