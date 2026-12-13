import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import sys, traceback, json, time, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import rrlib as R, vlib_copy as V
import calcut_copy as CC
OUT=os.path.join(R.WORK,"results")
def ap_sum(data,px,py,rad):
    yy,xx=np.mgrid[0:data.shape[0],0:data.shape[1]]
    m=(xx-px)**2+(yy-py)**2<=rad**2
    v=data[m]; v=v[np.isfinite(v)]
    return float(v.sum()) if v.size else np.nan
def predict(refrow,inf,i):
    xr=float(refrow.x_psf); yr=float(refrow.y_psf)
    X=(inf.sx.values[i]+2044)+inf.axx.values[i]*(xr-2044)+inf.axy.values[i]*(yr-2044)
    Y=(inf.sy.values[i]+2044)+inf.ayx.values[i]*(xr-2044)+inf.ayy.values[i]*(yr-2044)
    return X,Y
def main():
    cand=pd.read_csv(os.path.join(OUT,"catalogue_passers.csv"))
    ogm=pd.read_csv(os.path.join(OUT,"ogle_matched.csv")) if os.path.exists(os.path.join(OUT,"ogle_matched.csv")) else pd.DataFrame()
    known=set()
    if len(ogm):
        kk=ogm[(ogm.cat_pass==True)]
        known=set(zip(kk.det.values,kk.sid.values))
    cand["is_ogle_known"]=[(d,s) in known for d,s in zip(cand.det.values,cand.sid.values)]
    unk=cand[~cand.is_ogle_known].sort_values("Z",ascending=False).head(12)
    ctrl=[]
    if len(ogm):
        kk=ogm[ogm.cat_pass==True].sort_values("Z",ascending=False)
        dense=kk[kk.nn<1.5].head(1); sparse=kk[kk.nn>=1.5].head(1)
        for _,r in pd.concat([dense,sparse]).iterrows():
            m=cand[(cand.det==r.det)&(cand.sid==r.sid)]
            if len(m): ctrl.append(m.iloc[0])
    targets=[]
    for _,r in unk.iterrows(): targets.append((r,"unknown"))
    for r in ctrl: targets.append((r,"ogle_control"))
    print("targets",[(t[1],t[0].det,int(t[0].sid)) for t in targets],flush=True)
    rows=[]; Qcache={}
    for ti,(r,kind) in enumerate(targets):
        det=str(r.det); sid=int(r.sid); f_ref=float(r.f_ref); A1=float(r.A1)
        inf=pd.read_csv(os.path.join(R.LC,det+"_d1_exposures.csv"))
        ref=pd.read_parquet(os.path.join(R.LC,det+"_d1_ref.parquet"))
        rpos=np.where(ref.sid.values==sid)[0]
        if len(rpos)==0:
            rows.append(dict(det=det,sid=sid,kind=kind,pix_status="ref_not_found")); continue
        refrow=ref.iloc[rpos[0]]
        mt=np.load(os.path.join(R.S1,det+"_d1_meta.npz")); good=mt["good"]; tg_all=mt["t"]
        if det not in Qcache:
            Q,npar,_nu=R.get_Q(det,good,1); Qcache[det]=(Q,npar)
        Q,npar=Qcache[det]
        row=R.row_index(det,1); rr=np.load(os.path.join(R.S1,det+"_d1_r.npy"),mmap_mode="r")
        y=np.array(rr[row[sid]][good],"f8")[None,:]; tg=tg_all[good]
        c,_rss,_nn,_extra=V.sinfit(tg,y,np.array([f_ref]),nharm=1,Q=Q)
        phmax=float(np.arctan2(c[0,2],c[0,1])/(2*np.pi)%1.0)  # a cos+b sin max at phase atan2(b,a)/2pi in cycles of (t*f)
        # phases in cycles: value = A cos(2pi f t - delta) ... use model over tg to find phase of max robustly
        ph_grid=np.linspace(0,1,400,endpoint=False)
        model_grid=c[0,1]*np.cos(2*np.pi*ph_grid)+c[0,2]*np.sin(2*np.pi*ph_grid)
        phmax=float(ph_grid[np.argmax(model_grid)]); phmin=float(ph_grid[np.argmin(model_grid)])
        phases_all=(tg_all*f_ref)%1.0
        def circdist(a,b): return np.abs(((a-b)+0.5)%1.0-0.5)
        gi=np.where(good)[0]
        sel=[]
        for centre,nwant in [(phmax,12),(phmin,12)]:
            cand_i=[int(i) for i in gi if circdist(phases_all[i],centre)<0.10]
            rng=np.random.default_rng(11+ti); rng.shuffle(cand_i); sel+=sorted(cand_i[:nwant])
        bright=sel[:12]; faint=sel[12:]
        mid=[int(i) for i in gi if circdist(phases_all[i],(phmax+0.25)%1.0)<0.10][:6]+[int(i) for i in gi if circdist(phases_all[i],(phmax+0.75)%1.0)<0.10][:6]
        need=sorted(set(sel+mid))
        meas={}; imgs={}
        try:
            for i in need:
                X,Y=predict(refrow,inf,i); exp=str(inf.exp.values[i])
                key="roman/public/1018/L2/%s_%s_f146_cal.asdf"%(exp,det)
                cut=CC.fetch_cutout(exp,det,int(round(X)),int(round(Y)),half=12,want_dq=False,key=key)
                data=cut["data"].astype("f8")*cut["njy_per_dn"]
                px=X-cut["x0"]; py=Y-cut["y0"]
                meas[i]=dict(t=float(tg_all[i]),ap25=ap_sum(data,px,py,2.5),ap6=ap_sum(data,px,py,6.0),ph=float(phases_all[i]))
                imgs[i]=(data,px,py)
            # latent: preceding exposure of first bright
            latent_fail=False; prev_info=""
            if bright:
                i0=min(bright)
                if i0>0:
                    X,Y=predict(refrow,inf,i0-1); exp=str(inf.exp.values[i0-1])
                    key="roman/public/1018/L2/%s_%s_f146_cal.asdf"%(exp,det)
                    cut=CC.fetch_cutout(exp,det,int(round(X)),int(round(Y)),half=12,want_dq=True,key=key)
                    data=cut["data"].astype("f8")*cut["njy_per_dn"]; px=X-cut["x0"]; py=Y-cut["y0"]
                    yy,xx=np.mgrid[0:data.shape[0],0:data.shape[1]]; near=(xx-px)**2+(yy-py)**2<=9
                    sat=bool((((cut["dq"]&2)!=0)&near).any()) if cut.get("dq") is not None else False
                    prevmax=float(np.nanmax(np.where(near,data,np.nan))) if near.any() else np.nan
                    medap=float(np.nanmedian([meas[i]["ap25"] for i in need]))
                    latent_fail=bool(sat or (np.isfinite(prevmax) and np.isfinite(medap) and prevmax>10*max(medap,1e-30)/28.0))
                    prev_info="sat=%s prevmax=%.3g medap28=%.3g"%(sat,prevmax,medap)
        except Exception as e:
            rows.append(dict(det=det,sid=sid,kind=kind,ra=float(r.ra),dec=float(r.dec),P_ref=float(r.P_ref),Z=float(r.Z),pix_status="fetch_failed: %r"%e)); traceback.print_exc(); print("fail",det,sid,e,flush=True); continue
        def stack(idxs):
            arrs=[]
            for i in idxs:
                if i not in imgs: continue
                data,px,py=imgs[i]; half=12; cy,cx=int(round(py)),int(round(px))
                out=np.full((25,25),np.nan)
                y0=max(0,half-cy); y1=min(25,half-cy+data.shape[0]); x0=max(0,half-cx); x1=min(25,half-cx+data.shape[0])
                if y1>y0 and x1>x0: out[y0:y1,x0:x1]=data[cy+y0-half:cy+y1-half,cx+x0-half:cx+x1-half]
                arrs.append(out)
            return np.nanmean(arrs,axis=0) if arrs else np.full((25,25),np.nan)
        diff=stack(bright)-stack(faint)
        yy,xx=np.mgrid[0:25,0:25]; w=np.where(np.isfinite(diff)&(diff>0),diff,0.0)
        tot=w.sum(); pk=np.nanmax(diff) if np.isfinite(diff).any() else np.nan
        pki=np.unravel_index(np.nanargmax(diff),diff.shape) if np.isfinite(diff).any() else (12,12)
        off=float(np.hypot(pki[1]-12,pki[0]-12))
        cen_off=float(np.hypot((w*xx).sum()/tot-12,(w*yy).sum()/tot-12)) if tot>0 else np.nan
        share=float(pk/tot) if tot>0 else np.nan
        # pixel amplitude fit at f_ref on ap25 series
        tt=np.array([meas[i]["t"] for i in need]); yyv=np.array([meas[i]["ap25"] for i in need],dtype="f8")
        medv=np.nanmedian(yyv); yn=yyv/medv-1
        M=np.c_[np.ones(len(tt)),np.cos(2*np.pi*f_ref*tt),np.sin(2*np.pi*f_ref*tt)]
        coef,res,_,_=np.linalg.lstsq(M,yn,rcond=None); mod=M@coef; dof=max(len(tt)-3,1)
        s2=np.nansum((yn-mod)**2)/dof; covm=s2*np.linalg.pinv(M.T@M); A_pix=float(np.hypot(coef[1],coef[2])); Aerr=float(np.sqrt(max(covm[1,1]+covm[2,2],0))/np.sqrt(2)) if np.isfinite(covm).all() else np.nan
        P1=bool(np.isfinite(A_pix) and np.isfinite(Aerr) and Aerr>0 and A_pix>3*Aerr and 0.4<=A_pix/max(A1,1e-12)<=2.5)
        P2=bool(off<=1.0); P3=bool(np.isfinite(cen_off) and cen_off<=1.0 and np.isfinite(share) and share<=0.60)
        pixpass=bool(P1 and P2 and P3 and not latent_fail)
        # neighbours within 2 arcsec from ref
        nb=[]
        try:
            dra=(ref.ra.values-float(r.ra))*np.cos(np.radians(float(r.dec)))*3600; ddec=(ref.dec.values-float(r.dec))*3600
            dd=np.hypot(dra,ddec); msk=(dd>0.05)&(dd<2.0)
            nb=[(float(dd[k]),int(ref.sid.values[k])) for k in np.where(msk)[0][:5]]
        except Exception: pass
        rows.append(dict(det=det,sid=sid,kind=kind,ra=float(r.ra),dec=float(r.dec),P_ref=float(r.P_ref),Z=float(r.Z),A1=A1,
                         pix_status="ok",A_pix=A_pix,A_pix_err=Aerr,ratio=A_pix/max(A1,1e-12),peak_off_px=off,cen_off_px=cen_off,share1=share,
                         P1=int(P1),P2=int(P2),P3=int(P3),latent_fail=int(latent_fail),latent_info=prev_info,pix_pass=int(pixpass),
                         n_bright=len(bright),n_faint=len(faint),nn_arcsec=float(r.nn) if "nn" in r else np.nan,neighbours=str(nb)))
        print(det,sid,kind,"pix_pass",pixpass,"Apix/A1",round(A_pix/max(A1,1e-12),2),"off",round(off,2),flush=True)
        pd.DataFrame(rows).to_csv(os.path.join(OUT,"pixel_vet.csv"),index=False)
    print("done")
if __name__=="__main__": main()
