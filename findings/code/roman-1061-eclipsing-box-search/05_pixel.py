import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Pixel vetting adapted from muse_1061varnative 05_pixel.py (calio copied from
# muse_1061varnative, which took it from muse_kepvarnative). Here in-eclipse vs
# out-of-eclipse points of the frozen BLS window, plus saved stamps.
import sys,json,time
import numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import blslib
import calio
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT=os.getcwd(); OUT=os.path.join(ROOT,"work/muse_1061ebls/results"); W=os.path.join(ROOT,"work/muse_1061ebls"); ST=os.path.join(W,"stamps"); os.makedirs(ST,exist_ok=True); t0=time.time()
D=pd.read_csv(os.path.join(OUT,"dispositions.csv")); P=pd.read_parquet(os.path.join(OUT,"lightcurves.parquet"))
PREF=["F062","F158","F106","F146","F213"]
def pick():
    sel=[]
    for _,r in D[D.unknown_prepixel==True].sort_values("dchi2",ascending=False).iterrows(): sel.append((int(r.idx),"UNKNOWN"))
    if len(sel)<6:
        for _,r in D[D.tier=="PASS"].sort_values("dchi2",ascending=False).iterrows():
            if int(r.idx) not in [s[0] for s in sel]: sel.append((int(r.idx),"PASS_DIAGNOSTIC"))
    if len(sel)<6:
        for _,r in D.sort_values("dchi2",ascending=False).iterrows():
            if int(r.idx) not in [s[0] for s in sel]: sel.append((int(r.idx),"NEAR_MISS_DIAGNOSTIC"))
    return sel[:6]
sel=pick(); print("pixel cap6",sel,flush=True)
# per-filter exposure order (by t) for latent predecessor lookup
exp_order={}
R0=pd.read_csv(os.path.join(OUT,"bls_results.csv"))
for f in PREF:
    sub=P[P.filt==f]; exps=sorted(sub.exp.unique().tolist(), key=lambda e: float(sub[sub.exp==e].t.iloc[0]))
    exp_order[f]=exps
def aperture(data,x,y):
    h,w=data.shape; xi=int(round(x)); yi=int(round(y)); Rr=16
    x0=max(0,xi-Rr); x1=min(w,xi+Rr+1); y0=max(0,yi-Rr); y1=min(h,yi+Rr+1)
    stamp=data[y0:y1,x0:x1].astype(float); yy,xx=np.mgrid[y0:y1,x0:x1]; r2=(xx-x)**2+(yy-y)**2
    ap=r2<=16.0; ann=(r2>=81.0)&(r2<=169.0); sky=float(np.median(stamp[ann])) if ann.sum()>10 else 0.0
    flux=float(stamp[ap].sum()-sky*ap.sum()); wgt=np.clip(np.where(r2<=36.0,stamp-sky,0.0),0,None)
    if wgt.sum()>0: cx=float((wgt*(xx+0.5)).sum()/wgt.sum()); cy=float((wgt*(yy+0.5)).sum()/wgt.sum())
    else: cx=cy=np.nan
    return flux,sky,(float(np.hypot(cx-(x+0.5),cy-(y+0.5))) if np.isfinite(cx) else np.nan),stamp,x0,y0
def flux_njy(m): return float(10**((31.4-float(m))/2.5))
def latent(exp,filt,det,x,y):
    order=exp_order.get(filt,[])
    if exp not in order: return "NOT_IN_FILTER_ORDER"
    i=order.index(exp); out=[]
    for die in (1,2):
        j=i-die
        if j<0: out.append(f"ie-{die}:none"); continue
        q=P[(P.exp==order[j])&(P.det==det)]
        if len(q)==0: out.append(f"ie-{die}:no_seed_rows"); continue
        dist=np.hypot(q.x_psf.values-x,q.y_psf.values-y); k=int(np.argmin(dist))
        out.append(f"ie-{die}:mindist={dist[k]:.2f}px_mag={q.mag.values[k]:.2f}")
    return ";".join(out)
rows=[]; stamps=[]
for idx,label in sel:
    rrow=R0[R0.idx==idx].iloc[0]
    g=P[P.idx==idx].copy().reset_index(drop=True)
    t=g.t.values.astype(float); y=g.mag_corr.values.astype(float); w=1/g.sigma.values.astype(float)**2; fl=g.filt.values.astype(str)
    ex=blslib.exact_fit(t,y,w,fl,float(rrow.f_best),float(rrow.q),int(rrow.startbin))
    m_in=ex["in_mask"]
    # filter with most in-eclipse points, tie-break PREF order
    counts={f:int((m_in&(fl==f)).sum()) for f in PREF}
    filt=max(PREF,key=lambda f:(counts[f],-PREF.index(f)))
    gi=g[(g.filt==filt)]
    ii_in=np.where(((g.filt.values==filt)&m_in))[0]; ii_out=np.where(((g.filt.values==filt)&(~m_in)))[0]
    if len(ii_in)==0 or len(ii_out)==0:
        rows.append(dict(idx=idx,selection_label=label,pixel_verdict="PIXEL_NOT_MEASURED",error=f"no in/out points in chosen filter {filt} counts={counts}")); continue
    r_in=g.iloc[ii_in[np.argmax(g.mag_corr.values[ii_in])]]
    r_out=g.iloc[ii_out[np.argmin(g.mag_corr.values[ii_out])]]
    rec=dict(idx=idx,selection_label=label,chosen_filter=filt,n_in_filter=int(len(ii_in)),n_out_filter=int(len(ii_out)),
             in_exp=str(r_in.exp),in_det=int(r_in.det),in_x=float(r_in.x_psf),in_y=float(r_in.y_psf),in_mag=float(r_in.mag_corr),
             out_exp=str(r_out.exp),out_det=int(r_out.det),out_x=float(r_out.x_psf),out_y=float(r_out.y_psf),out_mag=float(r_out.mag_corr))
    meas={}; ok=True; stampdata={}
    for tag,r in (("in",r_in),("out",r_out)):
        key=f"roman/public/1061/L2/{r.exp}_wfi{int(r.det):02d}_{str(r.filt).lower()}_cal.asdf"
        try:
            arr,meta=calio.read_cal(key,names=("data","dq"),nchunk=1); data=arr["data"].astype(float)*float(meta["njy_per_pix"])
            flux,sky,off,stamp,x0,y0=aperture(data,float(r.x_psf),float(r.y_psf))
            q=P[(P.exp==r.exp)&(P.det==int(r.det))]; dist=np.sort(np.hypot(q.x_psf.values-float(r.x_psf),q.y_psf.values-float(r.y_psf))) if len(q) else np.array([np.nan])
            nn=float(dist[1]) if len(dist)>1 else np.nan; n9=int((dist<9).sum()-1) if len(dist) else 0
            meas[tag]=dict(flux=flux,off=off); stampdata[tag]=(stamp,float(r.x_psf)-x0,float(r.y_psf)-y0,sky)
            rec[tag+"_flux_njy"]=flux; rec[tag+"_centroid_off_px"]=off; rec[tag+"_nn_px_catalogue_seeds"]=nn; rec[tag+"_nwithin9px_seeds"]=n9
            print("idx",idx,tag,"flux",round(flux,1),"off",round(off,3) if np.isfinite(off) else off,"elapsed",round(time.time()-t0,1),flush=True)
        except Exception as e: ok=False; rec[tag+"_error"]=repr(e)[:240]; print("idx",idx,tag,"ERR",repr(e)[:160],flush=True)
    if ok and len(meas)==2:
        pdiff=meas["in"]["flux"]-meas["out"]["flux"]  # expect negative: in-eclipse fainter
        cdiff=flux_njy(r_in.mag_corr)-flux_njy(r_out.mag_corr)
        ratio=pdiff/cdiff if cdiff else np.nan
        rec.update(pixel_diff_njy=float(pdiff),catalogue_diff_njy=float(cdiff),diff_ratio=float(ratio))
        cent=bool(np.isfinite(meas["in"]["off"]) and meas["in"]["off"]<1.5 and np.isfinite(meas["out"]["off"]) and meas["out"]["off"]<1.5)
        blend=bool(rec.get("in_nwithin9px_seeds",0)>0 or rec.get("out_nwithin9px_seeds",0)>0)
        sign=bool(np.sign(pdiff)==np.sign(cdiff) and pdiff!=0); rok=bool(np.isfinite(ratio) and 0.3<=ratio<=3.0)
        rec["centroid_ok"]=cent; rec["blend_seeds"]=blend
        rec["pixel_verdict"]="PIXEL_PASS" if (sign and rok and cent and not blend) else "PIXEL_FAIL"
        rec["latent_in"]=latent(str(r_in.exp),str(r_in.filt),int(r_in.det),float(r_in.x_psf),float(r_in.y_psf))
        rec["latent_out"]=latent(str(r_out.exp),str(r_out.filt),int(r_out.det),float(r_out.x_psf),float(r_out.y_psf))
        if rec["pixel_verdict"]=="PIXEL_PASS": rec["pixel_verdict"]="PIXEL_PASS_CATALOGUE_LEVEL_LATENT_ONLY"
        # stamp montage per object: in, out, out-in (positive at source if eclipse real)
        try:
            fig,axes=plt.subplots(1,3,figsize=(9,3))
            for ax,tag in zip(axes,("in","out")):
                st,cx,cy,sky=stampdata[tag]
                xi=int(round(cx)); yi=int(round(cy)); sub=st[max(0,yi-12):yi+13,max(0,xi-12):xi+13]
                ax.imshow(sub,origin="lower",vmin=np.nanpercentile(sub,2),vmax=np.nanpercentile(sub,98),cmap="gray")
                ax.set_title(f"idx {idx} {tag} ({filt})",fontsize=8); ax.set_xticks([]); ax.set_yticks([])
            si,_,_,_=stampdata["in"]; so,_,_,_=stampdata["out"]
            # stamps may differ in size if near edge: crop to common min shape centred roughly; use simple crop to min dims
            h=min(si.shape[0],so.shape[0]); wmin=min(si.shape[1],so.shape[1])
            d=(so[:h,:wmin]-si[:h,:wmin]); axes[2].imshow(d,origin="lower",vmin=np.nanpercentile(d,2),vmax=np.nanpercentile(d,98),cmap="gray")
            axes[2].set_title(f"out-in diff idx {idx}",fontsize=8); axes[2].set_xticks([]); axes[2].set_yticks([])
            fig.tight_layout(); p=os.path.join(ST,f"stamp_idx{idx}.png"); fig.savefig(p,dpi=110); plt.close(fig); stamps.append(p)
            rec["stamp_file"]=os.path.basename(p)
        except Exception as e: rec["stamp_error"]=repr(e)[:200]
    else: rec["pixel_verdict"]="PIXEL_NOT_MEASURED"
    rows.append(rec)
R=pd.DataFrame(rows); R.to_csv(os.path.join(OUT,"pixel_results.csv"),index=False)
print(R[["idx","selection_label","pixel_verdict","diff_ratio"]].to_string(index=False) if len(R) else "(none)",flush=True)
json.dump(dict(n_selected=len(rows),stamps=[os.path.basename(s) for s in stamps],elapsed_s=float(time.time()-t0)),open(os.path.join(OUT,"pixel_counts.json"),"w"),indent=1)
print("05 DONE",round(time.time()-t0,1),flush=True)
