import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys,json,time
import numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import calio
ROOT=os.getcwd(); OUT=os.path.join(ROOT,"work/muse_1061varnative/results"); t0=time.time()
D=pd.read_csv(os.path.join(OUT,"dispositions.csv")); P=pd.read_parquet(os.path.join(OUT,"lightcurves.parquet"))
if "tier" not in D.columns and "tier_x" in D.columns: D=D.rename(columns={"tier_x":"tier"})
def pick():
    sel=[]
    for _,r in D[D.unknown_prepixel==True].sort_values("dchi2",ascending=False).iterrows(): sel.append((int(r.idx),"UNKNOWN"))
    if len(sel)<8:
        for _,r in D[D.tier=="PASS"].sort_values("dchi2",ascending=False).iterrows():
            if int(r.idx) not in [s[0] for s in sel]: sel.append((int(r.idx),"PASS_DIAGNOSTIC"))
    if len(sel)<8:
        for _,r in D.sort_values("dchi2",ascending=False).iterrows():
            if int(r.idx) not in [s[0] for s in sel]: sel.append((int(r.idx),"NEAR_MISS_DIAGNOSTIC"))
    return sel[:8]
sel=pick(); print("pixel cap8",sel,flush=True)
exp_order=sorted(P[P.filt=="F062"].exp.unique().tolist(), key=lambda e: float(P[P.exp==e].t.iloc[0]))
def aperture(data,x,y):
    h,w=data.shape; xi=int(round(x)); yi=int(round(y)); R=16
    x0=max(0,xi-R); x1=min(w,xi+R+1); y0=max(0,yi-R); y1=min(h,yi+R+1)
    stamp=data[y0:y1,x0:x1].astype(float); yy,xx=np.mgrid[y0:y1,x0:x1]; r2=(xx-x)**2+(yy-y)**2
    ap=r2<=16.0; ann=(r2>=81.0)&(r2<=169.0); sky=float(np.median(stamp[ann])) if ann.sum()>10 else 0.0
    flux=float(stamp[ap].sum()-sky*ap.sum()); wgt=np.where(r2<=36.0,stamp-sky,0.0); wgt=np.clip(wgt,0,None)
    if wgt.sum()>0: cx=float((wgt*(xx+0.5)).sum()/wgt.sum()); cy=float((wgt*(yy+0.5)).sum()/wgt.sum())
    else: cx=cy=np.nan
    return flux,sky,float(np.hypot(cx-(x+0.5),cy-(y+0.5))) if np.isfinite(cx) else np.nan
def flux_njy(m): return float(10**((31.4-float(m))/2.5))
def latent(exp,det,x,y):
    if exp not in exp_order: return "NOT_IN_F062_ORDER"
    i=exp_order.index(exp); out=[]
    for die in (1,2):
        j=i-die
        if j<0: out.append(f"ie-{die}:none"); continue
        q=P[(P.exp==exp_order[j])&(P.det==det)]
        if len(q)==0: out.append(f"ie-{die}:no_seed_rows"); continue
        dist=np.hypot(q.x_psf.values-x,q.y_psf.values-y); k=int(np.argmin(dist))
        out.append(f"ie-{die}:mindist={dist[k]:.2f}px_mag={q.mag.values[k]:.2f}")
    return ";".join(out)
rows=[]
for idx,label in sel:
    g=P[(P.idx==idx)&(P.filt=="F062")].copy()
    if len(g)<2: g=P[P.idx==idx].copy()
    rb=g.loc[g.mag_corr.idxmin()]; rf=g.loc[g.mag_corr.idxmax()]
    rec=dict(idx=idx,selection_label=label,bright_exp=str(rb.exp),bright_det=int(rb.det),bright_x=float(rb.x_psf),bright_y=float(rb.y_psf),bright_mag=float(rb.mag_corr),faint_exp=str(rf.exp),faint_det=int(rf.det),faint_x=float(rf.x_psf),faint_y=float(rf.y_psf),faint_mag=float(rf.mag_corr))
    meas={}; ok=True
    for tag,r in (("bright",rb),("faint",rf)):
        key=f"roman/public/1061/L2/{r.exp}_wfi{int(r.det):02d}_f062_cal.asdf" if str(r.filt)=="F062" else f"roman/public/1061/L2/{r.exp}_wfi{int(r.det):02d}_{str(r.filt).lower()}_cal.asdf"
        try:
            arr,meta=calio.read_cal(key,names=("data","dq"),nchunk=1); data=arr["data"].astype(float)*float(meta["njy_per_pix"])
            fl,sky,off=aperture(data,float(r.x_psf),float(r.y_psf))
            q=P[(P.exp==r.exp)&(P.det==int(r.det))]; dist=np.sort(np.hypot(q.x_psf.values-float(r.x_psf),q.y_psf.values-float(r.y_psf))) if len(q) else np.array([np.nan])
            nn=float(dist[1]) if len(dist)>1 else np.nan; n9=int((dist<9).sum()-1) if len(dist) else 0
            meas[tag]=dict(flux=fl,off=off); rec[tag+"_flux_njy"]=fl; rec[tag+"_centroid_off_px"]=off; rec[tag+"_nn_px_catalogue_seeds"]=nn; rec[tag+"_nwithin9px_seeds"]=n9
            print("idx",idx,tag,"flux",round(fl,1),"off",round(off,3) if np.isfinite(off) else off,"elapsed",round(time.time()-t0,1),flush=True)
        except Exception as e: ok=False; rec[tag+"_error"]=repr(e)[:240]; print("idx",idx,tag,"ERR",repr(e)[:160],flush=True)
    if ok and len(meas)==2:
        pdiff=meas["bright"]["flux"]-meas["faint"]["flux"]; cdiff=flux_njy(rb.mag_corr)-flux_njy(rf.mag_corr); ratio=pdiff/cdiff if cdiff else np.nan
        rec.update(pixel_diff_njy=float(pdiff),catalogue_diff_njy=float(cdiff),diff_ratio=float(ratio))
        cent=bool(np.isfinite(meas["bright"]["off"]) and meas["bright"]["off"]<1.5 and np.isfinite(meas["faint"]["off"]) and meas["faint"]["off"]<1.5)
        blend=bool(rec.get("bright_nwithin9px_seeds",0)>0 or rec.get("faint_nwithin9px_seeds",0)>0)
        sign=bool(np.sign(pdiff)==np.sign(cdiff) and pdiff!=0); rok=bool(np.isfinite(ratio) and 0.3<=ratio<=3.0)
        rec["centroid_ok"]=cent; rec["blend_seeds"]=blend
        rec["pixel_verdict"]="PIXEL_PASS" if (sign and rok and cent and not blend) else "PIXEL_FAIL"
        rec["latent_bright"]=latent(str(rb.exp),int(rb.det),float(rb.x_psf),float(rb.y_psf)); rec["latent_faint"]=latent(str(rf.exp),int(rf.det),float(rf.x_psf),float(rf.y_psf))
        if rec["pixel_verdict"]=="PIXEL_PASS": rec["pixel_verdict"]="PIXEL_PASS_CATALOGUE_LEVEL_LATENT_ONLY"
    else: rec["pixel_verdict"]="PIXEL_NOT_MEASURED"
    rows.append(rec)
R=pd.DataFrame(rows); R.to_csv(os.path.join(OUT,"pixel_results.csv"),index=False)
print(R[["idx","selection_label","pixel_verdict","diff_ratio"]].to_string(index=False) if len(R) else "(none)",flush=True)
json.dump(dict(n_selected=len(rows),elapsed_s=float(time.time()-t0)),open(os.path.join(OUT,"pixel_counts.json"),"w"),indent=1)
print("05 DONE",round(time.time()-t0,1),flush=True)
