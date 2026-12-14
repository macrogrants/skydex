import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pathlib, pandas as pd
sys.path.insert(0,"code/muse_gaiadr4eclipticxp")
from taplib import tapdf
OUT=pathlib.Path("work/muse_gaiadr4eclipticxp"); CHD=OUT/"apxp_chunks"; CHD.mkdir(exist_ok=True)
allids=set()
for lab in ["real","shift_ra60","shift_dec_60"]:
    f=OUT/f"matched_ids_ecliptic_{lab}.txt"
    allids.update([x.strip() for x in f.read_text().splitlines() if x.strip()])
allids=sorted(allids)
print("union ids real+controls:",len(allids),flush=True)
AP="source_id,teff_gspphot,teff_gspphot_lower,teff_gspphot_upper,logg_gspphot,logg_gspphot_lower,logg_gspphot_upper,mh_gspphot,feh_gspphot,absmag_g_gspphot,radius_gspphot,distance_gspphot,libname_gspphot"
CL="source_id,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar"
def fetch(table,cols,chunk):
    df=tapdf(f"SELECT {cols} FROM gaiadr4.{table} WHERE source_id IN ({','.join(chunk)})",dtype={"source_id":str})
    if df is not None: return df
    if len(chunk)>500:
        print(f" split {table} chunk {len(chunk)} -> halves",flush=True)
        h=len(chunk)//2; return pd.concat([fetch(table,cols,chunk[:h]),fetch(table,cols,chunk[h:])],ignore_index=True)
    print(f" FAILED {table} chunk500 {chunk[0]}",flush=True); return pd.DataFrame(columns=["source_id"])
CH=1000
fails=[]
for i in range(0,len(allids),CH):
    ci=i//CH
    fap=CHD/f"apxp_chunk{ci}.csv"; fcl=CHD/f"apclass_chunk{ci}.csv"
    if not (fap.exists() and fcl.exists()):
        chunk=allids[i:i+CH]
        d1=fetch("ap_xp",AP,chunk); d1.to_csv(fap,index=False)
        d2=fetch("ap_class",CL,chunk); d2.to_csv(fcl,index=False)
        if len(d1)==0: fails.append(ci)
    print(f"chunk {ci+1}/{(len(allids)+CH-1)//CH} done",flush=True)
ap=pd.concat([pd.read_csv(f,dtype={"source_id":str}) for f in sorted(CHD.glob("apxp_chunk*.csv")) if f.stat().st_size>0],ignore_index=True)
cl=pd.concat([pd.read_csv(f,dtype={"source_id":str}) for f in sorted(CHD.glob("apclass_chunk*.csv")) if f.stat().st_size>0],ignore_index=True)
# keep only ids actually in the requested union (chunk files are exact, but guard on resume after id-set changes)
ap=ap[ap.source_id.isin(set(allids))].drop_duplicates("source_id"); cl=cl[cl.source_id.isin(set(allids))].drop_duplicates("source_id")
ap.to_csv(OUT/"apxp_matched.csv",index=False); cl.to_csv(OUT/"apclass_matched.csv",index=False)
(OUT/"apxp_fetch_fails.txt").write_text("\n".join(map(str,fails)))
print("saved apxp",len(ap),"apclass",len(cl),"of ids",len(allids),"empty-apxp chunks",fails,flush=True)
