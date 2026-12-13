import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
root="."; W=f"{root}/work/muse_eclipticpm"
assert float(open("/proc/loadavg").read().split()[0])<48
def mad_sig(x):
    x=np.asarray(x); m=np.nanmedian(x); return 1.4826*np.nanmedian(np.abs(x-m))
def mover_minsep(ra,dec,refmjd,prog):
    try: T=pd.read_csv(f"{root}/work/muse_gaiadr4sso/tracklets.csv")
    except Exception: return np.full(len(ra),np.nan)
    T=T[T.prog==prog]
    if len(T)==0: return np.full(len(ra),np.nan)
    # propagate: rate as/hr -> deg per day
    dt=(refmjd-T.mjd_utc.values)*1.0
    pra=T.ra_deg.values + (T.rateE_as_h.values*24*dt/3600.0)/np.maximum(np.cos(np.deg2rad(T.dec_deg.values)),0.2)
    pdec=T.dec_deg.values + (T.rateN_as_h.values*24*dt/3600.0)
    # tangent plane about each cluster approx via cos dec scale on ra diff
    dra=(ra[:,None]-pra[None,:])*np.cos(np.deg2rad(dec[:,None]))
    ddec=dec[:,None]-pdec[None,:]
    sep=np.sqrt(dra**2+ddec**2)*3600.0
    return sep.min(axis=1)

def fit(kind):
    d=pd.read_parquet(f"{W}/detections_{kind}.parquet")
    cl=pd.read_parquet(f"{W}/clusters_{kind}.parquet")
    abcol="ab_use" if "ab_use" in cl else "abmed"
    cl=cl.set_index("id")
    # epoch means
    g=d.groupby(["id","epoch"])
    em=g.agg(mx=("xic","mean"),my=("etac","mean"),mmjd=("mjd","mean"),n=("xic","size")).reset_index()
    piv=em.pivot(index="id",columns="epoch")
    idx=piv.index
    mx0=piv[("mx",0)].values; mx1=piv[("mx",1)].values; my0=piv[("my",0)].values; my1=piv[("my",1)].values
    t0=piv[("mmjd",0)].values; t1=piv[("mmjd",1)].values
    dt_yr=(t1-t0)/365.25
    pmE=(mx1-mx0)*1000.0/dt_yr; pmN=(my1-my0)*1000.0/dt_yr  # arcsec->mas
    n0=piv[("n",0)].values; n1=piv[("n",1)].values
    # residuals about epoch mean for sigma model
    d2=d.join(em.set_index(["id","epoch"])[["mx","my"]],on=["id","epoch"])
    d2["rx"]=(d2.xic-d2.mx)*1000.0; d2["ry"]=(d2.etac-d2.my)*1000.0
    abmap=cl[abcol].to_dict(); d2["ab_bin"]=np.floor(d2.id.map(abmap).values*2)/2.0
    bins=sorted(d2.ab_bin.dropna().unique())
    sig={}
    gx=mad_sig(d2.rx.values); gy=mad_sig(d2.ry.values)
    for b in bins:
        s=d2[d2.ab_bin==b]
        if len(s)>=200: sig[b]=(np.clip(mad_sig(s.rx.values),2,60),np.clip(mad_sig(s.ry.values),2,60),len(s))
        else: sig[b]=(np.clip(gx,2,60),np.clip(gy,2,60),len(s))
    print(kind,"sigma bins (abbin, sigE,sigN mas, n):",flush=True)
    for b in bins: print(" ",b,[round(x,2) if isinstance(x,float) else x for x in sig[b]],flush=True)
    rows=[]
    abv=np.array([abmap.get(i,np.nan) for i in idx])
    bb=np.floor(abv*2)/2.0
    spx=np.array([sig.get(b,(np.clip(gx,2,60),np.clip(gy,2,60),0))[0] for b in bb])
    spy=np.array([sig.get(b,(np.clip(gx,2,60),np.clip(gy,2,60),0))[1] for b in bb])
    sE=np.sqrt((spx/np.sqrt(n0))**2+(spx/np.sqrt(n1))**2)/dt_yr
    sN=np.sqrt((spy/np.sqrt(n0))**2+(spy/np.sqrt(n1))**2)/dt_yr
    S=np.sqrt((pmE/sE)**2+(pmN/sN)**2); mu=np.sqrt(pmE**2+pmN**2)
    out=pd.DataFrame({"id":idx,"pmE":pmE,"pmN":pmN,"mu":mu,"S":S,"sE":sE,"sN":sN,"n0":n0,"n1":n1,"dt_days":(t1-t0),"ab_use":abv})
    clj=cl.drop(columns=[c for c in ("n0","n1","ab_use","abmed","ab158","n158","nexp","n") if c in cl.columns])
    out=out.join(clj,on="id")
    # isolation
    if kind=="p04":
        out["nn_arcsec"]=out["nn"]
    else:
        xy=np.c_[(out.ra.values*np.cos(np.deg2rad(out.dec.values)))*3600,out.dec.values*3600]
        dist,_=cKDTree(xy).query(xy,k=2); out["nn_arcsec"]=dist[:,1]
    prog=1020 if kind=="p04" else 1083
    refmjd=float(np.nanmedian(out.mjd.values)) if "mjd" in out else float(np.median((t0+t1)/2))
    out["mover_sep"]=mover_minsep(out.ra.values,out.dec.values,refmjd,prog)
    out["isol"]=out.nn_arcsec>=2.0
    out["mover_ok"]=~(out.mover_sep<2.0)
    out["gate"]=(out.S>=6)&(out.mu>=250)&(out.isol)&(out.mover_ok)&(out.n0>=2)&(out.n1>=2)
    out.to_parquet(f"{W}/pm_{kind}.parquet",index=False)
    print(kind,f"median PM ({np.median(pmE):.1f},{np.median(pmN):.1f}) mas/yr; mad sig ({mad_sig(pmE):.1f},{mad_sig(pmN):.1f})",flush=True)
    print(kind,"sigma_pm median",float(np.median(sE)),float(np.median(sN)),"passers",int(out.gate.sum()),flush=True)
    print(kind,"S>=6 & mu>=250 (no isol/mover):",int(((out.S>=6)&(out.mu>=250)).sum()),flush=True)
    p=out[out.gate].sort_values("S",ascending=False)
    p.to_csv(f"{W}/passers_{kind}.csv",index=False)
    print(p[["id","ra","dec","ab_use","pmE","pmN","mu","S","sE","sN","n0","n1","dt_days","nn_arcsec","mover_sep"]].head(40).to_string(),flush=True)
    return out

for k in ("p04","303"): fit(k)
print("DONE pmfit")
