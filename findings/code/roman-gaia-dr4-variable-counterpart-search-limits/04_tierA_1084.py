import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Tier A (1084): deepvar-method expanded recompute for DR4-matched master stars (RULES sec.7A).
# Adapted from muse_gaiavars/03_expanded.py pattern (read-only reference). Real + shifted +10 controls.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
import pyarrow.parquet as pq
from astropy.timeseries import LombScargle
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_gaia4var/results")
G=pd.read_csv(os.path.join(OUT,"deduped_1084.csv"),dtype={"source_id":str})
cosd=np.cos(np.deg2rad(73.1))
mp=pq.read_table(os.path.join(ROOT,"work/ucd/p1084_p00/master.parquet"),columns=["rid","ra","dec","xi","eta","f_f158"]).to_pandas()
f158d=dict(zip(mp.rid,31.4-2.5*np.log10(mp.f_f158.values)))
tree=cKDTree(np.column_stack([mp.ra.values*cosd,mp.dec.values]))
base=G[G.tier.isin(["primary_pm","secondary_nopm_cat"])].copy().reset_index(drop=True)
print(f"base matched rows {len(base)} primary={int((base.tier=='primary_pm').sum())}")
pairings={}
for lab,dra,ddec in [("real",0,0),("shift_ra10",10,0),("shift_dec10",0,10)]:
    ra=base.ra_prop.values+dra/3600.0/cosd; dec=base.dec_prop.values+ddec/3600.0
    d,i=tree.query(np.column_stack([ra*cosd,dec])); mm=d*3600<0.3
    pairings[lab]=dict(rows=np.where(mm)[0],rids=mp.rid.values[i[mm]],sep=d[mm]*3600)
    print(lab,f"master matched {int(mm.sum())}",flush=True)
allrids=np.unique(np.concatenate([pairings[k]["rids"] for k in pairings])).astype(int)
print(f"union rids {len(allrids)}",flush=True)
exp=pd.read_csv(os.path.join(ROOT,"work/ucd/p1084_p00/exposures.csv")); exp["date"]=exp.t0.str.slice(0,10); expd=exp.set_index("ie")
ens=pd.read_csv(os.path.join(ROOT,"work/muse_deepvar/results/ensemble_offsets.csv")); off={(str(r.date),str(r.filt)):float(r.offset) for _,r in ens.iterrows()}
jit=pd.read_csv(os.path.join(ROOT,"work/muse_deepvar/results/jitter.csv")); jitd=dict(zip(jit.filt,jit.jitter))
cols=["lab","ie","filt","xi","eta","psf_flux","psf_flux_err","sn"]
det=pq.read_table(os.path.join(ROOT,"work/ucd/p1084_p00/det.parquet"),columns=cols,filters=[("lab","in",allrids.tolist())]).to_pandas()
print(f"det rows {len(det)}",flush=True)
mxi=dict(zip(mp.rid,mp.xi)); meta=dict(zip(mp.rid,mp.eta))
det["mjd"]=det.ie.map(expd.mjd); det["date"]=det.ie.map(expd.date); det["mxi"]=det.lab.map(mxi); det["meta"]=det.lab.map(meta)
det["sep"]=np.hypot(det.xi-det.mxi,det.eta-det.meta)
det=det[np.isfinite(det.psf_flux)&np.isfinite(det.psf_flux_err)&(det.psf_flux_err>0)&(det.sn>=3)&(det.sep<1.0)].copy()
o=np.array([off.get((str(d),str(f)),0.0) for d,f in zip(det.date,det.filt)])
apply=np.isfinite(o)&(np.abs(o)>=0.02)
det["fc"]=np.where(apply,det.psf_flux/(1.0+o),det.psf_flux); det["ec"]=np.where(apply,det.psf_flux_err/(1.0+o),det.psf_flux_err)
stars={}
for rid,sub in det.groupby("lab"):
    sub=sub.sort_values("mjd"); ys=[];dys=[];ts=[];fs=[]
    for filt,ss in sub.groupby("filt"):
        med=np.median(ss.fc.values)
        if not np.isfinite(med) or med<=0: continue
        ys.append(ss.fc.values/med-1.0); dys.append(np.hypot(ss.ec.values/med,jitd.get(str(filt),0.0))); ts.append(ss.mjd.values); fs.append(np.array([str(filt)]*len(ss)))
    if not ys: continue
    y=np.concatenate(ys);dy=np.concatenate(dys);t=np.concatenate(ts);f=np.concatenate(fs); ordr=np.argsort(t)
    ndate=len(np.unique(sub.date.values)); nfilt=sum(1 for _,ss in sub.groupby("filt") if len(ss)>=5)
    stars[int(rid)]=dict(t=t[ordr],y=y[ordr],dy=dy[ordr],f=f[ordr],n=len(y),ndate=ndate,nfilt=nfilt)
print(f"stars with curves {len(stars)}",flush=True)
def sinfit(t,y,dy,P):
    w=2*np.pi/P; X=np.column_stack([np.cos(w*t),np.sin(w*t)]); W=1.0/dy; Xw=X*W[:,None]; yw=y*W
    try: cov=np.linalg.inv(Xw.T@Xw); coef=cov@(Xw.T@yw)
    except Exception: return np.nan,np.nan,np.nan
    A=float(np.hypot(coef[0],coef[1])); sig=float(np.sqrt(max(np.mean(np.diag(cov)),0.0))); return A,sig,(A/sig if sig>0 else np.nan)
def lsmetrics(s):
    t,y,dy=s["t"],s["y"],s["dy"]; searchable=bool(len(y)>=40 and s["ndate"]>=6 and s["nfilt"]>=3)
    if not searchable: return dict(P_best=np.nan,power=np.nan,fap=np.nan,amp=np.nan,amp_sig=np.nan,searchable=False)
    freqs=np.arange(1/30.0,1/0.15,1.0/(10*66.7)); ls=LombScargle(t,y,dy,fit_mean=True); power=ls.power(freqs); k=int(np.argmax(power)); Pb=1.0/freqs[k]
    A,sigA,snr=sinfit(t,y,dy,Pb)
    try:
        w=2*np.pi/Pb; X=np.column_stack([np.cos(w*t),np.sin(w*t)]); Wm=1.0/dy; coef=np.linalg.lstsq(X*Wm[:,None],y*Wm,rcond=None)[0]; mv=X@coef; amp_samp=float((mv.max()-mv.min())/2.0)
    except Exception: amp_samp=A
    try: fap=float(ls.false_alarm_probability(power[k]))
    except Exception: fap=np.nan
    return dict(P_best=float(Pb),power=float(power[k]),fap=fap,amp=amp_samp,amp_sig=float(snr if np.isfinite(snr) else np.nan),searchable=True)
metrics={}
for rid,s in stars.items():
    mm=lsmetrics(s); mm["n"]=s["n"]; mm["ndate"]=s["ndate"]; mm["nfilt"]=s["nfilt"]
    mm["p95p5"]=float(np.percentile(s["y"],95)-np.percentile(s["y"],5)) if s["n"] else np.nan
    mm["chi2dof_jit"]=float(np.sum((s["y"]/s["dy"])**2)/max(len(s["y"])-1,1)) if s["n"] else np.nan
    metrics[rid]=mm
rng=np.random.default_rng(20261212)
def fixedp(rid,P):
    s=stars.get(int(rid))
    if s is None or len(s["y"])<20 or not np.isfinite(P) or P<=0: return dict(A_fixed=np.nan,A_fixed_sig=np.nan,A_fixed_snr=np.nan,A2=np.nan,scramble_frac=np.nan,n_scramble=0)
    A,sig,snr=sinfit(s["t"],s["y"],s["dy"],P); A2,_,_=sinfit(s["t"],s["y"],s["dy"],2*P)
    cnt=0; y=s["y"].copy(); f=s["f"]
    for i in range(200):
        yp=y.copy()
        for filt in np.unique(f):
            m=f==filt; yp[m]=rng.permutation(y[m])
        As,_,_=sinfit(s["t"],yp,s["dy"],P)
        if np.isfinite(As) and As>=A: cnt+=1
    return dict(A_fixed=A,A_fixed_sig=sig,A_fixed_snr=snr,A2=A2,scramble_frac=(cnt+1)/201.0,n_scramble=200)
rows=[]
for lab in ["real","shift_ra10","shift_dec10"]:
    pr=pairings[lab]
    for j,rowi in enumerate(pr["rows"]):
        grow=base.iloc[int(rowi)]; rid=int(pr["rids"][j])
        met=metrics.get(rid,dict(P_best=np.nan,power=np.nan,fap=np.nan,amp=np.nan,amp_sig=np.nan,searchable=False,n=0,ndate=0,nfilt=0,p95p5=np.nan,chi2dof_jit=np.nan))
        Pg=float(grow.period_d) if np.isfinite(grow.period_d) else np.nan
        fx=fixedp(rid,Pg)
        scr=bool(met.get("searchable") and np.isfinite(met.get("power",np.nan)) and met["power"]>=0.30 and np.isfinite(met.get("fap",np.nan)) and met["fap"]<=1e-4 and np.isfinite(met.get("amp",np.nan)) and met["amp"]>=0.15 and np.isfinite(met.get("amp_sig",np.nan)) and met["amp_sig"]>=6)
        per=False
        if np.isfinite(Pg) and np.isfinite(met.get("P_best",np.nan)):
            ratio=met["P_best"]/Pg; per=bool((0.97<=ratio<=1.03 or 0.485<=ratio<=0.515 or 1.94<=ratio<=2.06) and met["power"]>=0.30 and met["amp"]>=0.05)
        fxok=bool(np.isfinite(fx.get("A_fixed",np.nan)) and fx["A_fixed"]>=0.10 and np.isfinite(fx.get("A_fixed_snr",np.nan)) and fx["A_fixed_snr"]>=5 and np.isfinite(fx.get("scramble_frac",np.nan)) and fx["scramble_frac"]<0.01)
        rows.append(dict(control=lab,source_id=str(grow.source_id),tier=grow.tier,master_rid=rid,sep_master=float(pr["sep"][j]),
            period_d=Pg,period_src=grow.period_src,best_class=grow.get("classifier_best_class_name",np.nan),
            phot_g=float(grow.phot_g_mean_mag),range_mag_g_fov=float(grow.range_mag_g_fov),master_f158_ab=f158d.get(rid,np.nan),
            novel_dr4=bool(grow.novel_dr4) if "novel_dr4" in grow else np.nan, prior_known=bool(grow.prior_known) if "prior_known" in grow else np.nan,
            searchable=bool(met.get("searchable")),roman_P_best=met.get("P_best",np.nan),roman_power=met.get("power",np.nan),roman_fap=met.get("fap",np.nan),
            roman_amp=met.get("amp",np.nan),roman_amp_sig=met.get("amp_sig",np.nan),roman_n=met.get("n",0),roman_ndate=met.get("ndate",0),
            roman_p95p5=met.get("p95p5",np.nan),roman_chi2dof_jit=met.get("chi2dof_jit",np.nan),
            A_fixed=fx.get("A_fixed",np.nan),A_fixed_snr=fx.get("A_fixed_snr",np.nan),A_fixed_2P=fx.get("A2",np.nan),scramble_frac=fx.get("scramble_frac",np.nan),
            R_screen=scr,R_amp=bool(np.isfinite(met.get("amp",np.nan)) and met["amp"]>=0.15),R_period=per,R_fixedP=fxok,
            R_range=bool(np.isfinite(met.get("p95p5",np.nan)) and met["p95p5"]>=0.15 and met.get("n",0)>=40)))
df=pd.DataFrame(rows); df.to_csv(os.path.join(OUT,"tierA_1084.csv"),index=False)
for lab in ["real","shift_ra10","shift_dec10"]:
    s=df[df.control==lab]; print(lab,f"n={len(s)} searchable={int(s.searchable.sum())} screen={int(s.R_screen.sum())} amp={int(s.R_amp.sum())} period={int(s.R_period.sum())} fixedP={int(s.R_fixedP.sum())} range={int(s.R_range.sum())}",flush=True)
real=df[df.control=="real"]
conf=real[real.R_screen|real.R_period|real.R_fixedP]
print(f"TIERA CONFIRMED real={len(conf)}"); print(conf.to_string() if len(conf) else "none",flush=True)
json={"real_confirmed":int(len(conf))}
pd.DataFrame([json]).to_csv(os.path.join(OUT,"tierA_summary.csv"),index=False)
