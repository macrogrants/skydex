import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pathlib, pandas as pd
sys.path.insert(0,"code/muse_gaiadr41007apclass")
from taplib import tapdf
from aplib import OUT, SIB
CHD=OUT/"apclass_chunks"; CHD.mkdir(parents=True, exist_ok=True)
allids=set()
for lab in ["real","shift_ra60","shift_dec_60"]:
    f=SIB/f"matched_ids_1007_{lab}.txt"
    allids.update([x.strip() for x in f.read_text().splitlines() if x.strip()])
allids=sorted(allids)
print("union ids real+controls (read-only sibling lists):",len(allids),flush=True)
CL="source_id,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar"
def fetch(chunk):
    # No split recursion (Amendment A2 mechanics): during AIP 504 episodes
    # split sub-chunks fail identically and multiply submits; tap() retries
    # are the retry path, and 01b_topup.py re-fetches any missing ids after.
    df=tapdf(f"SELECT {CL} FROM gaiadr4.ap_class WHERE source_id IN ({','.join(chunk)})",dtype={"source_id":str})
    return df
CH=500; failed=0
for i in range(0,len(allids),CH):
    ci=i//CH
    fcl=CHD/f"apclass_chunk{ci}.csv"
    if not fcl.exists():
        chunk=allids[i:i+CH]
        d2=fetch(chunk)
        if d2 is None:
            failed+=1; print(f"chunk {ci} FAILED entirely",flush=True); d2=pd.DataFrame(columns=["source_id"])
        d2.to_csv(fcl,index=False)
    print(f"chunk {ci+1}/{(len(allids)+CH-1)//CH} done",flush=True)
cl=pd.concat([pd.read_csv(f,dtype={"source_id":str}) for f in sorted(CHD.glob("apclass_chunk*.csv"))],ignore_index=True)
cl=cl.drop_duplicates("source_id")
cl.to_csv(OUT/"apclass_matched.csv",index=False)
print("saved apclass",len(cl),"of ids",len(allids),"failed chunks",failed,flush=True)
if failed: raise SystemExit(3)
