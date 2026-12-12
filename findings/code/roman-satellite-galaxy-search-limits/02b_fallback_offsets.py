import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from scipy.spatial import cKDTree
TARGETS={
 "NGC1433":dict(ra=55.506354,dec=-47.222014,dist=9.04),
 "NGC3213":dict(ra=155.322197,dec=19.651721,dist=21.984),
 "NGC7145":dict(ra=328.334196,dec=-47.882563,dist=23.60),
 "PGC028923":dict(ra=150.043203,dec=2.155949,dist=27.79),
}
for v in TARGETS.values(): v["DM"]=5*np.log10(v["dist"]*1e6/10)
def colour_err(M,a,b):
    ea=M[f"aper02_flux_err_{a}"].values; fa=M[f"aper02_flux_{a}"].values
    eb=M[f"aper02_flux_err_{b}"].values; fb=M[f"aper02_flux_{b}"].values
    sa=np.where((fa>0)&np.isfinite(ea),1.0857*np.abs(ea)/np.where(fa==0,np.nan,fa),np.nan)
    sb=np.where((fb>0)&np.isfinite(eb),1.0857*np.abs(eb)/np.where(fb==0,np.nan,fb),np.nan)
    return np.sqrt(sa**2+sb**2)
rows=[]
for name,cfg in TARGETS.items():
    ra0,dec0,DM=cfg["ra"],cfg["dec"],cfg["DM"]; ka=206265.0/(cfg["dist"]*1e3)
    M=pd.read_parquet(f"work/muse_gc_outer/sample/{name}_matched.parquet")
    P=pd.read_parquet(f"work/muse_gc_outer/sample/{name}_f158pos.parquet")
    M["r_kpc"]=M.sep_arcsec.values/ka
    M["x_as"]=(M.ra.values-ra0)*np.cos(np.radians(dec0))*3600
    M["y_as"]=(M.dec.values-dec0)*3600
    M["col_062_158"]=M.mag_062.values-M.mag_158.values
    M["col_err"]=colour_err(M,"062","158"); M["M158"]=M.mag_158.values-DM
    base=np.isfinite(M.sn_158.values)&(M.sn_158.values>=8)&np.isfinite(M.sn_062.values)&(M.sn_062.values>=5)&np.isfinite(M.col_err.values)&(M.col_err.values<=0.40)&np.isfinite(M.nn_distance_158.values)&(M.nn_distance_158.values>=0.8)&np.isfinite(M.sharpness_158.values)&(np.abs(M.sharpness_158.values)<=2.0)
    colourmag=base&(M.col_062_158.values>=0.0)&(M.col_062_158.values<=3.0)&(M.M158.values>=-19.0)&(M.M158.values<=-9.0)
    r158=M.fluxfrac_radius_50_158.values; r062=M.fluxfrac_radius_50_062.values; ell=M.ellipticity_158.values; ise=M.is_extended_158.values
    tierE=colourmag&np.isfinite(r158)&(r158>0.45)&(r158<=3.0)&np.isfinite(r062)&(r062>0.30)&np.isfinite(ell)&(ell<=0.75)&(ise==True)
    px=(P.ra.values-ra0)*np.cos(np.radians(dec0))*3600; py=(P.dec.values-dec0)*3600
    tree=cKDTree(np.c_[px,py]); step=float(np.clip(ka,8.0,30.0)); Rmax=350*ka
    xs=np.arange(-Rmax,Rmax+step,step); ys=np.arange(-Rmax,Rmax+step,step)
    XX,YY=np.meshgrid(xs,ys); XX=XX.ravel(); YY=YY.ravel()
    d,_=tree.query(np.c_[XX,YY],k=2,workers=1); cov=(d[:,1]<=20.0)
    def area_frac(rin,rout,cx=0.0,cy=0.0):
        rr=np.hypot(XX-cx,YY-cy); sel=(rr>=rin*ka)&(rr<rout*ka)
        geom=np.pi*((rout*ka)**2-(rin*ka)**2); A=cov[sel].sum()*step*step
        return float(A), float(A/geom if geom>0 else 0.0)
    A_Q,f_Q=area_frac(25,75); geom_Q=np.pi*((75*ka)**2-(25*ka)**2)
    r=M.r_kpc.values; n_real=int((tierE&(r>=25)&(r<75)).sum())
    real_corr=n_real*(geom_Q/A_Q) if A_Q>0 else np.nan
    rng=np.random.default_rng(20261212); offs=[]; info=[]; tries=0
    gx=M.x_as.values; gy=M.y_as.values
    while len(offs)<12 and tries<300:
        tries+=1; ang=rng.uniform(0,2*np.pi); radk=rng.uniform(125,225); rad=radk*ka
        cx,cy=rad*np.cos(ang),rad*np.sin(ang); Aa,fa=area_frac(25,75,cx,cy)
        if fa<0.5: continue
        rr=np.hypot(gx-cx,gy-cy)/ka; n1=int((tierE&(rr>=25)&(rr<75)).sum())
        offs.append(n1*(geom_Q/Aa)); info.append(dict(cx_kpc=cx/ka,cy_kpc=cy/ka,covfrac=fa,n=n1))
    offs=np.array(offs,float)
    om=float(offs.mean()) if len(offs) else np.nan; osd=float(offs.std(ddof=1)) if len(offs)>1 else np.nan
    print(f"{name}: Q25-75 cov={f_Q:.3f} n={n_real} real_corr={real_corr:.1f} fallback_offsets n={len(offs)} tries={tries} mean={om:.1f} sd={osd:.1f}",flush=True)
    rows.append(dict(target=name,cov_Q=f_Q,n_Q=n_real,real_corr_Q=real_corr,fb_offset_n=len(offs),fb_offset_mean=om,fb_offset_sd=osd))
    pd.DataFrame(info).to_csv(f"work/muse_satellitehosts/results/{name}_offsets_fallback.csv",index=False)
pd.DataFrame(rows).to_csv("work/muse_satellitehosts/results/offsets_fallback_summary.csv",index=False)
print("done fallback offsets (diagnostic only)")
