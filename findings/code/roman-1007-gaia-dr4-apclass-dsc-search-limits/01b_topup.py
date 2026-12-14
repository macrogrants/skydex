import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Top-up fetch (Amendment A2 mechanics): ids in the real+shifted union with
# no ap_class row in apclass_matched.csv after 01 (chunks that failed at both
# endpoints during AIP 504 episodes). Fetched in 200-id chunks, merged back.
import pathlib, pandas as pd
sys.path.insert(0,"code/muse_gaiadr41007apclass")
from taplib import tapdf
from aplib import OUT, SIB
allids=set()
for lab in ["real","shift_ra60","shift_dec_60"]:
    allids.update([x.strip() for x in (SIB/f"matched_ids_1007_{lab}.txt").read_text().splitlines() if x.strip()])
have=pd.read_csv(OUT/"apclass_matched.csv", dtype={"source_id":str})
# an id with a row but all-NaN probabilities is a genuine no-probability row; ids with NO row are missing
missing=sorted(allids - set(have.source_id.astype(str)))
print("union", len(allids), "have rows", len(have), "missing ids", len(missing), flush=True)
(OUT/"topup_missing_ids.txt").write_text("\n".join(missing))
CL="source_id,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar"
def fetch(chunk, depth=0):
    df=tapdf(f"SELECT {CL} FROM gaiadr4.ap_class WHERE source_id IN ({','.join(chunk)})",dtype={"source_id":str})
    if df is not None: return df
    if len(chunk)>50 and depth<3:
        print(f" split topup chunk {len(chunk)} -> halves",flush=True)
        h=len(chunk)//2
        a=fetch(chunk[:h],depth+1); b=fetch(chunk[h:],depth+1)
        parts=[p for p in (a,b) if p is not None]
        return pd.concat(parts,ignore_index=True) if parts else None
    print(f" FAILED topup chunk {len(chunk)} first={chunk[0]}",flush=True); return None
new=[]
for i in range(0,len(missing),200):
    d=fetch(missing[i:i+200])
    if d is not None and len(d): new.append(d)
    print(f"topup {i//200+1}/{(len(missing)+199)//200} rows={0 if d is None else len(d)}",flush=True)
if new:
    add=pd.concat(new,ignore_index=True).drop_duplicates("source_id")
    out=pd.concat([have,add],ignore_index=True).drop_duplicates("source_id")
else:
    out=have
out.to_csv(OUT/"apclass_matched.csv",index=False)
still=sorted(allids-set(out.source_id.astype(str)))
(OUT/"topup_still_missing.txt").write_text("\n".join(still))
print("after topup rows",len(out),"still missing",len(still),flush=True)
