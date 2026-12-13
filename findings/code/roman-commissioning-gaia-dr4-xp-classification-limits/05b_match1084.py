import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, pathlib, sys
sys.argv=["x"]
# copy match fn by reading 05 up to loop
src=pathlib.Path("code/muse_gaia4xp/05_match.py").read_text().split("for prog in")[0]
exec(src)
prog=1084
roman=pd.read_parquet(OUT/f"roman_bright_{prog}.parquet")
gaia=pd.read_csv(OUT/f"gaia_dr4_box_{prog}.csv", dtype={"source_id":str})
print(prog,len(roman),len(gaia),flush=True)
for label,(dra,ddec) in [("real",(0,0)),("shift_ra60",(60,0)),("shift_dec_60",(0,-60))]:
    hit,sep,gg=match(roman,gaia,dra,ddec)
    print(label,int(hit.sum()),flush=True)
    if label=="real":
        r=roman.copy(); r["gaia_sep"]=np.where(hit,sep,np.nan); r["gaia_source_id"]=np.where(hit,gg.source_id.values,"")
        for c in ["phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","parallax","parallax_error","pmra","pmdec","ref_epoch","teff","logg","mh"]:
            r[f"gaia_{c}"]=np.where(hit,gg[c].values,np.nan)
        r["prog"]=prog
        r.to_parquet(OUT/f"matched_real_{prog}.parquet",index=False)
        ids=sorted(set(r.loc[hit,"gaia_source_id"].astype(str))); pathlib.Path(OUT/f"matched_ids_{prog}.txt").write_text("\n".join(ids)); print("unique",len(ids))
    else:
        ids=sorted(set(gg.loc[hit,"source_id"].astype(str))); pathlib.Path(OUT/f"matched_ids_{prog}_{label}.txt").write_text("\n".join(ids)); print("unique",len(ids))
print("done")
