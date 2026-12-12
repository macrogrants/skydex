import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
TARGETS={
 "NGC1433":dict(dist=9.04,DM=29.78084215237682),
 "NGC3213":dict(dist=21.984,DM=31.710533576897284),
 "NGC7145":dict(dist=23.60,DM=31.864560014850532),
 "PGC028923":dict(dist=27.79,DM=32.21944273388686),
}
err=pd.read_csv("work/muse_satellitehosts/results/err_vs_flux.csv")
def median_err(name,filt,flux):
    s=err[(err.target==name)&(err.filt==filt)]
    if len(s)==0: return np.full_like(np.asarray(flux,dtype=float),20.0)
    lo=s.lo.values; hi=s.hi.values; me=s.median_err.values
    idx=np.clip(np.searchsorted(hi,flux,side="left"),0,len(me)-1)
    return me[idx]
rng=np.random.default_rng(20261212)
rows=[]
N=20000
for name,cfg in TARGETS.items():
    DM=cfg["DM"]; pc_as=cfg["dist"]*1e6/206265.0
    for tier,(rlo,rhi) in [("E",(0.45,3.0)),("M",(0.25,0.45))]:
        Mtrue=rng.uniform(-19,-7,N)
        coltrue=rng.uniform(0.2,2.8,N)
        r50true=np.exp(rng.uniform(np.log(rlo),np.log(rhi),N))
        mag158=Mtrue+DM; mag062=mag158+coltrue
        f158=10**((31.4-mag158)/2.5); f062=10**((31.4-mag062)/2.5)
        e158=median_err(name,"158",f158); e062=median_err(name,"062",f062)
        f158p=f158+rng.normal(0,e158); f062p=f062+rng.normal(0,e062)
        with np.errstate(divide="ignore",invalid="ignore"):
            sn158=np.where(f158p>0,f158p/e158,np.nan); sn062=np.where(f062p>0,f062p/e062,np.nan)
            mag158p=np.where(f158p>0,31.4-2.5*np.log10(np.where(f158p>0,f158p,np.nan)),np.nan)
            mag062p=np.where(f062p>0,31.4-2.5*np.log10(np.where(f062p>0,f062p,np.nan)),np.nan)
            colp=mag062p-mag158p
            cerr=np.sqrt((1.0857*e158/np.where(f158p>0,f158p,np.nan))**2+(1.0857*e062/np.where(f062p>0,f062p,np.nan))**2)
        Mp=mag158p-DM
        rec=(sn158>=8)&(sn062>=5)&(cerr<=0.40)&(colp>=0.0)&(colp<=3.0)&(Mp>=-19.0)&(Mp<=-9.0)
        # size assumed measured=true (in tier by construction); ell/is_extended assumed pass (stated upper bound)
        r50pc=r50true*pc_as
        inwin=(Mtrue>=-19)&(Mtrue<=-9)
        rows.append(dict(target=name,tier=tier,n=N,rec_inwin_n=int((rec&inwin).sum()),rec_inwin_frac=float((rec&inwin).sum()/inwin.sum()),n_inwin=int(inwin.sum())))
        for lab,lo_,hi_ in [("M[-19,-13]",-19,-13),("M[-13,-11]",-13,-11),("M[-11,-9]",-11,-9),("M[-9,-7]",-9,-7)]:
            m=(Mtrue>=lo_)&(Mtrue<hi_)
            rows.append(dict(target=name,tier=tier,n=int(m.sum()),rec_inwin_n=np.nan,rec_inwin_frac=float(rec[m].mean()) if m.sum() else np.nan,n_inwin=int(m.sum()),magbin=lab))
        for lab,lo_,hi_ in [("r50pc<100",0,100),("r50pc100-300",100,300),("r50pc>300",300,1e9)]:
            m=inwin&(r50pc>=lo_)&(r50pc<hi_)
            rows.append(dict(target=name,tier=tier,n=int(m.sum()),rec_inwin_n=np.nan,rec_inwin_frac=float(rec[m].mean()) if m.sum() else np.nan,n_inwin=int(m.sum()),magbin=lab))
        print(name,tier,"inwin rec frac",rows[-4]["rec_inwin_frac"],flush=True)
out=pd.DataFrame(rows)
out.to_csv("work/muse_satellitehosts/results/injection.csv",index=False)
print(out.to_string())
print("done inject (catalogue-level, size assumed perfect; NOT pixel injection)")
