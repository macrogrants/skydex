import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.getcwd(); OUT=ROOT+"/work/muse_kepcolvar/results"; os.makedirs(OUT,exist_ok=True)
log=[]
def say(s): print(s,flush=True); log.append(str(s))
KBINS=[(17,18,9.659),(18,20,5.555),(20,22,2.267),(22,24,1.323),(24,26,1.078),(26,28,1.0)]
def kval(mag):
    mag=np.asarray(mag,dtype=float); k=np.ones_like(mag)
    for lo,hi,v in KBINS: k[(mag>=lo)&(mag<hi)]=v
    k[mag<17]=9.659
    return k
SYS=0.025; EPOCHS=[0,1,2]; FA,FB="f062","f158"
def unit(ra,dec):
    rar=np.radians(np.asarray(ra,float)); dr=np.radians(np.asarray(dec,float))
    return np.column_stack([np.cos(dr)*np.cos(rar),np.cos(dr)*np.sin(rar),np.sin(dr)])
DK=pd.read_parquet(OUT+"/audit_kept.parquet")
say("kept rows "+str(len(DK)))
DK["kerr"]=kval(DK["mag"].values)*DK["magerr"].values
def cluster_g(g):
    u=unit(g.ra_psf.values,g.dec_psf.values)
    tr=cKDTree(u); r=2*np.sin(np.radians(0.5/3600)/2)
    parent=list(range(len(g)))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for a,b in tr.query_pairs(r):
        ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    g=g.copy(); g["cl"]=[find(i) for i in range(len(g))]
    return g
EF=[]
for (ep,fi),g in DK.groupby(["epoch","filt"]):
    gc=cluster_g(g)
    say("epoch "+str(ep)+" "+fi+" dets="+str(len(g))+" clusters="+str(gc.cl.nunique()))
    for cl,h in gc.groupby("cl"):
        if len(h)<2: continue
        EF.append(dict(epoch=int(ep),filt=fi,ra=float(np.median(h.ra_psf.values)),dec=float(np.median(h.dec_psf.values)),
            n=len(h),med_mag=float(np.median(h.mag.values)),med_kerr=float(np.median(h.kerr.values)),
            med_nn=float(np.median(h.nn_distance.values)),frac_flag=float((h.image_flags.values!=0).mean()),
            dets=",".join(sorted(set(h.det.values))),exps=",".join(sorted(set(h.exp.values)))))
EF=pd.DataFrame(EF); say("epoch-filter sources n>=2: "+str(len(EF)))
EF.to_parquet(OUT+"/epochfilter_sources.parquet",index=False)
master=EF[(EF.epoch==0)&(EF.filt==FA)].reset_index(drop=True)
say("master E0 f062: "+str(len(master)))
def attach(base_ra,base_dec,sub):
    tr=cKDTree(unit(sub.ra.values,sub.dec.values)); r=2*np.sin(np.radians(0.5/3600)/2)
    d,idx=tr.query(unit(base_ra,base_dec),k=1)
    out=np.full(len(base_ra),-1); ok=d<=r; out[ok]=idx[ok]
    return out
mats={}
for ep in EPOCHS:
    for fi,tag in [(FA,"A"),(FB,"B")]:
        sub=EF[(EF.epoch==ep)&(EF.filt==fi)].reset_index(drop=True)
        if ep==0 and fi==FA:
            idx=np.arange(len(master))
        else:
            idx=attach(master.ra.values,master.dec.values,sub)
        mats["mag"+tag+str(ep)]=np.where(idx>=0,sub.med_mag.values[idx],np.nan)
        mats["n"+tag+str(ep)]=np.where(idx>=0,sub.n.values[idx],0)
        mats["ke"+tag+str(ep)]=np.where(idx>=0,sub.med_kerr.values[idx],np.nan)
        mats["nn"+tag+str(ep)]=np.where(idx>=0,sub.med_nn.values[idx],np.nan)
        mats["ff"+tag+str(ep)]=np.where(idx>=0,sub.frac_flag.values[idx],np.nan)
        say("attach E"+str(ep)+" "+fi+": "+str(int((idx>=0).sum()))+"/"+str(len(master)))
M=pd.DataFrame(dict(lab=np.arange(len(master)),ra=master.ra.values,dec=master.dec.values))
for k,v in mats.items(): M[k]=v
M["med_magA"]=np.nanmedian(np.column_stack([M["magA"+str(e)].values for e in EPOCHS]),axis=1)
M["med_magB"]=np.nanmedian(np.column_stack([M["magB"+str(e)].values for e in EPOCHS]),axis=1)
M["med_nn"]=np.nanmedian(np.column_stack([M["nnA"+str(e)].values for e in EPOCHS]+[M["nnB"+str(e)].values for e in EPOCHS]),axis=1)
C=np.full((len(M),3),np.nan); sC=np.full((len(M),3),np.nan); use=np.zeros((len(M),3),bool)
for i,e in enumerate(EPOCHS):
    sA=np.sqrt((1.2533*M["keA"+str(e)].values/np.sqrt(np.maximum(M["nA"+str(e)].values,1)))**2+SYS**2)
    sB=np.sqrt((1.2533*M["keB"+str(e)].values/np.sqrt(np.maximum(M["nB"+str(e)].values,1)))**2+SYS**2)
    u=np.isfinite(M["magA"+str(e)].values)&np.isfinite(M["magB"+str(e)].values)&(M["nA"+str(e)].values>=2)&(M["nB"+str(e)].values>=2)
    use[:,i]=u; C[:,i]=np.where(u,M["magA"+str(e)].values-M["magB"+str(e)].values,np.nan)
    sC[:,i]=np.where(u,np.sqrt(sA**2+sB**2),np.nan)
with np.errstate(all="ignore"):
    Cmax=np.nanmax(np.where(use,C,np.nan),axis=1); Cmin=np.nanmin(np.where(use,C,np.nan),axis=1)
    elo=np.argmin(np.where(use,C,np.inf),axis=1); ehi=np.argmax(np.where(use,C,-np.inf),axis=1)
    maxsC=np.nanmax(np.where(use,sC,np.nan),axis=1)
D=Cmax-Cmin; sigD=np.sqrt(sC[np.arange(len(M)),elo]**2+sC[np.arange(len(M)),ehi]**2); S=D/sigD
M["nuse"]=use.sum(axis=1); M["D"]=D; M["S"]=S
M["elo"]=np.array(EPOCHS)[elo]; M["ehi"]=np.array(EPOCHS)[ehi]; M["Cmin"]=Cmin; M["Cmax"]=Cmax; M["max_sigmaC"]=maxsC
for i,e in enumerate(EPOCHS): M["C"+str(e)]=C[:,i]; M["sC"+str(e)]=sC[:,i]
M.to_parquet(OUT+"/source_summary.parquet",index=False)
m=(M.nuse>=2)&(M.med_magA>=18)&(M.med_magA<=26.5)&(M.med_magB>=18)&(M.med_magB<=26.5)&(M.med_nn>=1.5)&(M.max_sigmaC<=0.12)&(M.D>=0.35)&(M.S>=6)
P=M[m].copy().sort_values("S",ascending=False).reset_index(drop=True)
say("sources="+str(len(M))+" nuse>=2="+str(int((M.nuse>=2).sum()))+" PASSERS="+str(len(P)))
if len(P): say(P[["lab","ra","dec","nuse","D","S","elo","ehi","med_magA","med_magB","med_nn"]].head(40).to_string())
P.to_csv(OUT+"/screen_passers.csv",index=False)
open(OUT+"/01_log.txt","w").write("\n".join(log)+"\n")
say("DONE01")
