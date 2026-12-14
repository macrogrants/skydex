import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, json
sys.path.insert(0,"code/muse_gaiadr4eclipticxp")
from classify_lib import classify, OUT
src03=pathlib.Path("code/muse_gaiadr4eclipticxp/03_match.py").read_text().split('if __name__')[0]
ns={}; exec(src03,ns); match=ns["match"]
roman_all=pd.read_parquet(OUT/"roman_bright_ecliptic.parquet")
fmap=json.load(open(OUT/"gaia_union_counts.json"))["filemap"]
gcols=["phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","parallax","parallax_error","pmra","pmdec","ref_epoch","ruwe"]
rows=[]
for label,(dra,ddec) in [("shift_ra60",(60,0)),("shift_dec_60",(0,-60))]:
    frames=[]
    for field in sorted(fmap):
        roman=roman_all[roman_all.field==field].reset_index(drop=True)
        if len(roman)==0: continue
        gaia=pd.read_csv(pathlib.Path("work/muse_gaiadr4ecliptic/gaia")/fmap[field],dtype={"source_id":str})
        ep=float(roman.epoch_year.iloc[0])
        hit,sep,gg=match(roman,gaia,ep,dra,ddec)
        r=roman.copy()
        r["gaia_sep"]=np.where(hit,sep,np.nan); r["gaia_source_id"]=np.where(hit,gg.source_id.values,"")
        for cc in gcols: r[f"gaia_{cc}"]=np.where(hit,gg[cc].values,np.nan)
        frames.append(r[r.gaia_source_id.astype(str)!=""])
    c=classify(pd.concat(frames,ignore_index=True))
    u=c.drop_duplicates("gaia_source_id")
    vc=u.xp_class.value_counts().to_dict()
    print(label,"matched_rows",len(c),"unique",len(u),vc,"claimed_unique",int(u.claimed_unusual.sum()),"hr_wd",int(u.hr_wd_candidate.sum()),flush=True)
    rows.append(dict(control=label,matched_rows=len(c),unique=len(u),WDlike=int(vc.get("WD-like",0)),giantlike=int(vc.get("giant-like",0)),subdwarflike=int(vc.get("subdwarflike",0)),dwarflike=int(vc.get("dwarf-like",0)),unclassified=int(vc.get("unclassified",0)),claimed_unusual=int(u.claimed_unusual.sum()),hr_wd=int(u.hr_wd_candidate.sum())))
pd.DataFrame(rows).to_csv(OUT/"controls_class_counts.csv",index=False)
print("done")
