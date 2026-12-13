import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Build reduced per-field arrays for muse_voidgal. RULES.md in work/muse_voidgal/
(frozen 2026-12-13 BEFORE any void-vs-field property comparison).
Read-only inputs: muse_mergers parents, muse_clusters sample2, muse_voids centres,
highz meta. usage: 01_build.py"""
import glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

R=4.0
def depth_bin(nvis):
    n=np.asarray(nvis)
    b=np.full(len(n),3,dtype=int)  # D4 index 3
    b[n<=3]=np.where(n[n<=3]<=2,0,1)
    b[(n>=4)&(n<=5)]=2
    return b  # 0:D1(<=2) 1:D2(==3) 2:D3(4-5) 3:D4(>=6); <2 folded into D1 (counted in log)

for prog in ("1049","1062","1084"):
    G=pd.read_parquet(f"work/muse_mergers/parent_{prog}.parquet",
        columns=["ra","dec","m158","r50","semimajor","semiminor","ellipticity","nvis","nrows"])
    ra0=float(np.median(G.ra.values)); dec0=float(np.median(G.dec.values))
    cosd=np.cos(np.radians(dec0))
    def xy(ra,dec): return np.column_stack([(np.asarray(ra)-ra0)*cosd*60.0,(np.asarray(dec)-dec0)*60.0])
    XY=xy(G.ra.values,G.dec.values)
    # F158 sky cells + distinct visits per cell
    meta=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob(f"work/highz/cat/{prog}/meta_*.csv"))],ignore_index=True)
    meta["filt"]=meta.filt.astype(str).str.lower()
    f158=meta[meta.filt=="f158"]
    cells=f158.drop_duplicates("cell")[["cell","ra_c","dec_c"]].astype({"ra_c":float,"dec_c":float})
    nvis_cell=f158.groupby("cell")["visit"].nunique().rename("nvis_f158")
    cells=cells.merge(nvis_cell,on="cell",how="left")
    CXY=xy(cells.ra_c.values,cells.dec_c.values)
    ctree=cKDTree(CXY)
    _,ic=ctree.query(XY,k=1)
    dnvis=cells.nvis_f158.values[ic].astype(int)
    # centres (frozen muse_voids, full limit)
    C=pd.read_csv(f"work/muse_voids/centres_{prog}.csv")
    elig=C[C.eligible.astype(str).str.lower()=="true"].copy()
    void=C[(C.eligible.astype(str).str.lower()=="true")&(C.void_full.astype(str).str.lower()=="true")].copy()
    EXY=np.column_stack([elig.x.values,elig.y.values]); VXY=np.column_stack([void.x.values,void.y.values])
    # note centres x/y are arcmin about the SAME parent-median tangent origin (muse_voids 01 used parent median)
    de,_=cKDTree(EXY).query(XY,k=1); in_searched=de<=R
    dv,_=cKDTree(VXY).query(XY,k=1); in_void=dv<=R
    # centre depth bins
    _,ice=ctree.query(EXY,k=1); e_nvis=cells.nvis_f158.values[ice].astype(int)
    _,icv=ctree.query(VXY,k=1); v_nvis=cells.nvis_f158.values[icv].astype(int)
    elig_out=pd.DataFrame(dict(x=EXY[:,0],y=EXY[:,1],ra=elig.ra.values,dec=elig.dec.values,
        void_full=(elig.void_full.astype(str).str.lower()=="true").values,
        covfrac=elig.covfrac.values,depth_nvis=e_nvis,depth_bin=depth_bin(e_nvis)))
    # colour match to sample2 (0.6 arcsec), as in muse_voids 01
    S=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet",columns=["ra","dec","C1","C2"])
    sxy=xy(S.ra.values,S.dec.values)
    dd,ii=cKDTree(sxy).query(XY,k=1); ok=dd*60.0<=0.6
    C1=np.where(ok,S.C1.values[ii],np.nan); C2=np.where(ok,S.C2.values[ii],np.nan)
    shortfilt=S.columns.tolist()
    out=pd.DataFrame(dict(ra=G.ra.values,dec=G.dec.values,x=XY[:,0],y=XY[:,1],
        m158=G.m158.values,C1=C1,C2=C2,r50=G.r50.values,semimajor=G.semimajor.values,
        semiminor=G.semiminor.values,ellipticity=G.ellipticity.values,nvis=G.nvis.values,
        nrows=G.nrows.values,depth_nvis=dnvis,depth_bin=depth_bin(dnvis),
        in_void=in_void,in_searched=in_searched))
    out.to_parquet(f"work/muse_voidgal/field_{prog}.parquet",index=False)
    elig_out.to_csv(f"work/muse_voidgal/centres_{prog}.csv",index=False)
    print(prog,"parent",len(G),"void_union",int(in_void.sum()),"searched",int(in_searched.sum()),
          "control",int((in_searched&~in_void).sum()),"eligible_centres",len(elig),"void_centres",len(void),
          "depth<2 gal",int((dnvis<2).sum()),"C1 finite",int(np.isfinite(C1).sum()),"shortcols",shortfilt,flush=True)
print("DONE 01")
