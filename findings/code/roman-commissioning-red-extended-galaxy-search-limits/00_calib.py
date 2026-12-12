import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json
PROGS={"1062":["work/highz/master/1062_0.parquet","work/highz/master/1062_1.parquet"],
"1084":[f"work/highz/master/1084_{i}.parquet" for i in range(4)],
"1049":["work/muse_compactgal/master/1049_0.parquet"],
"1061":["work/muse_compactgal/master/1061_0.parquet"]}
def mag(f): 
    f=np.asarray(f,float); return np.where(f>0,31.4-2.5*np.log10(np.where(f>0,f,np.nan)),np.nan)
def pct(v):
    v=v[np.isfinite(v)]
    if len(v)<10: return dict(n=int(len(v)))
    return dict(n=int(len(v)),p50=float(np.percentile(v,50)),p90=float(np.percentile(v,90)),p95=float(np.percentile(v,95)),p99=float(np.percentile(v,99)),p99p9=float(np.percentile(v,99.9)))
out={}
for prog,files in PROGS.items():
    D=pd.concat([pd.read_parquet(p) for p in files],ignore_index=True)
    for f in ["f062","f106","f129","f146","f158","f184"]:
        for pre in ["f2_","e2_","f4_","r50_","ext_","nsn5_","ndet_"]:
            if pre+f not in D: D[pre+f]=np.nan
    m158=mag(D.f2_f158); sn158=np.where(D.e2_f158>0,D.f2_f158/np.where(D.e2_f158>0,D.e2_f158,1),np.nan)
    q=np.where(D.f2_f158>0,D.f4_f158/np.where(D.f2_f158>0,D.f2_f158,1),np.nan)
    cols={}
    for a,b,nm in [("f106","f158","c106_158"),("f129","f158","c129_158"),("f158","f184","c158_184"),("f062","f158","c062_158"),("f146","f158","c146_158")]:
        cols[nm]=mag(D["f2_"+a])-mag(D["f2_"+b])
    info=dict(n_master=int(len(D)))
    # flag cost
    if "flag_f158" in D:
        sel=sn158>10
        info["flag_nonzero_frac_sn10"]=float(np.nanmean(np.asarray(D.flag_f158)[sel]!=0)) if sel.sum() else None
        info["n_sn10"]=int(sel.sum())
    for label,selpop in [("star_bright",(D.ext_f158<0.10)&(sn158>=20)&(m158>=19)&(m158<=22)),
                         ("gal_bright",(D.ext_f158>0.9)&(sn158>=20)&(m158>=19)&(m158<=24.5)),
                         ("gal_allQ",(D.ext_f158>=0.5)&(sn158>=8)&(m158>=19)&(m158<=24.5))]:
        d=dict(n=int(np.sum(selpop)),r50=pct(D.r50_f158.to_numpy(float)[selpop]),q=pct(q[selpop]))
        for nm,v in cols.items(): d[nm]=pct(v[selpop])
        info[label]=d
    # per mag bin star/gal r50
    bins={}
    for b in range(19,25):
        sb=(D.ext_f158<0.10)&(sn158>=8)&(m158>=b)&(m158<b+1)
        gb=(D.ext_f158>=0.5)&(sn158>=8)&(m158>=b)&(m158<b+1)
        def ms(sel):
            v=D.r50_f158.to_numpy(float)[sel]; v=v[np.isfinite(v)]
            if len(v)<20: return dict(n=int(len(v)))
            med=np.median(v); return dict(n=int(len(v)),med=float(med),sig=float(1.4826*np.median(np.abs(v-med))),p90=float(np.percentile(v,90)))
        bins[str(b)]=dict(star=ms(sb),gal=ms(gb),star_q=pct(q[sb]),gal_q=pct(q[gb]))
    info["magbins"]=bins
    if prog=="1061":
        ra=D.ra.to_numpy(float); dec=D.dec.to_numpy(float)
        dra=(ra-52.725)*np.cos(np.radians(-52.39))*3600; ddec=(dec+52.39)*3600; dist=np.hypot(dra,ddec)
        for lab,dsel in [("a3128_600as",dist<600),("a3128_annulus600_1200",(dist>=600)&(dist<1200))]:
            sel=dsel&(D.ext_f158>=0.5)&(sn158>=8)&(m158>=19)&(m158<=24.5)
            d=dict(n=int(sel.sum()))
            for nm,v in cols.items(): d[nm]=pct(v[sel])
            d["r50"]=pct(D.r50_f158.to_numpy(float)[sel]); d["q"]=pct(q[sel])
            # fractions passing candidate red boxes (aggregate positive-control calibration only)
            red106=(cols["c158_184"]>=0.8)&(cols["c106_158"]>=0.8)
            redmoderate=(cols["c106_158"]>=0.4)&(cols["c158_184"]<=1.0)
            red062=(cols["c062_158"]>=2.0)
            d["frac_extreme_red_box"]=float(np.nanmean(red106[sel])) if sel.sum() else None
            d["frac_moderate_red"]=float(np.nanmean(redmoderate[sel])) if sel.sum() else None
            d["frac_f062ge2"]=float(np.nanmean(red062[sel])) if sel.sum() else None
            info[lab]=d
    out[prog]=info; print(prog,json.dumps(info)[:2000],flush=True)
json.dump(out,open("work/muse_redextended/calib.json","w"),indent=1)
print("DONE")
