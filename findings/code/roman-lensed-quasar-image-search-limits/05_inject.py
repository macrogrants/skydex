import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_lensedqso")
from importlib import import_module
F=import_module("03_finder")
rng=np.random.default_rng(7)
CONTRAST=F.CONTRAST; ABSCUT={"f062":1.0,"f106":0.45,"f129":0.30}
rows=[]
for prog in ["1062","1084","1049"]:
    lens=pd.read_csv(f"work/muse_lensedqso/lens_{prog}.csv",low_memory=False)
    imgs=pd.read_csv(f"work/muse_lensedqso/images_{prog}.csv",low_memory=False)
    sel=lens.sample(n=min(250,len(lens)),random_state=11).reset_index(drop=True)
    fake=[]; truth=[]
    poolC={b:g.C.to_numpy() for b,g in imgs.groupby("B")}
    for li,L in sel.iterrows():
        B=L.B; 
        for trial in range(1):
            # draw colour satisfying absolute + contrast
            for _ in range(50):
                c=rng.choice(poolC[B])
                if c<=ABSCUT[B] and c<=L.C-CONTRAST[B]: break
            else: continue
            rho_in=rng.uniform(0.6,1.4); ratio=rng.uniform(1.0,2.0); rho_out=min(rho_in*ratio,2.9)
            th=rng.uniform(0,2*np.pi); dev=rng.uniform(-15,15)
            th2=th+np.pi+np.radians(dev)
            mag_out=rng.uniform(22,25.5); fr_true=(rho_out/rho_in)*10**rng.normal(0,0.2); fr_true=min(fr_true,9.0)
            mag_in=mag_out-2.5*np.log10(fr_true)
            cosd=np.cos(np.radians(L.dec))
            for tag,rho,ang,mag,cc in [("out",rho_out,th,mag_out,c),("in",rho_in,th2,mag_in,c+rng.normal(0,0.05))]:
                dra=rho*np.cos(ang); ddec=rho*np.sin(ang)
                ra=L.ra+dra/3600/cosd; dec=L.dec+ddec/3600
                f2=10**((31.4-mag)/2.5); e2=f2/rng.uniform(12,40)
                fake.append(dict(ra=ra,dec=dec,C=cc,eC=rng.uniform(0.04,0.13),B=B,mag158_f2=mag,f2_f158=f2,e2_f158=e2,sn158f2=f2/e2,prog=prog,cell=L.cell,synth_lens=int(li),synth_tag=tag))
            truth.append(dict(prog=prog,lens_sel=int(li),lens_ra=L.ra,lens_dec=L.dec,B=B,Ctrue=c,mag_out=mag_out,mag_in=mag_in,rho_in=rho_in,rho_out=rho_out))
    fake=pd.DataFrame(fake); truth=pd.DataFrame(truth)
    # run finder only on sel lenses, pool = real images + fake (fake may collide with real pool but positions random-ish)
    pool=pd.concat([imgs.assign(synth_lens=-1,synth_tag="real"),fake],ignore_index=True)
    sel2=sel.copy(); sel2["prog"]=prog
    res=F.find_pairs(sel2,pool,mode="real")
    rec=set(res.lens_idx.unique()) if len(res) else set()
    truth["recovered"]=truth.lens_sel.isin(rec)
    truth["mag_bin"]=pd.cut(truth.mag_out,[22,23,24,25,25.5])
    print(prog,"trials",len(truth),"recovered",truth.recovered.sum(),flush=True)
    print(truth.groupby("mag_bin",observed=True).recovered.agg(["sum","count","mean"]).to_string(),flush=True)
    rows.append(truth)
pd.concat(rows).to_csv("work/muse_lensedqso/injection_recovery.csv",index=False)
print(pd.concat(rows).groupby("prog").recovered.agg(["sum","count","mean"]).to_string())
