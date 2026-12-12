"""Frozen moment classifier on rendered stamps (RULES 2026-12-12) + second-filter look + rotation sanity + aperture colour.
Provisional classes here; visual veto (sheets) applied in 06_summary.py and recorded there.
usage: 03_classify.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_barfrac"); from barclass import moments, classify, PX, HALF
T=pd.read_csv("work/muse_barfrac/targets.csv"); S=pd.read_csv("work/muse_barfrac/stamp_status.csv")
M=T.merge(S,on=["code","prog"],how="left",suffixes=("","_st")); rows=[]
yy,xx=np.mgrid[0:181,0:181]; rr=np.hypot(xx-HALF,yy-HALF)*PX
def apflux(arr,r50):
    bg=np.nanmedian(arr[(rr>=3.0)&(rr<=4.9)]); I=np.where(np.isfinite(arr),arr,bg)-bg; rad=max(0.5,float(r50)); return float(np.nansum(I[rr<=rad]))
def asym(arr):
    bg=np.nanmedian(arr[(rr>=3.0)&(rr<=4.9)]); I=np.clip(np.where(np.isfinite(arr),arr,bg)-bg,0,None); rot=I[::-1,::-1]; m=rr<=2.0
    A=float(np.abs(I[m]-rot[m]).sum()/max(I[m].sum(),1e-30)); Im=I[:,::-1]; Am=float(np.abs(Im[m]-Im[::-1,::-1][m]).sum()/max(I[m].sum(),1e-30)); return A,abs(A-Am)
for t in M.itertuples():
    d=dict(code=t.code,prog=t.prog,kind=t.kind,ra=t.ra,dec=t.dec,m158=t.m158,semimajor=t.semimajor,r50=t.r50,ellipticity=t.ellipticity,sn08=t.sn08,status=getattr(t,"status","NO_ROW"))
    if getattr(t,"status","")!="OK":
        d.update(cls158="render_failed",cls2="",cls_final="render_failed",reason="no_stamp"); rows.append(d); continue
    z=np.load(f"work/muse_barfrac/stamps/{t.code}.npz"); sf=t.second_filt
    m1=moments(z["s_f158"],float(t.r50)); c1,why1=classify(m1)
    # rotation sanity: 180-deg rotate stamp, e must match, PA shift 0 mod 180
    m1r=moments(z["s_f158"][::-1,::-1],float(t.r50)); rot_e_err=abs(m1["e_in"]-m1r["e_in"]) if np.isfinite(m1["e_in"]) else np.nan
    dpa_rot=abs(m1["pa_in"]-m1r["pa_in"])%180.0 if np.isfinite(m1["pa_in"]) else np.nan
    if dpa_rot>90: dpa_rot=180-dpa_rot
    A,Aerr=asym(z["s_f158"])
    scat=1.4826*np.nanmedian(np.abs(z["s_f158"]-np.nanmedian(z["s_f158"]))); peak=float(np.nanmax(z["s_f158"][(rr<=0.3)])) if np.any(rr<=0.3) else np.nan
    d.update(e_in=m1["e_in"],pa_in=m1["pa_in"],e_out=m1["e_out"],pa_out=m1["pa_out"],pa_diff=m1["pa_diff"],cls158=c1,reason158=why1,rot_e_err=rot_e_err,rot_pa_off=float(dpa_rot) if dpa_rot==dpa_rot else np.nan,A=A,A_mirror_err=Aerr,peak_over_scat=float(peak/max(scat,1e-30)),second_filt=sf,nvis158=t.nvis158,nvis_second=t.nvis_second)
    f158=apflux(z["s_f158"],float(t.r50)); d["aper158"]=f158; d["colour"]=""
    cfin=c1; c2=""; ein2=np.nan
    key="s_"+sf
    if key in z:
        m2=moments(z[key],float(t.r50)); c2,why2=classify(m2); ein2=m2["e_in"]; d.update(e_in2=ein2,pa_in2=m2["pa_in"],e_out2=m2["e_out"],pa_diff2=m2["pa_diff"],cls2=c2,reason2=why2)
        f2=apflux(z[key],float(t.r50)); d["aper2"]=f2
        if f158>0 and f2>0: d["colour"]=float(-2.5*np.log10(f2/f158))
        if c1=="bar_clear" and ein2<0.30: cfin="bar_weak"; d["second_contradiction"]=True
        else: d["second_contradiction"]=False
    else: d["second_contradiction"]=False
    d["cls_final"]=cfin; rows.append(d); print(t.code,t.kind,c1,c2,"e_in=%.2f e_out=%.2f dpa=%.0f"%(m1["e_in"],m1["e_out"],m1["pa_diff"]),"col",d.get("colour",""),flush=True)
R=pd.DataFrame(rows); R.to_csv("work/muse_barfrac/classifications_prov.csv",index=False)
print(R.cls_final.value_counts(dropna=False).to_dict()); print(R.groupby(["prog","kind","cls_final"]).size().to_string())
print("rot_e_err max",R.rot_e_err.max(),"mirror max",R.A_mirror_err.max())
