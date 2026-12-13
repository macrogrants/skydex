import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import pandas as pd, json
out=[]
def add(name,txt):
    out.append(f"### {name}\n{txt}\n")
add("funnel.csv",open("work/muse_metalpoorstars/funnel.csv").read())
add("select_summary.json",open("work/muse_metalpoorstars/select_summary.json").read())
add("locus.log",open("work/muse_metalpoorstars/locus.log").read())
add("gaia.log",open("work/muse_metalpoorstars/gaia.log").read())
add("gaia_canary.txt",open("work/muse_metalpoorstars/gaia_canary.txt").read())
M=pd.read_csv("work/muse_metalpoorstars/adjudicated_pixel.csv",dtype={"prog":str})
cols=["prog","ra","dec","m_f158","_tier","gaia_tier","pixel_group","gaia_G","gaia_bp_rp","gaia_MG","gaia_plx","gaia_pm_tot","c_f062","c_f087","c_f106","c_f184c","bc_point_overlap","bc_prim_overlap","skydex_bad2","pixel_pass","claimed","claim_reject","cid"]
cols=[c for c in cols if c in M.columns]
add("adjudicated_pixel.csv (78 unique pixel-checked)",M[cols].to_csv(index=False))
V=pd.read_csv("work/muse_metalpoorstars/visual_verdicts.csv",dtype={"prog":str})
add("visual_verdicts.csv",V.to_csv(index=False))
try:
    F=pd.read_csv("work/muse_metalpoorstars/final_claims.csv",dtype={"prog":str})
    add("final_claims.csv (claimed_final = automated claimed AND visual PASS)",F[cols+["claimed_final","visual"] if "visual" in F.columns else cols+["claimed_final"]].to_csv(index=False))
except Exception as e:
    add("final_claims.csv",f"not available ({e})")
try:
    add("pixel_verdicts_1062.csv (Amendment A3 rerun)",open("work/muse_metalpoorstars/pixel_verdicts_1062.csv").read())
except FileNotFoundError:
    add("pixel_verdicts_1062.csv","NOT PRESENT: 1062 Amendment-A3 rerun had not been launched when this bundle was built (load gate); first-run verdicts are in adjudicated_pixel/visual_verdicts.")
add("skydex_unique.txt (match.py, 10 arcsec, 78 queries)",open("work/muse_metalpoorstars/skydex_unique.txt").read())
G=pd.read_csv("work/muse_metalpoorstars/gaia_passers_dedupe.csv",dtype={"prog":str})
add("gaia_tier_counts.csv",G.groupby(["prog","_tier","gaia_tier"]).size().reset_index(name="n").to_csv(index=False))
add("dedupe_bluecompact_counts.csv",G.groupby("prog").agg(n=("ra","size"),bc_point_overlap=("bc_point_overlap","sum"),bc_prim_overlap=("bc_prim_overlap","sum")).reset_index().to_csv(index=False))
open("work/muse_metalpoorstars/tables_bundle.txt","w").write("\n".join(out))
print("tables_bundle bytes",sum(len(x) for x in out))
