import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
OUT="work/muse_fgstars/results"
GBINS=[-np.inf,15,16,17,18,19,20,21,np.inf]
GLAB=["G<15","15-16","16-17","17-18","18-19","19-20","20-21","G>21(ctx)"]
CBINS=[-np.inf,0,0.5,1.0,1.5,2.0,2.5,np.inf]
CLAB=["<0","0-0.5","0.5-1.0","1.0-1.5","1.5-2.0","2.0-2.5",">=2.5"]
DBINS=[0,250,500,1000,2000,5000,20000,np.inf]
DLAB=["<250","250-500","500-1000","1000-2000","2000-5000","5000-20000",">=20000"]
PBINS=[-1,5,10,20,50,100,np.inf]
PLAB=["<5","5-10","10-20","20-50","50-100",">=100"]
def binlab(v,edges,labels):
    idx=np.digitize(np.asarray(v,dtype=float),edges[1:-1],right=False) if False else pd.cut(pd.Series(v),bins=edges,labels=labels,include_lowest=True)
    return np.array([x if pd.notna(x) else "missing" for x in idx])
def load(prog):
    G=pd.read_csv(f"work/muse_gaiaorphans/gaia/gaia_{prog}.csv")
    G["prog"]=prog
    G["bp_rp"]=G.phot_bp_mean_mag-G.phot_rp_mean_mag
    G["pm_tot"]=np.hypot(G.pmra,G.pmdec)
    G["plx_snr"]=G.parallax/G.parallax_error
    G["dist_pc"]=np.where(G.parallax>0,1000.0/G.parallax,np.nan)
    ok=np.isfinite(G.parallax)&np.isfinite(G.parallax_error)&(G.parallax_error>0)
    G["PLX3"]=ok&(G.parallax>0)&(G.plx_snr>=3)
    G["PLX5"]=ok&(G.parallax>0)&(G.plx_snr>=5)
    G["PLX5_CLEAN"]=G["PLX5"]&(G.ruwe<1.4)
    G["NEAR1K"]=G["PLX3"]&(G.parallax>1.0)
    G["PM20"]=np.isfinite(G.pm_tot)&(G.pm_tot>=20)
    G["GQ21"]=np.isfinite(G.phot_g_mean_mag)&(G.phot_g_mean_mag<=21.0)&np.isfinite(G.ra)&np.isfinite(G.dec)
    return G
def counts_by(sub,col,edges,labels):
    if len(sub)==0: return {l:0 for l in labels+["missing"]}
    lab=binlab(sub[col].values,edges,labels)
    s=pd.Series(lab).value_counts()
    return {l:int(s.get(l,0)) for l in labels+["missing"]}
allrows=[]
for prog in ("1049","1062","1084"):
    G=load(prog)
    gq=G[G.GQ21]; g21ctx=G[np.isfinite(G.phot_g_mean_mag)&(G.phot_g_mean_mag>21.0)]
    diag=dict(prog=prog,n_box=int(len(G)),n_GQ21=int(len(gq)),n_Ggt21_ctx=int(len(g21ctx)),
        frac_plx_finite=float(np.mean(np.isfinite(gq.parallax)) if len(gq) else np.nan),
        frac_plx_snr_ge3=float(np.mean(gq.PLX3) if len(gq) else np.nan),
        frac_plx_snr_ge5=float(np.mean(gq.PLX5) if len(gq) else np.nan),
        frac_plx_negative=float(np.mean(gq.parallax<0) if len(gq) else np.nan),
        frac_params31=float(np.mean(gq.astrometric_params_solved==31) if len(gq) else np.nan),
        frac_bp_rp_missing=float(np.mean(~np.isfinite(gq.bp_rp)) if len(gq) else np.nan),
        n_PLX3=int(gq.PLX3.sum()),n_PLX5=int(gq.PLX5.sum()),n_PLX5_CLEAN=int(gq.PLX5_CLEAN.sum()),
        n_NEAR1K=int(gq.NEAR1K.sum()),n_PM20=int(gq.PM20.sum()),
        n_PM20_PLX3=int((gq.PM20&gq.PLX3).sum()),n_PM20_PLX5=int((gq.PM20&gq.PLX5).sum()))
    # median sigma_parallax per G bin (descriptive)
    for lab,lo,hi in zip(GLAB[:7],[-9,15,16,17,18,19,20],[15,16,17,18,19,20,21]):
        m=gq[gq.phot_g_mean_mag>=lo]; m=m[m.phot_g_mean_mag<hi]
        diag[f"med_plxerr_{lab}"]=float(np.nanmedian(m.parallax_error)) if len(m) else np.nan
        diag[f"n_{lab}"]=int(len(m))
    allrows.append(diag); print(diag,flush=True)
    # binned tier counts (box, GQ21 only)
    brows=[]
    for tier in ("PLX3","PLX5","PLX5_CLEAN"):
        sub=gq[gq[tier]]
        for dim,col,edges,labels in [("G","phot_g_mean_mag",GBINS,GLAB),("BP-RP","bp_rp",CBINS,CLAB),("dist_pc","dist_pc",DBINS,DLAB),("pm_tot","pm_tot",PBINS,PLAB)]:
            c=counts_by(sub,col,edges,labels)
            for k,v in c.items(): brows.append(dict(prog=prog,tier=tier,dim=dim,bin=k,n=v))
    pd.DataFrame(brows).to_csv(f"{OUT}/gaia_bins_{prog}.csv",index=False)
    G.to_parquet(f"{OUT}/gaia_tiers_{prog}.parquet",index=False)
pd.DataFrame(allrows).to_csv(f"{OUT}/gaia_diag.csv",index=False)
print("CENSUS DONE")
