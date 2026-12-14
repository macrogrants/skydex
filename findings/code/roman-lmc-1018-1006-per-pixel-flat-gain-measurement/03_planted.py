"""muse_lmcflatpix 03_planted: planted per-pixel gain recovery (RULES frozen).
Group (1006,F146,wfi07); plant = clipped Gaussian per-pixel pattern,
centred, RMS exactly 0.01 (rng 20261214). Re-stacks its selected frames
real vs data*(1+P) in one pass (same masks; clips recomputed per version),
compares D=mean_planted-mean_real to P over pixels valid (>=3) in both."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys
sys.path.insert(0,"code/muse_lmcflatpix")
import numpy as np, pandas as pd
import importlib.util
spec=importlib.util.spec_from_file_location("st01","code/muse_lmcflatpix/01_stack.py")
st=importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
os.chdir(st.ROOT)
rng=np.random.default_rng(20261214)
P=rng.standard_normal((4088,4088)).astype(np.float32)
P=np.clip(P,-5,5); P=P-P.mean(); P=(P/np.sqrt(np.mean(P.astype(np.float64)**2))*0.01).astype(np.float32)
man=pd.read_csv("work/muse_lmcflatpix/sample_flatpix.csv",dtype={"exp":str})
g=man[(man.prog==1006)&(man.filt=="F146")].sort_values("start")
det="wfi07"; H=W=4088
sums={k:np.zeros((H,W),dtype=np.float32) for k in ("real","plant")}
cnts={k:np.zeros((H,W),dtype=np.int16) for k in ("real","plant")}
n_ok=0
for r in g.to_dict("records"):
    exp=str(r["exp"])
    a,bx,by,status,bq=st.plane_lookup(exp,det,"F146")
    if status!="OK" or (bq not in ("","nan","NaN")): continue
    for name,plant in (("real",None),("plant",P)):
        f,frac0,frac_clip,ncat=st.load_f(1006,exp,det,"F146",plant=plant)
        if frac0<0.10: continue
        v=np.isfinite(f); sums[name]+=np.where(v,f,0.0).astype(np.float32); cnts[name]+=v
        del f,v
    n_ok+=1
    print("frame",exp,"ok",n_ok,flush=True)
def meanmap(k):
    out=np.full((H,W),np.nan,dtype=np.float32)
    np.divide(sums[k],cnts[k],out=out,where=cnts[k]>0); return out
MR=meanmap("real"); MP=meanmap("plant")
mask=(cnts["real"]>=3)&(cnts["plant"]>=3)
D=(MP-MR).astype(np.float64); Pv=P[mask].astype(np.float64); Dv=D[mask]
ok=np.isfinite(Dv)&np.isfinite(Pv); Pv,Dv=Pv[ok],Dv[ok]
corr=float(np.corrcoef(Pv,Dv)[0,1]) if len(Pv)>2 else np.nan
rmsD=float(np.sqrt(np.mean(Dv**2))); rmsP=float(np.sqrt(np.mean(Pv**2)))
ratio=rmsD/rmsP if rmsP>0 else np.nan
passed=bool(np.isfinite(corr) and corr>=0.9 and 0.5<=ratio<=2.0)
# null plant: D identically 0 by construction (stated in RULES)
row=dict(prog=1006,filt="F146",det=det,plant_rms_target=0.01,n_frames=n_ok,
         n_valid=int(ok.sum()),corr_D_P=corr,rms_D=rmsD,rms_P_valid=rmsP,ratio=ratio,
         verdict="PASS" if passed else "FAIL",null_plant="P=0 gives D=0 identically (operative null is roll-shuffle C1)")
pd.DataFrame([row]).to_csv("work/muse_lmcflatpix/planted.csv",index=False)
sl=np.s_[1532:2556,1532:2556]
np.savez_compressed("work/muse_lmcflatpix/planted_maps.npz",P=P[sl],D=D[sl].astype(np.float32),real=MR[sl],plant=MP[sl],mask=mask[sl])
txt=(f"planted group 1006 F146 {det}: frames {n_ok}, valid px {int(ok.sum())}\n"
     f"corr(D,P)={corr:.5f} RMS(D)={rmsD:.6f} RMS(P_valid)={rmsP:.6f} ratio={ratio:.4f} verdict={'PASS' if passed else 'FAIL'}\n"
     f"null plant P=0: D=0 identically by construction (stated; operative null is C1 roll-shuffle)\n")
open("work/muse_lmcflatpix/planted_report.txt","w").write(txt); print(txt)
