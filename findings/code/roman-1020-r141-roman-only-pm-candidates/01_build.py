import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import numpy as np, pandas as pd
root="."; W=f"{root}/work/muse_eclipticpm"
load=float(open("/proc/loadavg").read().split()[0])
assert load<48, f"load gate {load}"
def abmag(f): return 31.4-2.5*np.log10(np.where(f>0,f,np.nan))

def correct(d, labcol, iecol, detcol, ref_mask):
    """Two iterations of per-(ie,det) median residual correction (arcsec plane)."""
    d=d.copy(); d["xic"]=d["xi"].astype(float); d["etac"]=d["eta"].astype(float)
    for it in range(2):
        ref=d[ref_mask].copy()
        med=ref.groupby(labcol)[["xic","etac"]].median().rename(columns={"xic":"rx","etac":"ry"})
        ref=ref.join(med,on=labcol); ref["dx"]=ref.xic-ref.rx; ref["dy"]=ref.etac-ref.ry
        corr={}
        for (ie,dt),g in ref.groupby([iecol,detcol]):
            if len(g)>=20: corr[(ie,int(dt))]=(float(g.dx.median()),float(g.dy.median()))
        perie={}
        for ie,g in ref.groupby(iecol):
            if len(g)>=50: perie[ie]=(float(g.dx.median()),float(g.dy.median()))
        cx=np.zeros(len(d)); cy=np.zeros(len(d))
        keys=list(zip(d[iecol].values, d[detcol].astype(int).values))
        # vectorised via dict on arrays
        cm={}
        for k in set(keys):
            cm[k]=corr.get(k, perie.get(k[0],(0.0,0.0)))
        cx=np.array([cm[k][0] for k in keys]); cy=np.array([cm[k][1] for k in keys])
        d["xic"]=d["xi"].astype(float)-cx; d["etac"]=d["eta"].astype(float)-cy
        print(f" iter{it} expdet corr {len(corr)} perie {len(perie)} medabs {np.median(np.abs(cx)):.4f} {np.median(np.abs(cy)):.4f} arcsec",flush=True)
    return d

def build_field(kind):
    if kind=="p04":
        M=pd.read_parquet(f"{root}/work/ucd/s1020_p04/master.parquet",columns=["rid","ra","dec","nn","n","ra0","dec0"])
        E=pd.read_csv(f"{root}/work/ucd/s1020_p04/exposures.csv")
        d=pd.read_parquet(f"{root}/work/ucd/s1020_p04/det.parquet",
                columns=["lab","ie","det","filt","epoch","xi","eta","psf_flux","psf_flux_err","sn","sharpness","is_extended"])
        d=d.rename(columns={"lab":"id"})
        expmjd=E.set_index("ie")["mjd"].to_dict(); d["mjd"]=d["ie"].map(expmjd).astype(float)
        master=M.rename(columns={"rid":"id"}); labcol="id"
    else:
        M=pd.read_parquet(f"{root}/work/muse_gaiadr4ecliptic/master303.parquet",columns=["rid","ra","dec"])
        d=pd.read_parquet(f"{root}/work/muse_gaiadr4ecliptic/det303.parquet")
        d=d.rename(columns={"rid":"id","exp":"ie_str"})
        # numeric ie per exposure
        exps=sorted(d.ie_str.unique()); em={e:i for i,e in enumerate(exps)}
        d["ie"]=d.ie_str.map(em).astype(int)
        medmjd=float(np.median(sorted(d.mjd.unique())))
        d["epoch"]=(d.mjd.values>=medmjd).astype(int)
        master=M.rename(columns={"rid":"id"}); master["nn"]=np.nan; labcol="id"
    n0=len(d)
    m=np.isfinite(d.xi)&np.isfinite(d.eta)&np.isfinite(d.mjd)&(d.psf_flux>0)&(d.psf_flux_err>0)&(d.sn>=10)
    m&=~(d.is_extended.fillna(False).astype(bool))
    m&=(d.sharpness>=0.3)&(d.sharpness<=1.3)
    d=d[m].copy(); d["ab"]=abmag(d.psf_flux.values.astype(float))
    print(kind,f"dets {n0} -> cuts {len(d)}",flush=True)
    g=d.groupby(labcol)
    stats=pd.DataFrame({"n":g.size(),"nexp":g["ie"].nunique(),"abmed":g["ab"].median()})
    ep=d.groupby([labcol,"epoch"]).size().unstack(fill_value=0)
    for e in (0,1):
        stats[f"n{e}"]=ep[e] if e in ep else 0
    stats=stats.fillna(0)
    f158=d[d.filt.astype(str)=="f158"]
    ab158=f158.groupby(labcol)["ab"].median()
    n158=f158.groupby(labcol).size()
    stats["ab158"]=ab158; stats["n158"]=n158.fillna(0)
    stats["ab_use"]=np.where(stats.n158>=2, stats.ab158, stats.abmed)
    elig=stats[(stats.n>=4)&(stats.n0>=2)&(stats.n1>=2)&(stats.nexp>=3)].index
    print(kind,"eligible(raw, before ab)",len(elig),flush=True)
    d=d[d[labcol].isin(elig)].copy()
    stats=stats.loc[stats.index.isin(elig)]
    # ref clusters for correction: >=6 dets, median ab<=20
    refids=stats[(stats.n>=6)&(stats.abmed<=20.0)].index
    ref_mask=d[labcol].isin(refids).values
    d=correct(d,labcol,"ie","det",ref_mask)
    # final eligibility with ab<=21 median (pooled)
    stats2=stats[stats.ab_use<=21.0]
    d=d[d[labcol].isin(stats2.index)].copy()
    out=d[[labcol,"ie","det","filt","epoch","mjd","xic","etac","ab","sn"]].rename(columns={labcol:"id"})
    out.to_parquet(f"{W}/detections_{kind}.parquet",index=False)
    cl=stats2.reset_index().rename(columns={labcol:"id"})
    cl=cl.merge(master,on="id",how="left")
    cl.to_parquet(f"{W}/clusters_{kind}.parquet",index=False)
    print(kind,"FINAL clusters",len(cl),"dets",len(out),flush=True)
    print(cl[["n0","n1","abmed"]].describe().to_string(),flush=True)
    if kind=="p04":
        print("epoch mjd medians",d.groupby("epoch")["mjd"].median().to_dict(),flush=True)
        print("master centre ra0dec0", master.ra0.iloc[0], master.dec0.iloc[0],flush=True)
    return cl

for k in ("p04","303"):
    build_field(k)
print("DONE build")
