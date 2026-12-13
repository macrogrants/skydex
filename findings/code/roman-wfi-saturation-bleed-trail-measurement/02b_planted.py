import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from estimator import profiles, all_lengths
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_satbleed/"
S=pd.read_csv(W+"exposures_selected.csv", dtype={"prog":str,"exp":str})
r0=S.iloc[0]; prog,exp,filt=str(r0.prog),str(r0.exp),str(r0.filt)
key="roman/public/%s/L2/%s_wfi01_%s_cal.asdf"%(prog,exp,filt)
print("planted image",key,flush=True)
arr,meta=read_cal(key,names=("data",),nchunk=3)
data=arr["data"].astype(float); njy=float(meta["njy_per_pix"])
fin=data[np.isfinite(data)]; sky=float(np.median(fin)); sig=float(1.4826*np.median(np.abs(fin-sky)))
sig_njy=sig*njy
print(f"sky={sky*njy:.3f} nJy/pix sigma={sig_njy:.3f} nJy/pix njy_per_pix={njy}",flush=True)
# catalogue positions in this det-exp for empty-spot choice
f=f"{ROOT}/work/transients/cat/{prog}/{exp}_{filt}.parquet"
t=pd.read_parquet(f,columns=["det","x_psf","y_psf"]); t=t[(t.det==1)&np.isfinite(t.x_psf)&np.isfinite(t.y_psf)]
tree=cKDTree(np.c_[t.x_psf,t.y_psf])
rng=np.random.default_rng(20261213); centres=[]
tries=0
while len(centres)<6 and tries<5000:
    tries+=1; px,py=rng.uniform(300,3788,2)
    if tree.query([px,py],k=1)[0]>=40: centres.append((float(px),float(py)))
print("empty centres",centres,flush=True)
rows=[]
combos=[(30,50),(80,50),(150,50),(250,50),(30,200),(80,200),(150,200),(250,200)]
for ci,(px,py) in enumerate(centres[:3]):
    cx,cy=int(round(px)),int(round(py))
    base=(data[cy-260:cy+261,cx-260:cx+261]-sky)*njy
    mask=np.zeros((521,521),bool)
    for (L,amp) in combos:
        st=base.copy()
        a_njy=amp*sig_njy
        st[260+1:260+L+1,260]+=a_njy
        profs=profiles(st,mask); lens=all_lengths(profs,sig_njy)
        exp_len=max(L-8,0)
        rows.append(dict(centre=ci,x=px,y=py,L=L,amp_sig=amp,expected_len_beyond8=exp_len,
                         rec_5=lens["len_yp_5"],rec_20=lens["len_yp_20"],rec_100=lens["len_yp_100"],
                         rec_ym20=lens["len_ym_20"],rec_xp20=lens["len_xp_20"]))
        print(rows[-1],flush=True)
D=pd.DataFrame(rows); D.to_csv(W+"planted.csv",index=False)
# expected: amp50: rec5=rec20=expected, rec100=0. amp200: all three = expected (200>100*sqrt3=173)
ok=[]
for r in D.itertuples():
    if r.amp_sig==50: ok.append((r.rec_5==r.expected_len_beyond8)&(r.rec_20==r.expected_len_beyond8)&(r.rec_100==0))
    else: ok.append((r.rec_5==r.expected_len_beyond8)&(r.rec_20==r.expected_len_beyond8)&(r.rec_100==r.expected_len_beyond8))
ok=np.array(ok)
print(f"planted exact-recovery fraction: {ok.mean():.3f} ({ok.sum()}/{len(ok)})")
open(W+"planted_summary.txt","w").write(f"planted exact-recovery fraction: {ok.mean():.3f} ({ok.sum()}/{len(ok)})\n"+"nJy_per_pix=%r sigma_pix_nJy=%r sky_nJy=%r image=%s\n"%(njy,sig_njy,sky*njy,key))
