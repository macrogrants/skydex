import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Amendment A1 control: RESIDUAL column shuffle (see RULES.md A1). Gates unchanged.
import numpy as np, pandas as pd, json, time
W="work/muse_1007flare"; OUT=W+"/results"; t0=time.time()
def log(s): print("%.1f %s"%(time.time()-t0,s),flush=True)
S=pd.read_parquet(OUT+"/series.parquet")
searched=S[(S.ndets==4)&(~S.dup)].reset_index(drop=True)
del S
def mats(df):
    M=np.c_[df.magc0,df.magc1,df.magc2,df.magc3].astype(float)
    SN=np.c_[df.snr0,df.snr1,df.snr2,df.snr3].astype(float)
    SH=np.c_[df.sharp0,df.sharp1,df.sharp2,df.sharp3].astype(float)
    EX=np.zeros(M.shape,bool)
    for k in range(4):
        col=df[f"ext{k}"].values
        EX[:,k]=[bool(v) if not (isinstance(v,float) and np.isnan(v)) else False for v in col]
    return M,SN,SH,EX
M,SN,SH,EX=mats(searched)
NN=searched.nn_dist.values.astype(float)
def screen(M,SN,SH,EX):
    n=len(M); PASS=np.zeros((n,4),bool); AMP=np.full((n,4),np.nan); Z=np.full((n,4),np.nan); BASE=np.full((n,4),np.nan)
    sg=np.sqrt((1.0857/np.maximum(SN,1e-6))**2+0.05**2)
    for k in range(4):
        oth=[j for j in range(4) if j!=k]
        base=np.median(M[:,oth],axis=1); amp=base-M[:,k]
        sd=np.sqrt(sg[:,k]**2+np.median(sg[:,oth],axis=1)**2/3.0); z=amp/sd
        iso=np.all(M[:,oth]>=base[:,None]-0.15,axis=1)
        rng=np.max(M[:,oth],axis=1)-np.min(M[:,oth],axis=1)
        PASS[:,k]=(amp>=0.30)&(z>=8)&(SN[:,k]>=10)&iso&(rng<=0.30)&(SH[:,k]>=0.3)&(SH[:,k]<=1.3)&(~EX[:,k])
        AMP[:,k]=amp; Z[:,k]=z; BASE[:,k]=base
    return PASS,AMP,Z,BASE
# residual shuffle within (visit,det): own median + donor residual per column
rng=np.random.default_rng(20261213)
own_med=np.median(M,axis=1,keepdims=True); RES=M-own_med
M2=np.empty_like(M); SN2=np.empty_like(SN); SH2=np.empty_like(SH); EX2=np.empty_like(EX)
key=searched.vidx.values.astype(int)*100+searched.det.values.astype(int)
for kk in np.unique(key):
    ii=np.where(key==kk)[0]
    if len(ii)<2:
        M2[ii]=M[ii]; SN2[ii]=SN[ii]; SH2[ii]=SH[ii]; EX2[ii]=EX[ii]; continue
    for c in range(4):
        perm=rng.permutation(ii)
        M2[ii,c]=own_med[ii,0]+RES[perm,c]
        SN2[ii,c]=SN[perm,c]; SH2[ii,c]=SH[perm,c]; EX2[ii,c]=EX[perm,c]
PASS,AMP,Z,BASE=screen(M2,SN2,SH2,EX2)
idx=np.where(PASS.any(axis=1))[0]
head=0; rows=[]
for i in idx:
    ks=np.where(PASS[i])[0]; k=int(ks[np.argmax(AMP[i,ks])])
    ishead = (17.0<=BASE[i,k]<=25.5) and (NN[i]>=1.0)
    head+=bool(ishead)
    rows.append(dict(sid=int(searched.sid.values[i]),peak_k=k,amp=float(AMP[i,k]),z=float(Z[i,k]),base_mag=float(BASE[i,k]),headline=bool(ishead)))
pd.DataFrame(rows).to_csv(OUT+"/passers_reshuffle_all.csv",index=False)
out=dict(reshuffle_all=int(len(idx)),reshuffle_headline=int(head))
# passer distributions (real, from 02 output)
real=pd.read_csv(OUT+"/passers_real_all.csv")
out["real_amp_quantiles"]=np.percentile(real.amp,[0,25,50,75,100]).tolist()
out["real_z_quantiles"]=np.percentile(real.z,[0,25,50,75,100]).tolist()
out["real_base_quantiles"]=np.percentile(real.base_mag,[0,25,50,75,100]).tolist()
out["real_headline_by_basebin"]={str(k):int(v) for k,v in pd.cut(real[(real.base_mag>=17)&(real.base_mag<=25.5)&(real.nn_dist>=1.0)].base_mag,[17,19,20,21,22,23,24,25.5]).value_counts().sort_index().items()}
json.dump(out,open(OUT+"/reshuffle_counts.json","w"),indent=1,default=str)
log("RESHUFFLE DONE %s"%out)
