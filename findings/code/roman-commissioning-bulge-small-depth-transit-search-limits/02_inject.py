"""Catalogue-level transit injections (RULES s6): box transits into raw fluxes
of sampled usable sigma<=0.025 stars, identical detrend (cm fixed) + stages/cuts.
Usage: 02_inject.py --unit f0_n2_wfi01"""
import os,sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import argparse,time,zlib
import numpy as np,pandas as pd
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.abspath(os.path.join(here,"..",".."))
sys.path.insert(0,here); import bls_lib as B
WS=(1,2,3,5); PERIODS=[0.05,0.10,0.18]; DEPTHS=[0.005,0.010,0.020,0.050]; DURS=[0.004,0.008]; NSAMP=1200
BAD_PFLAG=(1<<1)|(1<<12)
def block_spacing(mjd):
    starts=[0]+[i+1 for i,x in enumerate(np.diff(mjd)*1440.0) if x>5.0]; starts=starts[:6]
    return float(np.median(np.diff(mjd[starts]))) if len(starts)>=3 else np.nan
def run_star(t_d,t_h,zz,rr,rap,dxr,dyr,sig_r,bsp):
    Sb,Wb,Ib=B.best_box_ext(zz[None,:],t_h,WS); S=float(Sb[0]); W=int(Wb[0]); i0=int(Ib[0])
    dep=B.depth_at(rr,i0,W) if i0>=0 else np.nan
    if not (S>=4.0 and np.isfinite(dep) and 0.005<=dep<=0.060): return dict(stage="trigger_fail",S_box=S,depth_trig=dep)
    wins=B.distinct_windows(zz,t_h,WS,3.0)
    if len(wins)<2: return dict(stage="A2_fail",S_box=S,depth_trig=dep,n_windows=len(wins))
    best=None
    for bb in B.bls_best(t_d,rr,float(sig_r)):
        m=B.folded_metrics(t_d,rr,zz,rap,dxr,dyr,bb["period"],bb["transit_time"],bb["duration"],float(sig_r))
        if best is None or (np.isfinite(m.get("snr",-np.inf)) and m["snr"]>best[0].get("snr",-np.inf)): best=(m,bb)
    if best is None: return dict(stage="bls_fail",S_box=S,depth_trig=dep,n_windows=len(wins))
    m,bb=best; ok,stage=B.passes_fold(m,P=bb["period"],block_spacing=bsp)
    return dict(stage=("pass" if ok else f"fold:{stage}"),S_box=S,depth_trig=dep,n_windows=len(wins),rec_period=bb["period"],rec_duration=bb["duration"],rec_depth=m.get("depth",np.nan),rec_snr=m.get("snr",np.nan))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--unit",required=True); args=ap.parse_args(); t0=time.time()
    d=np.load(os.path.join(root,"work","bulge","lc",args.unit+".npz"))
    F=np.array(d["psf_flux"],dtype="f4"); bad=~np.isfinite(F)|(F<=0)|((np.asarray(d["psf_flags"])&BAD_PFLAG)!=0)|((np.asarray(d["image_flags"])&1)!=0); F[bad]=np.nan
    Fap=np.array(d["aper02_flux"],dtype="f4"); badap=~np.isfinite(Fap)|(Fap<=0)|((np.asarray(d["image_flags"])&1)!=0); Fap[badap]=np.nan
    med=np.nanmedian(F,axis=1); nval=np.isfinite(F).sum(1); ne=F.shape[1]
    usable=(nval>=0.6*ne)&np.isfinite(med)&(med>0)
    rfull=(F/med[:,None]-1).astype("f4"); rfull[~usable]=np.nan; cm=np.nanmedian(rfull,axis=0)
    rr0=(rfull-cm[None,:]).astype("f4"); rr0-=np.nanmedian(rr0,axis=1,keepdims=True)
    sig0=1.4826*np.nanmedian(np.abs(rr0-np.nanmedian(rr0,axis=1,keepdims=True)),axis=1)
    searched=usable&(sig0<=0.025)&np.isfinite(sig0)
    mjd=np.asarray(d["mjd"],"f8"); t_d=mjd; t_h=(mjd-mjd.min())*24.0; bsp=block_spacing(mjd)
    rng=np.random.default_rng(20261213+zlib.crc32(args.unit.encode())%100000)
    ids_all=np.where(searched)[0]; ids=np.sort(rng.choice(ids_all,size=min(NSAMP,len(ids_all)),replace=False))
    cells=[(p,dd,du) for p in PERIODS for dd in DEPTHS for du in DURS]
    assign=cells*(len(ids)//len(cells)+1); rng.shuffle(assign); assign=assign[:len(ids)]
    Finj=np.array(F[ids],dtype="f4"); Fapinj=np.array(Fap[ids],dtype="f4")
    dxm=np.asarray(d["dx"],dtype="f4")[ids]; dym=np.asarray(d["dy"],dtype="f4")[ids]
    truth=[]; tmin=float(t_d.min())
    for k,(per,dep,dur) in enumerate(assign):
        ph0=float(rng.uniform(0,per)); phase=((t_d-(tmin+ph0))/per)%1.0
        model=np.where(phase<dur/per,1.0-dep,1.0).astype("f4"); Finj[k]*=model; Fapinj[k]*=model
        truth.append(dict(P_inj=per,depth_inj=dep,dur_inj=dur,ph0=ph0))
    with np.errstate(all="ignore"):
        rr=(Finj/med[ids][:,None]-1).astype("f4")-cm[None,:]; meda=np.nanmedian(Fapinj,axis=1); rap=(Fapinj/meda[:,None]-1).astype("f4")-cm[None,:]
    rr-=np.nanmedian(rr,axis=1,keepdims=True); rap-=np.nanmedian(np.where(np.isfinite(rap),rap,np.nan),axis=1,keepdims=True)
    sig_r=1.4826*np.nanmedian(np.abs(rr-np.nanmedian(rr,axis=1,keepdims=True)),axis=1)
    with np.errstate(all="ignore"): zz=rr/sig_r[:,None]
    mag=31.4-2.5*np.log10(np.where(med[ids]>0,med[ids],np.nan)); rows=[]
    for k in range(len(ids)):
        res=run_star(t_d,t_h,zz[k],rr[k],rap[k],dxm[k],dym[k],sig_r[k],bsp); per=truth[k]["P_inj"]; rec=res.get("rec_period",np.nan); harm=np.nan
        if np.isfinite(rec): harm=1.0 if abs(rec-per)/per<=0.03 else (2.0 if abs(rec-2*per)/(2*per)<=0.03 or abs(rec-per/2)/(per/2)<=0.03 else 0.0)
        rows.append(dict(src="bulge1054",unit=args.unit,sid=int(ids[k]),mag=float(mag[k]),sigma_r=float(sig_r[k]),sigma_real=float(sig0[ids[k]]),**truth[k],**res,period_match=harm,recovered=int(res["stage"]=="pass" and harm==1.0)))
    od=os.path.join(root,"work","muse_bulgetransit","results"); os.makedirs(od,exist_ok=True)
    pd.DataFrame(rows).to_csv(os.path.join(od,f"inj_{args.unit}.csv"),index=False); rdf=pd.DataFrame(rows)
    print(args.unit,"n",len(rows),"recovered",int(rdf.recovered.sum()),"pass_any",int((rdf.stage=="pass").sum()),f"{time.time()-t0:.0f}s",flush=True)
if __name__=="__main__": main()
