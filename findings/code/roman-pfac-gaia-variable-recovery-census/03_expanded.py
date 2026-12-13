import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
import pyarrow.parquet as pq
from astropy.timeseries import LombScargle
W="work/muse_gaiavars"; OUT=W+"/results"
matched=pd.read_csv(OUT+"/matched.csv")
cosd=np.cos(np.deg2rad(73.103))
def xy(ra,dec): return np.column_stack([np.asarray(ra)*cosd*3600.0,np.asarray(dec)*3600.0])
# master subset columns
mp=pq.read_table("work/ucd/p1084_p00/master.parquet",columns=["rid","ra","dec","xi","eta","f_f158"]).to_pandas()
print(f"master {len(mp)}")
tree=cKDTree(xy(mp.ra.values,mp.dec.values))
def master_match(ra,dec):
    d,idx=tree.query(xy(ra,dec),k=1); return d,idx
pairings={}
ok=matched.copy()
for lab,sra,sdec in [("real",0.0,0.0),("shift_ra10",10.0,0.0),("shift_dec10",0.0,10.0)]:
    ra=ok.ra26.values+sra/3600.0/cosd; dec=ok.dec26.values+sdec/3600.0
    d,idx=master_match(ra,dec); mm=d<0.3
    pairings[lab]=dict(rows=np.where(mm)[0], rids=mp.rid.values[idx[mm]], sep=d[mm])
    print(lab,f"master matched {int(mm.sum())}")
allrids=np.unique(np.concatenate([pairings[k]["rids"] for k in pairings])).astype(int)
print(f"union master rids {len(allrids)}")
# exposures
exp=pd.read_csv("work/ucd/p1084_p00/exposures.csv")
exp["date"]=exp.t0.str.slice(0,10)
expd=exp.set_index("ie")
ens=pd.read_csv("work/muse_deepvar/results/ensemble_offsets.csv")
off={}
for _,r in ens.iterrows():
    try: off[(str(r.date),str(r.filt))]=float(r.offset)
    except Exception: pass
jit=pd.read_csv("work/muse_deepvar/results/jitter.csv"); jitd=dict(zip(jit.filt,jit.jitter))
# det extraction
cols=["lab","ie","filt","xi","eta","psf_flux","psf_flux_err","sn"]
try:
    det=pq.read_table("work/ucd/p1084_p00/det.parquet",columns=cols,filters=[("lab","in",allrids.tolist())]).to_pandas()
    print(f"det filtered rows {len(det)}")
except Exception as e:
    print("filtered read failed, chunked scan",repr(e))
    parts=[]
    pf=pq.ParquetFile("work/ucd/p1084_p00/det.parquet")
    for batch in pf.iter_batches(batch_size=2000000,columns=cols):
        df=batch.to_pandas(); df=df[df.lab.isin(allrids)]
        if len(df): parts.append(df)
    det=pd.concat(parts); print(f"det chunked rows {len(det)}")
mxi=dict(zip(mp.rid,mp.xi)); meta=dict(zip(mp.rid,mp.eta))
det["mjd"]=det.ie.map(expd.mjd); det["date"]=det.ie.map(expd.date)
det["mxi"]=det.lab.map(mxi); det["meta"]=det.lab.map(meta)
det["sep"]=np.hypot(det.xi-det.mxi,det.eta-det.meta)
det=det[np.isfinite(det.psf_flux)&np.isfinite(det.psf_flux_err)&(det.psf_flux_err>0)&(det.sn>=3)&(det.sep<1.0)].copy()
print(f"det used rows {len(det)}")
def corrflux(r):
    o=off.get((str(r.date),str(r.filt)),0.0)
    if np.isfinite(o) and abs(o)>=0.02: return r.psf_flux/(1.0+o), r.psf_flux_err/(1.0+o)
    return r.psf_flux, r.psf_flux_err
cf=np.array([corrflux(r) for _,r in det.iterrows()]) if len(det) else np.empty((0,2))
det["fc"]=cf[:,0]; det["ec"]=cf[:,1]
stars={}
for rid,sub in det.groupby("lab"):
    sub=sub.sort_values("mjd")
    ys=[]; dys=[]; ts=[]; fs=[]
    for filt,ss in sub.groupby("filt"):
        med=np.median(ss.fc.values)
        if not np.isfinite(med) or med<=0: continue
        ys.append(ss.fc.values/med-1.0); dys.append(np.hypot(ss.ec.values/med, jitd.get(str(filt),0.0))); ts.append(ss.mjd.values); fs.append(np.array([str(filt)]*len(ss)))
    if not ys: continue
    y=np.concatenate(ys); dy=np.concatenate(dys); t=np.concatenate(ts); f=np.concatenate(fs)
    order=np.argsort(t); stars[int(rid)]=dict(t=t[order],y=y[order],dy=dy[order],f=f[order],n=len(y),ndate=len(np.unique(sub.date.values)))
print(f"stars with curves {len(stars)}")
def sinfit(t,y,dy,P):
    w=2*np.pi/P; X=np.column_stack([np.cos(w*t),np.sin(w*t)]); W=1.0/dy
    Xw=X*W[:,None]; yw=y*W
    try:
        cov=np.linalg.inv(Xw.T@Xw); coef=cov@(Xw.T@yw)
    except Exception: return np.nan,np.nan,np.nan
    A=float(np.hypot(coef[0],coef[1])); sigA=float(np.sqrt(max(np.mean(np.diag(cov)),0.0)))
    return A,sigA,(A/sigA if sigA>0 else np.nan)
def lsmetrics(s):
    t,y,dy=s["t"],s["y"],s["dy"]
    if len(y)<40: return dict(P_best=np.nan,power=np.nan,fap=np.nan,amp=np.nan,amp_sig=np.nan,searchable=False)
    T=66.7; freqs=np.arange(1/30.0,1/0.15,1.0/(10*T))
    ls=LombScargle(t,y,dy,fit_mean=True)
    power=ls.power(freqs); k=int(np.argmax(power)); fbest=freqs[k]; Pb=1.0/fbest
    A,sigA,snr=sinfit(t,y,dy,Pb)
    model_vals=None
    try:
        w=2*np.pi/Pb; X=np.column_stack([np.cos(w*t),np.sin(w*t)])
        # sampled-times amp from LS model coefficients via sinfit design refit
        Wm=1.0/dy; coef=np.linalg.lstsq(X*Wm[:,None],y*Wm,rcond=None)[0]; mv=X@coef; amp_samp=float((mv.max()-mv.min())/2.0)
    except Exception: amp_samp=A
    try: fap=float(ls.false_alarm_probability(power[k]))
    except Exception: fap=np.nan
    return dict(P_best=float(Pb),power=float(power[k]),fap=fap,amp=amp_samp,amp_sig=float(snr if np.isfinite(snr) else np.nan),searchable=True)
metrics={}
for rid,s in stars.items():
    mm=lsmetrics(s)
    mm["n"]=s["n"]; mm["ndate"]=s["ndate"]
    mm["p95p5"]=float(np.percentile(s["y"],95)-np.percentile(s["y"],5))
    mm["chi2dof_jit"]=float(np.sum((s["y"]/s["dy"])**2)/max(len(s["y"])-1,1))
    metrics[rid]=mm
rng=np.random.default_rng(20261212)
def fixedp(rid,P):
    s=stars.get(int(rid))
    if s is None or len(s["y"])<20 or not np.isfinite(P) or P<=0: return dict(A_fixed=np.nan,A_fixed_sig=np.nan,A_fixed_snr=np.nan,A2=np.nan,scramble_frac=np.nan)
    A,sig,snr=sinfit(s["t"],s["y"],s["dy"],P); A2,_,_=sinfit(s["t"],s["y"],s["dy"],2*P)
    # 200 within-filter scrambles
    cnt=0; y=s["y"].copy(); f=s["f"]
    for i in range(200):
        yp=y.copy()
        for filt in np.unique(f):
            m=f==filt; yp[m]=rng.permutation(y[m])
        As,_,_=sinfit(s["t"],yp,s["dy"],P)
        if np.isfinite(As) and As>=A: cnt+=1
    return dict(A_fixed=A,A_fixed_sig=sig,A_fixed_snr=snr,A2=A2,scramble_frac=(cnt+1)/201.0)
def tiers(met,Pg,fx):
    scr=bool(met.get("searchable") and np.isfinite(met.get("power",np.nan)) and met["power"]>=0.30 and np.isfinite(met.get("fap",np.nan)) and met["fap"]<=1e-4 and np.isfinite(met.get("amp",np.nan)) and met["amp"]>=0.15 and np.isfinite(met.get("amp_sig",np.nan)) and met["amp_sig"]>=6)
    amp15=bool(np.isfinite(met.get("amp",np.nan)) and met["amp"]>=0.15)
    per=False
    if np.isfinite(Pg) and np.isfinite(met.get("P_best",np.nan)):
        ratio=met["P_best"]/Pg
        per=bool((0.97<=ratio<=1.03 or 0.485<=ratio<=0.515 or 1.94<=ratio<=2.06) and met["power"]>=0.30 and met["amp"]>=0.05)
    fxok=bool(np.isfinite(fx.get("A_fixed",np.nan)) and fx["A_fixed"]>=0.10 and np.isfinite(fx.get("A_fixed_snr",np.nan)) and fx["A_fixed_snr"]>=5)
    return scr,amp15,per,fxok
outrows=[]
for lab in ["real","shift_ra10","shift_dec10"]:
    pr=pairings[lab]
    for j,rowi in enumerate(pr["rows"]):
        grow=ok.iloc[int(rowi)]; rid=int(pr["rids"][j])
        met=metrics.get(rid,dict(P_best=np.nan,power=np.nan,fap=np.nan,amp=np.nan,amp_sig=np.nan,searchable=False,n=0,ndate=0,p95p5=np.nan,chi2dof_jit=np.nan))
        fx=fixedp(rid,float(grow.period_d)) if lab=="real" else dict(A_fixed=np.nan,A_fixed_sig=np.nan,A_fixed_snr=np.nan,A2=np.nan,scramble_frac=np.nan)
        if lab!="real" and np.isfinite(grow.period_d):
            fx=fixedp(rid,float(grow.period_d))
        scr,amp15,per,fxok=tiers(met,float(grow.period_d),fx)
        outrows.append(dict(control=lab,source_id=int(grow.source_id),master_rid=rid,sep_master=float(pr["sep"][j]),period_d=float(grow.period_d),best_class_name=grow.get("best_class_name",np.nan),phot_g_mean_mag=float(grow.phot_g_mean_mag),range_mag_g_fov=float(grow.range_mag_g_fov),master_f158_ab=float(31.4-2.5*np.log10(mp.set_index("rid").loc[rid,"f_f158"])) if rid in mp.rid.values else np.nan,searchable=bool(met.get("searchable",False)),roman_P_best=met.get("P_best",np.nan),roman_power=met.get("power",np.nan),roman_fap=met.get("fap",np.nan),roman_amp=met.get("amp",np.nan),roman_amp_sig=met.get("amp_sig",np.nan),roman_n=met.get("n",0),roman_p95p5=met.get("p95p5",np.nan),roman_chi2dof_jit=met.get("chi2dof_jit",np.nan),A_fixed=fx.get("A_fixed",np.nan),A_fixed_snr=fx.get("A_fixed_snr",np.nan),A_fixed_2P=fx.get("A2",np.nan),scramble_frac_ge=fx.get("scramble_frac",np.nan),R_screen=scr,R_amp=amp15,R_period=per,R_fixedP=fxok))
df=pd.DataFrame(outrows); df.to_csv(OUT+"/expanded_all.csv",index=False)
real=df[df.control=="real"]
print(f"REAL n={len(real)} searchable={int(real.searchable.sum())} screen={int(real.R_screen.sum())} amp15={int(real.R_amp.sum())} period={int(real.R_period.sum())} fixedP={int(real.R_fixedP.sum())}")
for lab in ["shift_ra10","shift_dec10"]:
    s=df[df.control==lab]; print(lab,f"n={len(s)} screen={int(s.R_screen.sum())} amp15={int(s.R_amp.sum())} period={int(s.R_period.sum())} fixedP={int(s.R_fixedP.sum())}")
print(real[["source_id","best_class_name","period_d","phot_g_mean_mag","master_f158_ab","searchable","roman_P_best","roman_power","roman_amp","A_fixed","A_fixed_snr","scramble_frac_ge","R_screen","R_period","R_fixedP"]].to_string())
