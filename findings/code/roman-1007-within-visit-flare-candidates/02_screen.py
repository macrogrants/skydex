import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json, time
W="work/muse_1007flare"; OUT=W+"/results"
t0=time.time()
def log(s): print("%.1f %s"%(time.time()-t0,s),flush=True)
S=pd.read_parquet(OUT+"/series.parquet")
log("series rows %d"%len(S))
searched=S[(S.ndets==4)&(~S.dup)].reset_index(drop=True)
log("searched (ndet4,nodup) %d  ndet3 %d dup %d"%(len(searched),(S.ndets==3).sum(),S.dup.sum()))
def mats(df):
    M=np.c_[df.magc0,df.magc1,df.magc2,df.magc3].astype(float)
    SN=np.c_[df.snr0,df.snr1,df.snr2,df.snr3].astype(float)
    SH=np.c_[df.sharp0,df.sharp1,df.sharp2,df.sharp3].astype(float)
    EX=np.c_[[bool(v) if not (isinstance(v,float) and np.isnan(v)) else False for v in df.ext0],
             [bool(v) if not (isinstance(v,float) and np.isnan(v)) else False for v in df.ext1],
             [bool(v) if not (isinstance(v,float) and np.isnan(v)) else False for v in df.ext2],
             [bool(v) if not (isinstance(v,float) and np.isnan(v)) else False for v in df.ext3]]
    return M,SN,SH,EX
M,SN,SH,EX=mats(searched)
SIG=np.sqrt((1.0857/np.maximum(SN,1e-6))**2+0.05**2)
NN=searched.nn_dist.values.astype(float)

def screen(M,SN,SH,EX,sign=+1):
    """returns pass mask (n,4) and arrays amp,z,base per k. sign +1 flare, -1 inverted dip."""
    n=len(M); PASS=np.zeros((n,4),bool); AMP=np.full((n,4),np.nan); Z=np.full((n,4),np.nan); BASE=np.full((n,4),np.nan)
    sg=np.sqrt((1.0857/np.maximum(SN,1e-6))**2+0.05**2)
    for k in range(4):
        oth=[j for j in range(4) if j!=k]
        base=np.median(M[:,oth],axis=1)
        amp=sign*(base-M[:,k]) if sign>0 else sign*(M[:,k]-base)
        # flare: amp=base-Mk ; dip: amp=Mk-base  (both sign*(base-Mk) with sign=-1 gives Mk-base) -> unified:
        amp = (base-M[:,k]) if sign>0 else (M[:,k]-base)
        sd=np.sqrt(sg[:,k]**2+np.median(sg[:,oth],axis=1)**2/3.0)
        z=amp/sd
        if sign>0:
            iso=np.all(M[:,oth]>=base[:,None]-0.15,axis=1)
        else:
            iso=np.all(M[:,oth]<=base[:,None]+0.15,axis=1)
        rng=np.max(M[:,oth],axis=1)-np.min(M[:,oth],axis=1)
        p=(amp>=0.30)&(z>=8)&(SN[:,k]>=10)&iso&(rng<=0.30)&(SH[:,k]>=0.3)&(SH[:,k]<=1.3)&(~EX[:,k])
        PASS[:,k]=p; AMP[:,k]=amp; Z[:,k]=z; BASE[:,k]=base
    return PASS,AMP,Z,BASE

def collect(PASS,AMP,Z,BASE,label):
    rows=[]
    idx=np.where(PASS.any(axis=1))[0]
    for i in idx:
        ks=np.where(PASS[i])[0]
        k=int(ks[np.argmax(AMP[i,ks])])
        r=searched.iloc[i]
        rows.append(dict(label=label,sid=int(r.sid),visit=r.visit,vidx=int(r.vidx),filt=r.filt,det=int(r.det),
            ra=float(r.ra),dec=float(r.dec),peak_k=k,amp=float(AMP[i,k]),z=float(Z[i,k]),base_mag=float(BASE[i,k]),
            snr_k=float(SN[i,k]),nn_dist=float(NN[i]),mag_med_all=float(r.mag_med_all),
            expid_k=int(r[f"expid{k}"]),x_k=float(r[f"x{k}"]),y_k=float(r[f"y{k}"]),
            magc0=float(M[i,0]),magc1=float(M[i,1]),magc2=float(M[i,2]),magc3=float(M[i,3])))
    return pd.DataFrame(rows)

PASS,AMP,Z,BASE=screen(M,SN,SH,EX,+1)
real=collect(PASS,AMP,Z,BASE,"real")
real.to_csv(OUT+"/passers_real_all.csv",index=False)
log("real passers all-tier %d"%len(real))
gate=dict(searched=int(len(searched)), real_all=int(len(real)))
if len(real):
    gate["real_headline_tier"]=int(((real.base_mag>=17)&(real.base_mag<=25.5)&(real.nn_dist>=1.0)).sum())
    gate["real_sat_tier"]=int((real.base_mag<17).sum())
    gate["real_base_gt255"]=int((real.base_mag>25.5).sum())
    gate["real_nn_lt1"]=int((real.nn_dist<1.0).sum())
    gate["real_peak_k_counts"]=real.peak_k.value_counts().sort_index().to_dict()
    gate["real_by_filt"]=real.filt.value_counts().to_dict()

PASSi,AMPi,Zi,BASEi=screen(M,SN,SH,EX,-1)
inv=collect(PASSi,AMPi,Zi,BASEi,"inverted"); inv.to_csv(OUT+"/passers_inverted_all.csv",index=False)
log("inverted passers %d"%len(inv))
gate["inverted_all"]=int(len(inv))
if len(inv):
    gate["inverted_headline_tier"]=int(((inv.base_mag>=17)&(inv.base_mag<=25.5)&(inv.nn_dist>=1.0)).sum())
    gate["inverted_peak_k_counts"]=inv.peak_k.value_counts().sort_index().to_dict()

# column shuffle within (visit,det), seed 20261213
rng=np.random.default_rng(20261213)
M2=M.copy(); SN2=SN.copy(); SH2=SH.copy(); EX2=EX.copy()
key=searched.vidx.values.astype(int)*100+searched.det.values.astype(int)
for kk in np.unique(key):
    ii=np.where(key==kk)[0]
    if len(ii)<2: continue
    for c in range(4):
        perm=rng.permutation(ii)
        M2[ii,c]=M[perm,c]; SN2[ii,c]=SN[perm,c]; SH2[ii,c]=SH[perm,c]; EX2[ii,c]=EX[perm,c]
PASSs,AMPs,Zs,BASEs=screen(M2,SN2,SH2,EX2,+1)
shuf=collect(PASSs,AMPs,Zs,BASEs,"colshuffle"); shuf.to_csv(OUT+"/passers_colshuffle_all.csv",index=False)
gate["colshuffle_all"]=int(len(shuf))
if len(shuf):
    gate["colshuffle_headline_tier"]=int(((shuf.base_mag>=17)&(shuf.base_mag<=25.5)&(shuf.nn_dist>=1.0)).sum())
log("colshuffle passers %d"%len(shuf))

# injections
quiet=(np.max(M,axis=1)-np.min(M,axis=1)<0.15)
base_all=np.median(M,axis=1)
sel=np.where(quiet&(base_all>=19)&(base_all<=24))[0][::37][:30000]
log("injection hosts %d"%len(sel))
inj_rows=[]
rng2=np.random.default_rng(20261213)
for A in (0.3,0.5,1.0):
    Ml=M[sel].copy(); SNl=SN[sel].copy()
    kk=rng2.integers(0,4,size=len(sel))
    Ml[np.arange(len(sel)),kk]-=A
    SNl[np.arange(len(sel)),kk]*=(10**(0.4*A))
    Pp,_,_,_=screen(Ml,SNl,SH[sel],EX[sel],+1)
    rec=Pp[np.arange(len(sel)),kk]
    inj_rows.append(dict(A=A,n=int(len(sel)),recovered=int(rec.sum()),frac=float(rec.mean())))
    for lo,hi in [(19,20),(20,21),(21,22),(22,24)]:
        m=(base_all[sel]>=lo)&(base_all[sel]<hi)
        if m.sum(): inj_rows.append(dict(A=A,n=int(m.sum()),recovered=int(rec[m].sum()),frac=float(rec[m].mean()),blo=lo,bhi=hi))
I=pd.DataFrame(inj_rows); I.to_csv(OUT+"/injections.csv",index=False)
gate["injections"]=inj_rows
json.dump(gate,open(OUT+"/screen_counts.json","w"),indent=1,default=str)
log("SCREEN DONE %s"%json.dumps(gate,default=str))
