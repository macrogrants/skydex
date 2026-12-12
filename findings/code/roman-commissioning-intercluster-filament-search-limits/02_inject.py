import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
# reuse measure logic (copy, simplified: coverage precomputed on original tree; injected axis validity from original)
def measure(P,keep,O,u,L):
    perp=np.array([-u[1],u[0]]); rel=P-O; s=rel@u+L/2.0; t=rel@perp; f=s/L
    def cnt(f0,f1,t0,t1):
        return int((keep&(f>=f0)&(f<=f1)&(t>=t0)&(t<=t1)).sum())
    Nb=cnt(0.30,0.70,-60,60); Np=cnt(0.30,0.70,210,330); Nm=cnt(0.30,0.70,-330,-210)
    mu=0.5*(Np+Nm); exc=Nb-mu; S=exc/np.sqrt(mu) if mu>0 else 0.0
    return Nb,mu,exc,S
rows=[]
rng=np.random.default_rng(20261212)
for pi in range(1,5):
    z=np.load(f"work/muse_filaments/work_pair{pi}.npz")
    P=z["P"]; keep=z["keep_masked"]; A=z["A"]; B=z["B"]; L=float(z["L"]); O=z["O"]
    u=(B-A)/L; ang=np.arctan2(u[1],u[0])+np.radians(45); uu=np.array([np.cos(ang),np.sin(ang)]); perp=np.array([-uu[1],uu[0]])
    Nb0,mu0,exc0,S0=measure(P,keep,O,uu,L)
    print(f"pair{pi} injaxis baseline Nb={Nb0} mu={mu0:.1f} S={S0:.2f}",flush=True)
    for ninj in [25,50,100,200,400]:
        for tr in range(20):
            f=rng.uniform(0.30,0.70,ninj); ss=(f*L-L/2.0); tt=rng.normal(0,30,ninj)
            Pinj=O+np.outer(ss,uu)+np.outer(tt,perp)
            dA=np.hypot(Pinj[:,0]-A[0],Pinj[:,1]-A[1]); dB=np.hypot(Pinj[:,0]-B[0],Pinj[:,1]-B[1])
            keepinj=(dA>180)&(dB>180)
            Pall=np.vstack([P,Pinj]); kall=np.concatenate([keep,keepinj])
            Nb,mu,exc,S=measure(Pall,kall,O,uu,L)
            rows.append(dict(pair=pi,ninj=ninj,trial=tr,Nb=Nb,mu=mu,excess=exc,S=S,recovered=bool(S>=5 and exc>=20),exc_over_ninj=exc/ninj))
    os.remove(f"work/muse_filaments/work_pair{pi}.npz")
df=pd.DataFrame(rows); df.to_csv("work/muse_filaments/results/injections.csv",index=False)
print(df.groupby(["ninj"]).recovered.agg(["mean","count"]).to_string())
print(df.groupby(["pair","ninj"]).recovered.mean().to_string())
