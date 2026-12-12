import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import pandas as pd, numpy as np, glob, json
out=[]
def p(*a): out.append(" ".join(str(x) for x in a))
NEW7=["pfac_030798","pfac_032485","pfac_033626","prism_022898","prism_043865","prism_065465","prism_079687"]
EXCL5=["pfac_036296","pfac_004970","pfac_003398","pfac_011820","pfac_011833"]
EXTRA=["prism_021570","prism_052727"]
WATCH=NEW7+EXCL5+EXTRA

for path in ["work/muse_grism/candidates_all_merged.csv","work/muse_grism/candidates_pfac.csv","work/muse_grism/candidates_pass.csv",
             "work/muse_grism/spec/coverage_cand_pfac.csv","work/muse_grism/spec/coverage_objects.csv","work/muse_grism/spec/coverage_cand_all.csv",
             "work/muse_grism/spec/objects_cand_pfac.csv","work/muse_grism/spec/objects_cand_allbright.csv",
             "work/muse_prism/search_all.csv","work/muse_prism/search_vet.csv","work/muse_prism/search_passers_vetted.csv",
             "work/muse_prism/coverage_search_ge3.csv","work/muse_prism/objects_search_ge3.csv",
             "work/muse_grism/candidate_lines.csv"]:
    try:
        df=pd.read_csv(path, nrows=3)
        p("\n==",path,"cols:",list(df.columns))
    except Exception as e:
        p("\n==",path,"ERR",e)

def lookup(path, idcol_candidates=("cid","object_id","id")):
    try: df=pd.read_csv(path, low_memory=False)
    except Exception as e: p("\nLOOKUP",path,"ERR",e); return
    idcol=None
    for c in idcol_candidates:
        if c in df.columns: idcol=c; break
    if idcol is None:
        for c in df.columns:
            if "cid" in c.lower() or c.lower() in ("object","name"): idcol=c; break
    p("\nLOOKUP",path,"rows",len(df),"idcol",idcol)
    if idcol is None: return
    sub=df[df[idcol].astype(str).isin(WATCH)]
    p(" matched ids:",sorted(sub[idcol].astype(str).unique().tolist()))
    keep=[c for c in df.columns if c not in ("exposures",) ]
    # print compact rows: drop very long cols
    keep=[c for c in keep if df[c].astype(str).str.len().max()<=80] if len(df) else keep
    if len(sub):
        p(sub[keep].to_string(index=False))

for f in ["work/muse_grism/candidates_all_merged.csv","work/muse_grism/candidates_pfac.csv","work/muse_grism/candidates_pass.csv",
          "work/muse_grism/spec/coverage_cand_pfac.csv","work/muse_grism/spec/coverage_objects.csv",
          "work/muse_grism/spec/objects_cand_pfac.csv","work/muse_grism/spec/objects_cand_allbright.csv",
          "work/muse_prism/search_all.csv","work/muse_prism/search_passers_vetted.csv","work/muse_prism/search_vet.csv"]:
    lookup(f)

# stack shard headers
for path in sorted(glob.glob("work/muse_grism/spec/stack_*.csv"))+sorted(glob.glob("work/muse_prism/spec/stack*/*.csv"))[:2]:
    try:
        df=pd.read_csv(path, nrows=2)
        p("\nSTACKHEAD",path,"ncols",len(df.columns),"first cols",list(df.columns)[:12])
    except Exception as e: p("STACKHEAD ERR",path,e)

# candidate_lines full for 23 passers
try:
    cl=pd.read_csv("work/muse_grism/candidate_lines.csv")
    p("\ncandidate_lines rows",len(cl),"cids",sorted(cl.cid.unique().tolist()))
    p(cl.to_string(index=False))
except Exception as e: p("candidate_lines ERR",e)

# latent coverage
for path in ["work/muse_grism/latent_all.csv","work/muse_prism/latent_check18.csv","work/muse_prism/latent_check_new8.csv","work/muse_prism/latent_check.csv"]:
    try:
        df=pd.read_csv(path, low_memory=False)
        p("\nLATENT",path,"rows",len(df),"cols",list(df.columns))
        idc=df.columns[0]
        p(" ids:",sorted(df[idc].astype(str).unique().tolist())[:40])
        # hits columns if any
        for c in df.columns:
            if "hit" in c.lower():
                p(" ",c,df[c].value_counts(dropna=False).head().to_dict())
    except Exception as e: p("LATENT ERR",path,e)

# positions of watch objects from prism objects_search_ge3 / search_all + grism objects
open("work/muse_linesynth/explore.txt","w").write("\n".join(out))
print("\n".join(out)[:12000])
