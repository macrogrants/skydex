import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import pandas as pd, json
out=[]
def add(name,txt): out.append(f"### {name}\n{txt}\n")
add("funnel.csv",open("work/muse_halogiants/funnel.csv").read())
add("select_summary.json",open("work/muse_halogiants/select_summary.json").read())
add("locus.log (bright quantiles + theory)",open("work/muse_halogiants/locus.log").read())
add("locus_gaia.log (Gaia giant/subgiant/dwarf calibration, read-only boxes)",open("work/muse_halogiants/locus_gaia.log").read())
add("gaia.log",open("work/muse_halogiants/gaia.log").read())
add("gaia_diag.log (raw nearest-Gaia separations for passers)",open("work/muse_halogiants/gaia_diag.log").read())
add("gaia_canary.txt",open("work/muse_halogiants/gaia_canary.txt").read())
M=pd.read_csv("work/muse_halogiants/adjudicated_pixel.csv",dtype={"prog":str})
cols=["prog","ra","dec","m_f158","_tier","gaia_tier","tierP_eligible","pixel_group","gaia_G","gaia_bp_rp","gaia_MG","gaia_plx","gaia_plxsn","gaia_pm_tot","c_f062","c_f087","c_f106","c_f184c","metalpoor_overlap","bc_point_overlap","bc_prim_overlap","carbon_overlap","wdseq_overlap","skydex_bad2","pixel_pass","claimed","claim_reject","cid"]
cols=[c for c in cols if c in M.columns]
add("adjudicated_pixel.csv (unique pixel-checked)",M[cols].to_csv(index=False))
try:
    V=pd.read_csv("work/muse_halogiants/visual_verdicts.csv",dtype={"prog":str})
    add("visual_verdicts.csv",V.to_csv(index=False))
except Exception as e: add("visual_verdicts.csv",f"not available ({e})")
try:
    F=pd.read_csv("work/muse_halogiants/final_claims.csv",dtype={"prog":str})
    add("final_claims.csv (claimed_final = automated claimed AND visual PASS)",F.to_csv(index=False))
except Exception as e: add("final_claims.csv",f"not available ({e})")
add("skydex_pixelset.txt (match.py 10arcsec, 45 queries)",open("work/muse_halogiants/skydex_pixelset.txt").read())
try: add("skydex_unique.txt (match.py 10arcsec, unique pixel set)",open("work/muse_halogiants/skydex_unique.txt").read())
except Exception as e: add("skydex_unique.txt",f"not available ({e})")
G=pd.read_csv("work/muse_halogiants/gaia_passers_dedupe.csv",dtype={"prog":str})
add("gaia_tier_counts.csv",G.groupby(["prog","_tier","gaia_tier"]).size().reset_index(name="n").to_csv(index=False))
add("dedupe_counts.csv",G.groupby("prog").agg(n=("ra","size"),metalpoor=("metalpoor_overlap","sum"),bc_point=("bc_point_overlap","sum"),bc_prim=("bc_prim_overlap","sum"),carbon=("carbon_overlap","sum"),wdseq=("wdseq_overlap","sum")).reset_index().to_csv(index=False))
add("pixel_verdicts.csv",open("work/muse_halogiants/pixel_verdicts.csv").read())
open("work/muse_halogiants/tables_bundle.txt","w").write("\n".join(out))
print("tables_bundle bytes",sum(len(x) for x in out))
