import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, time
ROOT="."; OUT=ROOT+"/work/muse_deepcolvar/results"; os.makedirs(OUT,exist_ok=True)
log=[]
def say(s): print(s,flush=True); log.append(str(s))
def kval(mag):
    k=np.ones_like(mag,dtype=float)
    bins=[(17,18,8.18),(18,20,3.33),(20,22,1.61),(22,24,1.29),(24,26,1.09),(26,28,1.00)]
    for lo,hi,v in bins: k[(mag>=lo)&(mag<hi)]=v
    k[mag<17]=8.18
    return k
SYS=0.025
PROGS=[
 ("1049",ROOT+"/work/pm/cosmos/roman_det.parquet",ROOT+"/work/pm/cosmos/exposures.csv",ROOT+"/work/pm/cosmos/roman_master.parquet","f062","f158",[0,1,2]),
 ("1062",ROOT+"/work/ucd/edfs1062/det.parquet",ROOT+"/work/ucd/edfs1062/exposures.csv",ROOT+"/work/ucd/edfs1062/master.parquet","f062","f158",[0,1]),
 ("1084",ROOT+"/work/ucd/p1084_p00/det.parquet",ROOT+"/work/ucd/p1084_p00/exposures.csv",ROOT+"/work/ucd/p1084_p00/master.parquet","f184","f158",[0,3,4,6,7,9]),
]
allpass=[]
for prog,detpath,exppath,mastpath,fA,fB,epochs in PROGS:
    t0=time.time(); say("=== prog "+prog+" A="+fA+" B="+fB+" epochs="+str(epochs))
    cols=["lab","ie","det","filt","epoch","xi","eta","x_psf","y_psf","sn","is_extended","image_flags","psf_flags","nn_distance","edge"]
    if prog=="1049": cols+=["mag"]
    else: cols+=["psf_flux","psf_flux_err"]
    D=pd.read_parquet(detpath,columns=cols)
    say("rows "+str(len(D)))
    if prog=="1049":
        D["magv"]=D["mag"].astype(float); D["magerr"]=1.0857/D["sn"].astype(float)
    else:
        fl=D["psf_flux"].astype(float).values; fle=D["psf_flux_err"].astype(float).values
        with np.errstate(divide="ignore",invalid="ignore"): D["magv"]=31.4-2.5*np.log10(fl); D["magerr"]=1.0857*fle/fl
    D["kerr"]=kval(D["magv"].values)*D["magerr"].values
    keep=(D["sn"].values>=10)&(~D["is_extended"].astype(bool).values)&(D["psf_flags"].values==0)&(D["edge"].values>=20)&np.isfinite(D["magv"].values)&np.isfinite(D["kerr"].values)
    DP=D[keep & D["filt"].isin([fA,fB]).values].copy()
    say("kept primary rows "+str(len(DP))+" frac image_flags!=0 "+str(float((DP.image_flags.values!=0).mean())) if len(DP) else "kept 0")
    # source-level medians
    src=DP.groupby("lab").agg(med_nn=("nn_distance","median"),frac_imgflag=("image_flags",lambda s: float((s.values!=0).mean())),n_primary=("magv","size")).reset_index()
    srcf=DP.groupby(["lab","filt"])["magv"].median().unstack()
    src=src.merge(srcf.rename(columns={fA:"med_magA",fB:"med_magB"}),on="lab",how="left")
    # epoch-filter aggregates
    EF=DP.groupby(["lab","epoch","filt"]).agg(n=("magv","size"),med_mag=("magv","median"),med_kerr=("kerr","median")).reset_index()
    EF.to_parquet(OUT+"/epochfilter_"+prog+".parquet",index=False)
    say("epochfilter groups "+str(len(EF)))
    longrows=[]
    # matrices per epoch
    mats={}
    for f,tag in [(fA,"A"),(fB,"B")]:
        e=EF[EF.filt==f]
        mats["mag"+tag]=e.pivot(index="lab",columns="epoch",values="med_mag").reindex(columns=epochs)
        mats["n"+tag]=e.pivot(index="lab",columns="epoch",values="n").reindex(columns=epochs)
        mats["ke"+tag]=e.pivot(index="lab",columns="epoch",values="med_kerr").reindex(columns=epochs)
    labs=mats["magA"].index.union(mats["magB"].index).sort_values()
    for kk in list(mats): mats[kk]=mats[kk].reindex(labs)
    magA=mats["magA"].values; magB=mats["magB"].values; nA=mats["nA"].values; nB=mats["nB"].values
    sigA=np.sqrt((1.2533*mats["keA"].values/np.sqrt(np.maximum(nA,1)))**2+SYS**2)
    sigB=np.sqrt((1.2533*mats["keB"].values/np.sqrt(np.maximum(nB,1)))**2+SYS**2)
    use=np.isfinite(magA)&np.isfinite(magB)&(nA>=2)&(nB>=2)
    C=np.where(use,magA-magB,np.nan); sC=np.sqrt(sigA**2+sigB**2); sC=np.where(use,sC,np.nan)
    nuse=use.sum(axis=1)
    with np.errstate(all="ignore"):
        Cx=np.where(use,C,np.nan); Cmax=np.nanmax(np.where(use,C,-np.inf),axis=1); Cmin=np.nanmin(np.where(use,C,np.inf),axis=1)
        Cmax=np.where(nuse>0,Cmax,np.nan); Cmin=np.where(nuse>0,Cmin,np.nan)
        elo=np.argmin(np.where(use,C,np.inf),axis=1); ehi=np.argmax(np.where(use,C,-np.inf),axis=1)
    Drange=Cmax-Cmin
    sigD=np.sqrt(sC[np.arange(len(labs)),elo]**2+sC[np.arange(len(labs)),ehi]**2)
    S=Drange/sigD
    maxsC=np.nanmax(np.where(use,sC,np.nan),axis=1)
    summ=pd.DataFrame(dict(lab=labs.astype(int),nuse=nuse,D=Drange,S=S,elo_epoch=np.array(epochs)[elo],ehi_epoch=np.array(epochs)[ehi],Cmin=Cmin,Cmax=Cmax,max_sigmaC=maxsC))
    summ=summ.merge(src,on="lab",how="left")
    summ["prog"]=prog; summ["filtA"]=fA; summ["filtB"]=fB
    # epoch colour long (usable only)
    li,ei=np.where(use)
    elong=pd.DataFrame(dict(prog=prog,lab=labs[li].astype(int),epoch=np.array(epochs)[ei],C=C[li,ei],sigmaC=sC[li,ei],magA=magA[li,ei],magB=magB[li,ei],nA=nA[li,ei].astype(int),nB=nB[li,ei].astype(int),sigA=sigA[li,ei],sigB=sigB[li,ei]))
    elong.to_parquet(OUT+"/epoch_colour_"+prog+".parquet",index=False)
    summ.to_parquet(OUT+"/source_summary_"+prog+".parquet",index=False)
    funnel=dict(sources=len(summ),nuse_ge2=int((nuse>=2).sum()),
      magwindow=int(((summ.med_magA>=18)&(summ.med_magA<=26.5)&(summ.med_magB>=18)&(summ.med_magB<=26.5)).sum()),
      nn=int((summ.med_nn>=1.5).sum()))
    say("funnel "+str(funnel)+" elapsed %.1fs"%(time.time()-t0))
    m=(summ.nuse>=2)&(summ.med_magA>=18)&(summ.med_magA<=26.5)&(summ.med_magB>=18)&(summ.med_magB<=26.5)&(summ.med_nn>=1.5)&(summ.max_sigmaC<=0.12)&(summ.D>=0.35)&(summ.S>=6)
    P=summ[m].copy(); P["rank_S_within_prog"]=P["S"].rank(ascending=False,method="first").astype(int)
    say("PASSERS prog "+prog+" n="+str(len(P)))
    if len(P): say(P.sort_values("S",ascending=False)[["lab","nuse","D","S","elo_epoch","ehi_epoch","med_magA","med_magB","med_nn"]].head(30).to_string())
    allpass.append(P)
    del D,DP,EF,mats,magA,magB,sigA,sigB,C,sC,summ,elong
    say("elapsed_total %.1fs"%(time.time()-t0))
AP=pd.concat(allpass,ignore_index=True) if allpass and sum(len(x) for x in allpass) else pd.DataFrame()
if len(AP):
    AP=AP.sort_values("S",ascending=False).reset_index(drop=True); AP["overall_rank"]=np.arange(1,len(AP)+1)
    AP.to_csv(OUT+"/screen_passers.csv",index=False)
say("TOTAL PASSERS "+str(len(AP)))
say("per-prog passers "+str({p:int((AP.prog==p).sum()) if len(AP) else 0 for p in ["1049","1062","1084"]}))
open(OUT+"/01_log.txt","w").write("\n".join(log)+"\n")
