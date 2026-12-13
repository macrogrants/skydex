import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
ROOT=os.getcwd(); OUT=ROOT+"/work/muse_kepcolvar/results"
log=[]
def say(s): print(s,flush=True); log.append(str(s))
rng=np.random.default_rng(20261213)
M=pd.read_parquet(OUT+"/source_summary.parquet")
EP=[0,1,2]
C=M[["C0","C1","C2"]].values; sC=M[["sC0","sC1","sC2"]].values
magA=np.column_stack([M["magA"+str(e)].values for e in EP]); magB=np.column_stack([M["magB"+str(e)].values for e in EP])
use=np.isfinite(C)
elig=(M.nuse.values>=2)&(M.med_magA.values>=18)&(M.med_magA.values<=26.5)&(M.med_magB.values>=18)&(M.med_magB.values<=26.5)&(M.med_nn.values>=1.5)&(M.max_sigmaC.values<=0.12)
def screen(Cx):
    with np.errstate(all="ignore"):
        u=np.isfinite(Cx); D=np.nanmax(np.where(u,Cx,np.nan),axis=1)-np.nanmin(np.where(u,Cx,np.nan),axis=1)
        elo=np.argmin(np.where(u,Cx,np.inf),axis=1); ehi=np.argmax(np.where(u,Cx,-np.inf),axis=1)
    sigD=np.sqrt(sC[np.arange(len(Cx)),elo]**2+sC[np.arange(len(Cx)),ehi]**2); S=D/sigD
    return elig&(u.sum(axis=1)>=2)&(D>=0.35)&(S>=6),D,S
real,Dreal,Sreal=screen(C); say("real passers "+str(int(real.sum())))
bins=np.floor(M.med_magA.values*2)/2
def permute_within(values2d):
    out=values2d.copy()
    for b in np.unique(bins[elig]):
        idx=np.where(elig&(bins==b))[0]
        if len(idx)<2: continue
        perm=rng.permutation(idx); out[idx]=values2d[perm]
    return out
scr=[]
for r in range(5):
    Cp=permute_within(C); m,_,_=screen(Cp); scr.append(int(m.sum())); say("scramble "+str(r)+" passers "+str(scr[-1]))
ws=[]
for r in range(5):
    magBp=magB.copy()
    for b in np.unique(bins[elig]):
        idx=np.where(elig&(bins==b))[0]
        if len(idx)<2: continue
        donor=rng.permutation(idx)
        for j,i in enumerate(idx):
            d=donor[j]
            same=np.all(use[d]==use[i])
            if same: magBp[i]=magB[d]
            else: magBp[i]=np.nan
    Cp=magA-magBp; Cp[~use]=np.nan
    m,_,_=screen(Cp); ws.append(int(m.sum())); say("wrongstar "+str(r)+" passers "+str(ws[-1]))
inj_rows=[]
idx_elig=np.where(elig&(M.nuse.values>=2))[0]
for delta in [0.30,0.50,0.80]:
    picks=rng.choice(idx_elig,size=min(2000,len(idx_elig)),replace=False)
    ok=0
    for i in picks:
        u=np.where(use[i])[0]; e0=u[0]
        Cx=C[i].copy(); Cx[e0]=Cx[e0]+delta
        with np.errstate(all="ignore"):
            elo=int(np.nanargmin(np.where(use[i],Cx,np.nan))); ehi=int(np.nanargmax(np.where(use[i],Cx,np.nan)))
        D=Cx[ehi]-Cx[elo]; sigD=np.sqrt(sC[i,elo]**2+sC[i,ehi]**2); S=D/sigD
        if D>=0.35 and S>=6 and use[i].sum()>=2: ok+=1
    inj_rows.append(dict(delta=delta,n=len(picks),rec=ok,frac=ok/max(len(picks),1)))
    say("inj delta "+str(delta)+" rec "+str(ok)+"/"+str(len(picks)))
# split-half for passers using detection-level kept table
P=pd.read_csv(OUT+"/screen_passers.csv") if os.path.exists(OUT+"/screen_passers.csv") else pd.DataFrame()
DK=pd.read_parquet(OUT+"/audit_kept.parquet")
def medmag(ra,dec,ep,fi,parity):
    h=DK[(DK.epoch==ep)&(DK.filt==fi)&((DK.ord%2)==parity)]
    d2=((h.ra_psf.values-ra)*np.cos(np.radians(dec)))**2+(h.dec_psf.values-dec)**2
    h=h[np.sqrt(d2)*3600<0.5]
    return (float(np.median(h.mag.values)),len(h)) if len(h) else (np.nan,0)
rows=[]
for _,p in P.iterrows():
    elo=int(p.elo); ehi=int(p.ehi); rec="untestable"; dh=[np.nan,np.nan]
    for hi,par in enumerate([1,0]):
        a_lo,n1=medmag(p.ra,p.dec,elo,"f062",par); b_lo,n2=medmag(p.ra,p.dec,elo,"f158",par)
        a_hi,n3=medmag(p.ra,p.dec,ehi,"f062",par); b_hi,n4=medmag(p.ra,p.dec,ehi,"f158",par)
        if min(n1,n2,n3,n4)>=2:
            dh[hi]=abs((a_hi-b_hi)-(a_lo-b_lo))
    if np.isfinite(dh).all(): rec="PASS" if min(dh)>=0.5*p.D else "FAIL"
    rows.append(dict(lab=int(p.lab),D704=float(p.D),D_half_odd=dh[0],D_half_even=dh[1],split=rec))
pd.DataFrame(rows).to_csv(OUT+"/split_half.csv",index=False)
pd.DataFrame(inj_rows).to_csv(OUT+"/injections.csv",index=False)
open(OUT+"/02_log.txt","w").write("\n".join(log)+"\n")
say("DONE02 real="+str(int(real.sum()))+" scramble="+str(scr)+" wrongstar="+str(ws))
