import os, json
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
OUT="./work/muse_orionvars"; W="./work/irvar"
rng=np.random.default_rng(20261212)
st=pd.read_parquet(os.path.join(OUT,"groups.parquet")); q=st[st.quality].copy()
ix=pd.read_csv(os.path.join(OUT,"orion_exposures_index.csv"))
d=pd.read_parquet(os.path.join(W,"master","orion_det.parquet"),columns=["cid","fi","psf_flux","psf_flux_err","psf_flags","image_flags"])
d["filt"]=ix.filt.values[d.fi.values]
d["snr"]=d.psf_flux.values/d.psf_flux_err.values; d["mag"]=31.4-2.5*np.log10(np.where(d.psf_flux.values>0,d.psf_flux.values,np.nan))
d["usable"]=(d.psf_flags.values==0)&np.isfinite(d.psf_flux.values)&(d.psf_flux.values>0)&(d.snr.values>=5)
u=d[d.usable].merge(q[["cid","filt","medmag"]],on=["cid","filt"],how="inner")
u["dev"]=u.mag.values-u.medmag.values; u["bin"]=np.floor(u.medmag.values)
pools={(f,b):g.dev.values for (f,b),g in u.groupby(["filt","bin"])}
print("pools",{k:len(v) for k,v in list(pools.items())[:5]},"groups",len(q),flush=True)
res=[]
qn=q.n.values; qf=q.filt.values; qb=np.floor(q.medmag.values).astype(int); qsig=q.sigma_pair.values; q1028=q.has1028.values
for s in range(3):
    pas=0; pas1028=0; by={}
    for i in range(len(q)):
        pool=pools.get((qf[i],qb[i]))
        if pool is None or not np.isfinite(qsig[i]): continue
        dev=rng.choice(pool,size=int(qn[i]),replace=True)
        dm=dev.max()-dev.min()
        if dm>=0.5 and dm>=6*qsig[i]:
            pas+=1; by[qf[i]]=by.get(qf[i],0)+1
            if q1028[i]: pas1028+=1
    res.append({"bootstrap":s,"pass":pas,"pass_has1028":pas1028,"by_filt":by}); print(res[-1],flush=True)
json.dump({"bootstrap":res,"real_pass":int(st["pass"].sum()),"n_quality":int(len(q))},open(os.path.join(OUT,"bootstrap_summary.json"),"w"),indent=1)
print("DONE")
