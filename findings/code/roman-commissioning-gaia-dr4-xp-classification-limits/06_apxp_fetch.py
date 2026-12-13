import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import time, requests, pathlib, io
import pandas as pd
OUT=pathlib.Path("work/muse_gaia4xp")
UA={"User-Agent":"sky-gaia4xp/1.0"}
def tap(adql):
    url="https://gea.esac.esa.int/tap-server/tap/sync"
    r=requests.get(url,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=600)
    if r.status_code!=200:
        print("ERR",r.status_code,r.text[:300],flush=True); return None
    return r.text
# union of ids across real + controls (controls need classification counts)
allids=set()
for prog in [1049,1062,1084]:
    for lab in ["real","shift_ra60","shift_dec_60"]:
        f=OUT/f"matched_ids_{prog}.txt" if lab=="real" else OUT/f"matched_ids_{prog}_{lab}.txt"
        if f.exists(): allids.update([x.strip() for x in f.read_text().splitlines() if x.strip()])
allids=sorted(allids)
print("total unique ids to fetch ap_xp+ap_class:",len(allids),flush=True)
ap_cols="source_id,teff_gspphot,teff_gspphot_lower,teff_gspphot_upper,logg_gspphot,logg_gspphot_lower,logg_gspphot_upper,mh_gspphot,feh_gspphot,absmag_g_gspphot,radius_gspphot,distance_gspphot,libname_gspphot"
cl_cols="source_id,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar"
CH=200
ap_frames=[]; cl_frames=[]
for i in range(0,len(allids),CH):
    chunk=allids[i:i+CH]; idlist=",".join(chunk)
    txt=tap(f"SELECT {ap_cols} FROM gaiadr4.ap_xp WHERE source_id IN ({idlist})")
    if txt:
        try: ap_frames.append(pd.read_csv(io.StringIO(txt),dtype={"source_id":str}))
        except Exception as e: print("parse ap",e,flush=True)
    txt2=tap(f"SELECT {cl_cols} FROM gaiadr4.ap_class WHERE source_id IN ({idlist})")
    if txt2:
        try: cl_frames.append(pd.read_csv(io.StringIO(txt2),dtype={"source_id":str}))
        except Exception as e: print("parse cl",e,flush=True)
    print(f"chunk {i//CH+1}/{(len(allids)+CH-1)//CH} done",flush=True); time.sleep(0.5)
if ap_frames: pd.concat(ap_frames).to_csv(OUT/"apxp_matched.csv",index=False)
if cl_frames: pd.concat(cl_frames).to_csv(OUT/"apclass_matched.csv",index=False)
print("saved", sum(len(x) for x in ap_frames), sum(len(x) for x in cl_frames))
