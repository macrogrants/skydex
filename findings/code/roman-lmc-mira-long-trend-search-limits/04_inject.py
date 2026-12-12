import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"work/muse_lmcmira")
par=pd.read_parquet(os.path.join(OUT,"parent.parquet"))
st=pd.read_csv(os.path.join(OUT,"ensemble_stats.csv"))
smap={(r.det,int(r.magbin)):(r.med21,r.sig21,r.med20,r.med21ap) for r in st.itertuples()}
par=par[np.isfinite(par.magE0)&np.isfinite(par.magE1)&np.isfinite(par.magE2)&np.isfinite(par.magE1ap)&np.isfinite(par.magE2ap)].reset_index(drop=True)
bins=np.array([13.5,16.0,17.0,18.0,18.5,1e9]); par["magbin"]=np.clip(np.digitize(par.mean1018.values,bins)-1,0,4)
med21=np.array([smap.get((d,int(b)),(np.nan,)*4)[0] for d,b in zip(par.det,par.magbin)])
sig21=np.array([smap.get((d,int(b)),(np.nan,)*4)[1] for d,b in zip(par.det,par.magbin)])
med20=np.array([smap.get((d,int(b)),(np.nan,)*4)[2] for d,b in zip(par.det,par.magbin)])
medap=np.array([smap.get((d,int(b)),(np.nan,)*4)[3] for d,b in zip(par.det,par.magbin)])
ok=np.isfinite(med21)&np.isfinite(sig21); par=par[ok].reset_index(drop=True); med21,sig21,med20,medap=med21[ok],sig21[ok],med20[ok],medap[ok]
t=np.array([61353.9264,61361.81953,61374.41738]); rng=np.random.default_rng(20261212)
rows=[]; N=2000
for P in [100.,200.,400.,800.]:
    for A in [0.30,0.50,0.80,1.20]:
        idx=rng.integers(0,len(par),N); ph=rng.random(N)
        off=A*np.sin(2*np.pi*(t[None,:]/P+ph[:,None]))
        m0=par.magE0.values[idx]+off[:,0]; m1=par.magE1.values[idx]+off[:,1]; m2=par.magE2.values[idx]+off[:,2]
        d21=(m2-m1)-med21[idx]; d20=(m2-m0)-med20[idx]; dap=(par.d21ap.values[idx]+(off[:,2]-off[:,1]))-medap[idx]+medap[idx]-medap[idx]
        dap=(par.magE2ap.values[idx]+off[:,2]-par.magE1ap.values[idx]-off[:,1])-medap[idx]
        v1=(np.abs(d21)>=0.25)&(np.abs(d21)/sig21[idx]>=6)&(np.sign(dap)==np.sign(d21))&(np.abs(dap)>=0.5*np.abs(d21))
        v2=(np.sign(d20)==np.sign(d21))&(np.abs(d20)>=0.20)
        rows.append(dict(P_d=P,A_semi_mag=A,n=N,frac_V1=float(v1.mean()),frac_V1V2=float((v1&v2).mean())))
        print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv(os.path.join(OUT,"injections.csv"),index=False)
print("DONE inj")
