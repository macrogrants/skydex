import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Catalogue exclusion / UNKNOWN definition (RULES frozen 2026-12-13):
known_variables.csv within 1 arcsec => known; muse_eclipse bulge passer
within 2 arcsec => prior-search overlap (excluded from headline UNKNOWN);
bulgevarnew candidate overlap (2 arcsec) flagged. Output candidates_excl.csv."""
import sys, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eblib as E
from scipy.spatial import cKDTree
ROOT=E.ROOT; WORK=os.path.join(ROOT,"work","muse_bulgeebnative")

def unitvec(ra,dec):
    r=np.radians(np.asarray(ra)); d=np.radians(np.asarray(dec))
    return np.stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)],1)
def nearest(tree,raw,ra,dec):
    dist,idx=tree.query(unitvec([ra],[dec])[0],k=1)
    sep=float(2*np.arcsin(min(dist/2,1))*206265)
    return sep,idx

def main():
    C=pd.read_csv(os.path.join(WORK,"candidates_n1.csv"),low_memory=False)
    K=pd.read_csv(os.path.join(ROOT,"work","bulge2","known_variables.csv"),low_memory=False)
    print("known cols:",list(K.columns),"rows",len(K),flush=True)
    # discover ra/dec/id columns
    def find(cols,*names):
        for n in names:
            for c in cols:
                if c.lower()==n.lower(): return c
        return None
    rac=find(K.columns,"ra","ra_j2000","raj2000"); decc=find(K.columns,"dec","dec_j2000","dej2000")
    idc=find(K.columns,"name","id","object","source_id","ogle_id","vsx_id")
    srcc=find(K.columns,"src","catalog","source","survey")
    print("ra/dec/id/src cols:",rac,decc,idc,srcc,flush=True)
    treeK=cKDTree(unitvec(K[rac].values,K[decc].values))
    # muse_eclipse bulge passers
    ME=pd.read_csv(os.path.join(ROOT,"work","muse_eclipse","results","passers_dedup.csv"),low_memory=False)
    MEb=ME[ME.src.astype(str).str.contains("bulge")]
    treeM=cKDTree(unitvec(MEb.ra.values,MEb.dec.values)) if len(MEb) else None
    # bulgevarnew candidates
    BVpath=os.path.join(ROOT,"work","muse_bulgevarnew","candidates.csv")
    BV=pd.read_csv(BVpath,low_memory=False) if os.path.exists(BVpath) else pd.DataFrame(columns=["ra","dec"])
    treeB=cKDTree(unitvec(BV.ra.values,BV.dec.values)) if len(BV) and "ra" in BV else None
    rows=[]
    for _,r in C.iterrows():
        rec={}
        sep,idx=nearest(treeK,K,r.ra,r.dec)
        rec["known_sep"]=sep; rec["known_id"]=str(K.iloc[idx][idc]) if idc else ""
        rec["known_src"]=str(K.iloc[idx][srcc]) if srcc else ""
        rec["known_flag"]=bool(sep<1.0)
        if treeM is not None:
            sepm,idxm=nearest(treeM,MEb,r.ra,r.dec); rec["eclipse_sep"]=sepm
            rec["eclipse_overlap"]=bool(sepm<2.0)
            rec["eclipse_sid"]=int(MEb.iloc[idxm].sid) if sepm<2.0 else np.nan
        else:
            rec["eclipse_sep"]=np.nan; rec["eclipse_overlap"]=False; rec["eclipse_sid"]=np.nan
        if treeB is not None:
            sepb,_=nearest(treeB,BV,r.ra,r.dec); rec["bvnew_sep"]=sepb; rec["bvnew_overlap"]=bool(sepb<2.0)
        else:
            rec["bvnew_sep"]=np.nan; rec["bvnew_overlap"]=False
        rows.append(rec)
    X=pd.DataFrame(rows)
    M=pd.concat([C.reset_index(drop=True),X],axis=1)
    M["unknown"]=(~M.known_flag)&(~M.eclipse_overlap)
    M.to_csv(os.path.join(WORK,"candidates_excl.csv"),index=False)
    lines=[f"candidates={len(M)} known(<1as)={int(M.known_flag.sum())} eclipse_overlap(<2as)={int(M.eclipse_overlap.sum())} unknown={int(M.unknown.sum())}"]
    for tier,sub in M.groupby("tier"): lines.append(f" tier {tier}: n={len(sub)} unknown={int(sub.unknown.sum())}")
    for fl,sub in M.groupby("n1_flag"): lines.append(f" n1 {fl}: n={len(sub)} unknown={int(sub.unknown.sum())}")
    open(os.path.join(WORK,"summary03.txt"),"w").write("\n".join(lines)+"\n")
    print("\n".join(lines),flush=True)
if __name__=="__main__": main()
