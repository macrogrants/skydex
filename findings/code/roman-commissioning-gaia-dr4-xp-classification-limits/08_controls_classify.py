import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, pathlib
OUT=pathlib.Path("work/muse_gaia4xp")
# load match() from 05 and classify() from 07 without executing their loops
src05=pathlib.Path("code/muse_gaia4xp/05_match.py").read_text().split("for prog in")[0]; exec(src05)
src07=pathlib.Path("code/muse_gaia4xp/07_classify.py").read_text().split("summary=[]")[0]; exec(src07)
rows=[]
for prog in [1049,1062,1084]:
    roman=pd.read_parquet(OUT/f"roman_bright_{prog}.parquet")
    gaia=pd.read_csv(OUT/f"gaia_dr4_box_{prog}.csv", dtype={"source_id":str})
    for label,(dra,ddec) in [("shift_ra60",(60,0)),("shift_dec_60",(0,-60))]:
        hit,sep,gg=match(roman,gaia,dra,ddec)
        r=roman.copy(); r["prog"]=prog
        r["gaia_sep"]=np.where(hit,sep,np.nan); r["gaia_source_id"]=np.where(hit,gg.source_id.values,"")
        for c in ["phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","parallax","parallax_error","pmra","pmdec","ref_epoch","teff","logg","mh"]:
            r[f"gaia_{c}"]=np.where(hit,gg[c].values,np.nan)
        c=classify(r[r.gaia_source_id.astype(str)!=""])
        vc=c.xp_class.value_counts().to_dict()
        print(prog,label,"matched_rows",len(c),"unique_ids",c.gaia_source_id.nunique(),vc,"claimed_unusual",int(c.claimed_unusual.sum()),flush=True)
        rows.append(dict(prog=prog,control=label,matched_rows=len(c),unique_ids=int(c.gaia_source_id.nunique()),
                         WDlike=int(vc.get("WD-like",0)),giantlike=int(vc.get("giant-like",0)),subdwarflike=int(vc.get("subdwarf-like",0)),
                         dwarflike=int(vc.get("dwarf-like",0)),unclassified=int(vc.get("unclassified",0)),claimed_unusual=int(c.claimed_unusual.sum())))
pd.DataFrame(rows).to_csv(OUT/"controls_class_counts.csv",index=False)
print("done")
