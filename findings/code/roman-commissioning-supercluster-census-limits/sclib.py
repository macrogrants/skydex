import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Shared frozen machinery for muse_superclusters. RULES.md frozen 2026-12-12
before any density map. Grid-binned top-hat counts (R=20 arcmin disc kernel on
1-arcmin grid) - the voids PR851 estimator evaluated by convolution.
Reads muse_mergers parents + highz meta read-only."""
import glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy import ndimage
from scipy.signal import fftconvolve

R_ARCMIN=float(os.environ.get("SC_R","20.0")); SUFFIX=os.environ.get("SC_SUFFIX",""); GRID=1.0; SUB=0.5; COV_RAD=2.5; COV_MIN=0.90; THR=1.40
BRIGHT_M=18.5; BRIGHT_R=2.0; SEED=20261212

def disc_kernel(R=R_ARCMIN):
    r=int(np.ceil(R))
    yy,xx=np.mgrid[-r:r+1,-r:r+1]
    return ((xx**2+yy**2)<=R**2).astype(float)

KERNEL=disc_kernel(); KSUM=float(KERNEL.sum())

def load_field(prog):
    G=pd.read_parquet(f"work/muse_mergers/parent_{prog}.parquet")
    ra0=float(np.median(G.ra.values)); dec0=float(np.median(G.dec.values))
    cosd=np.cos(np.radians(dec0))
    def xy(ra,dec):
        return np.column_stack([(np.asarray(ra)-ra0)*cosd*60.0,(np.asarray(dec)-dec0)*60.0])
    def inv(x,y):
        return ra0+np.asarray(x)/(cosd*60.0), dec0+np.asarray(y)/60.0
    XY=xy(G.ra.values,G.dec.values)
    meta=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob(f"work/highz/cat/{prog}/meta_*.csv"))],ignore_index=True)
    meta["filt"]=meta.filt.astype(str).str.lower()
    f158=meta[meta.filt=="f158"]
    cells=f158.drop_duplicates("cell")[["cell","ra_c","dec_c"]].astype({"ra_c":float,"dec_c":float})
    nvis=f158.groupby("cell")["visit"].nunique().rename("nvis_f158")
    cells=cells.merge(nvis,on="cell",how="left")
    CXY=xy(cells.ra_c.values,cells.dec_c.values)
    qual=cells.nvis_f158.values>=2
    xmin,xmax=np.floor(XY[:,0].min()),np.ceil(XY[:,0].max())
    ymin,ymax=np.floor(XY[:,1].min()),np.ceil(XY[:,1].max())
    gx=np.arange(xmin,xmax+1e-9,GRID); gy=np.arange(ymin,ymax+1e-9,GRID)
    GX,GY=np.meshgrid(gx,gy); C=np.column_stack([GX.ravel(),GY.ravel()]).astype(float)
    # coverage of 1-arcmin grid points: within 2.5 arcmin of a depth-qualified cell
    dcell,_=cKDTree(CXY[qual]).query(C,k=1)
    covered=(dcell<=COV_RAD).reshape(len(gy),len(gx))
    covfrac=(fftconvolve(covered.astype(float),KERNEL,mode="same")/KSUM).ravel()
    # bright exclusion
    bmask=G.m158.values<BRIGHT_M
    if bmask.any():
        db,_=cKDTree(XY[bmask]).query(C,k=1)
    else:
        db=np.full(len(C),np.inf)
    eligible=((covfrac>=COV_MIN)&(db>BRIGHT_R))
    # covered 0.5-arcmin sample points (shuffles) + strata, as voids
    sx=np.arange(xmin,xmax+1e-9,SUB); sy=np.arange(ymin,ymax+1e-9,SUB)
    SX,SY=np.meshgrid(sx,sy); SXY=np.column_stack([SX.ravel(),SY.ravel()])
    dcell2,_=cKDTree(CXY[qual]).query(SXY,k=1)
    SXYc=SXY[dcell2<=COV_RAD]
    _,ic_all=cKDTree(CXY).query(SXYc,k=1)
    strat_s=cells.nvis_f158.values[ic_all].astype(int)
    _,ic_g=cKDTree(CXY).query(XY,k=1)
    strat_g=cells.nvis_f158.values[ic_g].astype(int)
    return dict(G=G,XY=XY,ra0=ra0,dec0=dec0,cosd=cosd,xy=xy,inv=inv,gx=gx,gy=gy,C=C,
                covfrac=covfrac,covered=covered,bright_dist=db,eligible=eligible,
                xmin=float(xmin),ymin=float(ymin),nx=len(gx),ny=len(gy),
                SXYc=SXYc,strat_s=strat_s,strat_g=strat_g,n_cells_f158=int(len(cells)),
                nvis_dist={int(k):int(v) for k,v in pd.Series(cells.nvis_f158.values).value_counts().sort_index().items()})

def hist_of(F,XY):
    ix=np.clip(np.round(XY[:,0]-F["xmin"]).astype(int),0,F["nx"]-1)
    iy=np.clip(np.round(XY[:,1]-F["ymin"]).astype(int),0,F["ny"]-1)
    h=np.bincount(iy*F["nx"]+ix,minlength=F["ny"]*F["nx"]).reshape(F["ny"],F["nx"]).astype(float)
    return h,ix,iy

def counts_of(hist):
    return fftconvolve(hist,KERNEL,mode="same")

def analyse_grid(F,hist):
    N=counts_of(hist)
    elig=F["eligible"].reshape(F["ny"],F["nx"])
    Nmed=float(np.median(N.ravel()[F["eligible"]])) if F["eligible"].any() else np.nan
    super_m=elig&(N>=THR*Nmed) if np.isfinite(Nmed) else np.zeros_like(elig)
    lab,nlab=ndimage.label(super_m,structure=np.ones((3,3),int))
    # union galaxies: dilated super mask
    dil=fftconvolve(super_m.astype(float),KERNEL,mode="same")>0
    union_n=int(hist[dil].sum())
    regions=[]
    for i in range(1,nlab+1):
        m=lab==i; nc=int(m.sum())
        if nc<5: continue
        yy,xx=np.where(m)
        cx=float(F["gx"][xx].mean()); cy=float(F["gy"][yy].mean())
        cra,cdec=F["inv"](cx,cy)
        dmask=fftconvolve(m.astype(float),KERNEL,mode="same")>0
        regions.append(dict(region_id=int(i),n_cells=nc,area_arcmin2=float(nc),
                            centre_ra=float(cra),centre_dec=float(cdec),
                            mean_ratio=float(np.mean(N[m]/Nmed)),max_ratio=float(np.max(N[m]/Nmed)),
                            n_gal_union=int(hist[dmask].sum())))
    return dict(N=N,Nmed=Nmed,super=super_m,lab=lab,n_super=int(super_m.sum()),
                regions=regions,union_n=union_n,dilated=dil)

def analyse_points(F,XY):
    h,ix,iy=hist_of(F,XY)
    a=analyse_grid(F,h); a["hist"]=h; a["ix"]=ix; a["iy"]=iy
    return a

def draw_uniform(F,n,rng,stratified=False):
    if not stratified:
        idx=rng.integers(0,len(F["SXYc"]),size=n)
        return F["SXYc"][idx]+rng.uniform(-0.25,0.25,size=(n,2))
    pts=np.empty((n,2)); sg=F["strat_g"]; ss=F["strat_s"]
    for s in np.unique(sg):
        mg=sg==s; pool=F["SXYc"][ss==s]
        if len(pool)==0: raise RuntimeError(f"empty stratum {s}")
        idx=rng.integers(0,len(pool),size=int(mg.sum()))
        pts[mg]=pool[idx]+rng.uniform(-0.25,0.25,size=(int(mg.sum()),2))
    return pts

def super_stats(F,a):
    elig_n=int(F["eligible"].sum())
    return dict(Nmed=float(a["Nmed"]),n_super=int(a["n_super"]),
                super_frac=float(a["n_super"]/max(elig_n,1)),
                area_arcmin2=float(a["n_super"]),n_regions_ge5=int(len(a["regions"])),
                max_ratio=float(np.max(a["N"].ravel()[F["eligible"]]/a["Nmed"])) if elig_n and np.isfinite(a["Nmed"]) else None)
