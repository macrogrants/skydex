import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
SEED=20261212; rng=np.random.default_rng(SEED)
cent=pd.read_csv("work/muse_clusterLF/results/clusters_final.csv")
real=pd.read_csv("work/muse_clusteraz/results/harmonics_real.csv")
# primary annulus 90-180, valid coverage>=0.80, real centres only
valid=real[(real.kind=="real")&(real.r0==90)&(real.r1==180)&(real.m==1)&(real["cov"]>=0.80)&(~real.cid.str.contains("parent"))]
print("injection clusters (90-180 cov>=0.80):",len(valid)); print(valid[["prog","cid","N","cov"]].to_string())
rows=[]
for prog in [1049,1061,1062,1084]:
    df=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
    ra=df.ra.values.astype(float); dec=df.dec.values.astype(float)
    g=valid[valid.prog==prog]
    for _,c in g.iterrows():
        ra0,dec0=float(c.ra0),float(c.dec0); cd=np.cos(np.radians(dec0))
        x=(ra-ra0)*cd*3600.0; y=(dec-dec0)*3600.0; r=np.hypot(x,y); phi=np.arctan2(y,x)
        sel=(r>=90)&(r<180); base_phi=phi[sel]; n0=int(sel.sum())
        for ninj in [20,50,100,200]:
            for t in range(10):
                phi0=rng.uniform(-np.pi,np.pi); half=np.radians(30)
                u=rng.uniform(0,1,ninj); rinj=np.sqrt(90**2+u*(180**2-90**2))
                pinj=phi0+rng.uniform(-half,half,ninj)
                allphi=np.concatenate([base_phi,pinj]); N=len(allphi)
                for m in (1,2):
                    a=2*np.mean(np.cos(m*allphi)); b=2*np.mean(np.sin(m*allphi)); A=float(np.hypot(a,b)); sig=float(np.sqrt(2/N))
                    rows.append(dict(prog=prog,cid=c.cid,ninj=ninj,trial=t,phi0_deg=float(np.degrees(phi0)%360),m=m,N0=n0,N=N,A=A,S=A/sig,recovered=int(A/sig>=5)))
    del df
out=pd.DataFrame(rows); out.to_csv("work/muse_clusteraz/results/injections.csv",index=False)
print(out.groupby(["ninj","m"]).recovered.agg(["mean","count"]).to_string())
print(out.groupby(["ninj","m"]).A.median().to_string())
