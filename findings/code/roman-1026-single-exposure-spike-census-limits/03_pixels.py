import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# L2 pixel PSF-growth vetting, frozen capped sample, same single exposure only (RULES sec.4).
import sys, json, time
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_1026flare")
import calcut
from pixlib import measure_stamp, verdict
OUT="work/muse_1026flare"; RES=f"{OUT}/results"; ST=f"{OUT}/stamps"; os.makedirs(ST,exist_ok=True)
EXP="r0102601001001001001_0001"
cap=pd.read_csv(f"{RES}/capped_sample.csv")
t0=time.time(); rows=[]
def cal_key(det): return f"roman/public/1026/L2/{EXP}_wfi{int(det):02d}_f146_cal.asdf"
for n,r in cap.iterrows():
    det=int(r.det); xc=float(r.x_psf); yc=float(r.y_psf)
    try:
        cu=calcut.fetch_cutout(None,None,xc,yc,half=20,key=cal_key(det))
        data=cu["data"].astype(float)*cu["njy_per_dn"]
        px,py=float(xc)-cu["x0"],float(yc)-cu["y0"]
        m=measure_stamp(data,px,py,cu["dq"]); v=verdict(m)
        ms=measure_stamp(data,px+12,py+12,cu["dq"])  # same-stamp shifted control
        np.savez_compressed(f"{ST}/rid{int(r.rid)}_{r.tier}.npz",data=data.astype("f4"),dq=cu["dq"],px=px,py=py)
        rows.append(dict(rid=int(r.rid),tier=r.tier,side=r.side,det=det,ra=float(r.ra_psf),dec=float(r.dec_psf),
            mag=float(r.mag),snr_cat=float(r.snr),sharpness=float(r.sharpness),fwhm=float(r.fwhm),
            is_extended=bool(r.is_extended),x=xc,y=yc,status="ok",verdict=v,
            F15_5=m["r15_5"],F3_5=m["r3_5"],peakfrac=m["peakfrac"],sigma_mom=m["sigma_mom"],
            centroid_off=m["centroid_off"],dq_sat_r3=m["dq_sat_r3"],F3=m["F3"],F5=m["F5"],F3_snr=m["F3_snr"],
            bkg=m["bkg"],shift_F3=ms["F3"],shift_F3_snr=ms["F3_snr"]))
        print(int(r.rid),r.tier,r.side,"det",det,v,"r15/5=%.2f peak=%.2f sig=%.2f off=%.2f F3snr=%.1f"%(m["r15_5"],m["peakfrac"],m["sigma_mom"],m["centroid_off"],m["F3_snr"]),"t",round(time.time()-t0,1),flush=True)
    except Exception as e:
        rows.append(dict(rid=int(r.rid),tier=r.tier,side=r.side,det=det,ra=float(r.ra_psf),dec=float(r.dec_psf),
            mag=float(r.mag),snr_cat=float(r.snr),sharpness=float(r.sharpness),status=f"fetch_failed:{repr(e)[:100]}",verdict="NOT_MEASURED"))
        print(int(r.rid),"FAIL",repr(e)[:120],flush=True)
D=pd.DataFrame(rows); D.to_csv(f"{RES}/pixel_verdicts.csv",index=False)
summ={}
for t,g in D.groupby("tier"):
    summ[t]={k:int(v) for k,v in g.verdict.value_counts().items()}; summ[t]["n"]=int(len(g))
    summ[t]["pass_rate"]=float((g.verdict=="PASS_PSF").mean()) if len(g) else None
json.dump(summ,open(f"{RES}/pixel_summary.json","w"),indent=1)
print(json.dumps(summ,indent=1),flush=True); print("03 DONE",round(time.time()-t0,1),flush=True)
