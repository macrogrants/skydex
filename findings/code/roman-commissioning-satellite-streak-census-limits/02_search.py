import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys, time
sys.path.insert(0,"code")
import numpy as np, pandas as pd, cv2, asdf
from s3util import get
W="work/muse_satstreak"; TMP=f"{W}/tmp"; os.makedirs(TMP,exist_ok=True); os.makedirs(f"{W}/crops",exist_ok=True)
PIX=0.11; SATBIT=2
EXP=pd.read_csv(f"{W}/exposures_frozen.csv")
first_main={}
for _,r in EXP.iterrows():
    if r.cls=="first" and str(r.prog) not in first_main: first_main[str(r.prog)]=r.exp

def bg_sigma(data):
    s=data[::8,::8].ravel(); s=s[np.isfinite(s)]
    med=float(np.median(s)); sig=float(1.4826*np.median(np.abs(s-med)))
    return med,sig

def geom_candidates(mask):
    """Frozen Stage-A geometric cuts only. Returns list of dicts with pixel-coord moments."""
    nlab,labels,stats,cents=cv2.connectedComponentsWithStats(mask.astype(np.uint8),connectivity=8)
    out=[]
    H,Wd=mask.shape
    for lab in range(1,nlab):
        x,y,w,h,area=stats[lab]
        if area<150 or max(w,h)<80: continue
        sub=(labels[y:y+h,x:x+w]==lab)
        yy,xx=np.nonzero(sub); xf=xx.astype(float)+x; yf=yy.astype(float)+y
        cx=float(xf.mean()); cy=float(yf.mean())
        if cx<60 or cy<60 or cx>Wd-61 or cy>H-61: continue
        dx=xf-cx; dy=yf-cy
        cxx=float((dx*dx).mean()); cyy=float((dy*dy).mean()); cxy=float((dx*dy).mean())
        cov=np.array([[cxx,cxy],[cxy,cyy]]); vals,vecs=np.linalg.eigh(cov)
        lmin,lmax=float(vals[0]),float(vals[1])
        if lmax<=0 or lmin<0: continue
        L=float(np.sqrt(12*lmax)); axis=float(np.sqrt(lmax/max(lmin,1e-9))); wmin=float(np.sqrt(max(lmin,0)))
        if L<120 or axis<4.0 or wmin>4.0: continue
        vec=vecs[:,1]
        out.append(dict(lab=int(lab),bbox=(int(x),int(y),int(w),int(h)),n_pix=int(area),
                        cx=cx,cy=cy,L=L,axis=axis,wmin=wmin,dx=float(vec[0]),dy=float(vec[1]),
                        lam_max=lmax,lam_min=lmin))
    return out,labels,nlab

def diag_relaxed(mask):
    """Diagnostic only for positive control: elongated components L>=8pix, axis>=1.8, n>=10."""
    nlab,labels,stats,cents=cv2.connectedComponentsWithStats(mask.astype(np.uint8),connectivity=8)
    pas=[]; Ls=[]
    for lab in range(1,nlab):
        x,y,w,h,area=stats[lab]
        if area<10 or max(w,h)<6: continue
        sub=(labels[y:y+h,x:x+w]==lab); yy,xx=np.nonzero(sub)
        xf=xx.astype(float)+x; yf=yy.astype(float)+y; cx=xf.mean(); cy=yf.mean()
        dx=xf-cx; dy=yf-cy
        cov=np.cov(np.vstack([dx,dy])); vals,vecs=np.linalg.eigh(cov)
        if vals[1]<=0: continue
        L=float(np.sqrt(12*vals[1])); axis=float(np.sqrt(vals[1]/max(vals[0],1e-9)))
        if L>=8 and axis>=1.8:
            v=vecs[:,1]; pas.append(float(np.degrees(np.arctan2(v[1],v[0]))%180)); Ls.append(L)
    if not pas: return 0,np.nan,np.nan
    # circular median-ish: report median of doubled-angle resultant PA
    ang=np.radians(np.array(pas)*2); pa=float((np.degrees(np.arctan2(np.sin(ang).mean(),np.cos(ang).mean()))/2)%180)
    return len(pas),pa,float(np.median(Ls))

def verify_detail(data,dq,bkg,sig,cand,labels):
    x,y,w,h=cand["bbox"]; lab=cand["lab"]
    sub=(labels[y:y+h,x:x+w]==lab); yy,xx=np.nonzero(sub)
    xf=xx.astype(float)+x; yf=yy.astype(float)+y
    comp=data[yf.astype(int),xf.astype(int)]
    peak_snr=float((comp.max()-bkg)/sig) if len(comp) else np.nan
    dqcomp=dq[yf.astype(int),xf.astype(int)]
    sat_frac=float(np.mean((dqcomp & SATBIT)!=0)) if len(dqcomp) else np.nan
    dx,dy=cand["dx"],cand["dy"]; cx,cy=cand["cx"],cand["cy"]; L=cand["L"]
    # straightness RMS perpendicular offset of component pixels
    perp=-(xf-cx)*dy+(yf-cy)*dx
    rms_perp=float(np.sqrt(np.mean(perp**2))) if len(perp) else np.nan
    # along-axis samples
    ts=np.arange(-0.45*L,0.45*L+1e-9,2.0)
    xs=np.round(cx+ts*dx).astype(int); ys=np.round(cy+ts*dy).astype(int)
    ok=(xs>=0)&(xs<data.shape[1])&(ys>=0)&(ys<data.shape[0])
    vals=np.full(len(ts),bkg); vals[ok]=data[ys[ok],xs[ok]]
    frac_line=float(np.mean(vals>bkg+3*sig)) if len(vals) else np.nan
    mean_snr=float(np.mean((vals-bkg)/sig)) if len(vals) else np.nan
    # station widths (perpendicular second moment, weights = excess clipped)
    offs=np.arange(-10,11,1.0); widths=[]
    for f in (-0.4,-0.2,0.0,0.2,0.4):
        t=f*L; sx=cx+t*dx; sy=cy+t*dy; px,py=-dy,dx
        sxv=np.round(sx+offs*px).astype(int); syv=np.round(sy+offs*py).astype(int)
        ok2=(sxv>=0)&(sxv<data.shape[1])&(syv>=0)&(syv<data.shape[0])
        vv=np.zeros(len(offs)); vv[ok2]=data[syv[ok2],sxv[ok2]]
        wt=np.clip(vv-bkg,0,None); wt=np.where(vv>bkg+3*sig,wt,0.0)
        if wt.sum()>0:
            mu=float((wt*offs).sum()/wt.sum()); var=float((wt*(offs-mu)**2).sum()/wt.sum()); widths.append(float(np.sqrt(max(var,0))))
        else: widths.append(np.nan)
    widths=np.array(widths,float); medw=float(np.nanmedian(widths)) if np.isfinite(widths).any() else np.nan
    width_ok=bool(np.isfinite(medw) and medw<=4.0 and np.all(np.isfinite(widths)) and np.all(widths>=0.5*medw) and np.all(widths<=2.0*medw))
    # Hough on bbox+10 binary crop
    x0=max(x-10,0); y0=max(y-10,0); x1=min(x+w+10,labels.shape[1]); y1=min(y+h+10,labels.shape[0])
    crop=((labels[y0:y1,x0:x1]==lab).astype(np.uint8))*255
    hough_len=np.nan; hough_pa=np.nan; hough_agree=False
    try:
        lines=cv2.HoughLinesP(crop,1,np.pi/180,threshold=max(30,int(0.5*L)),minLineLength=int(0.6*L),maxLineGap=5)
        if lines is not None and len(lines):
            best=None
            for ln in lines[:,0,:]:
                ll=float(np.hypot(ln[2]-ln[0],ln[3]-ln[1])); pa=float(np.degrees(np.arctan2(ln[3]-ln[1],ln[2]-ln[0]))%180)
                if best is None or ll>best[0]: best=(ll,pa)
            hough_len,hough_pa=best
            pa_pca=float(np.degrees(np.arctan2(dy,dx))%180)
            dpa=abs(hough_pa-pa_pca)%180; dpa=min(dpa,180-dpa)
            hough_agree=bool(dpa<=10)
    except Exception:
        pass
    pix_pass=bool(frac_line>=0.70 and width_ok and rms_perp<=3.0 and sat_frac<=0.05)
    ex=cx+dx*L/2; ey=cy+dy*L/2; ex2=cx-dx*L/2; ey2=cy-dy*L/2
    return dict(peak_snr=peak_snr,sat_frac=sat_frac,rms_perp_pix=rms_perp,frac_line=frac_line,
                mean_snr_along=mean_snr,med_width_pix=medw,width_ok=width_ok,
                hough_len_pix=hough_len,hough_pa_pix=hough_pa,hough_agree=hough_agree,
                pix_pass=pix_pass,x1=float(ex),y1=float(ey),x2=float(ex2),y2=float(ey2),
                pa_pix=float(np.degrees(np.arctan2(dy,dx))%180))

def wcs_convert(prog,exp,filt,det,cands):
    fl=str(filt).lower(); key=f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{fl}_wcs.asdf"; dest=f"{TMP}/wcs_tmp.asdf"
    out=[]
    try:
        get(key,dest)
        with asdf.open(dest) as af:
            w=af["roman"].wcs_l2
            for c in cands:
                def conv(px,py):
                    r=w.pixel_to_world(px,py); return float(r.ra.deg), float(r.dec.deg)
                ra1,dec1=conv(c["x1"],c["y1"]); ra2,dec2=conv(c["x2"],c["y2"]); ram,decm=conv(c["cx"],c["cy"])
                dra=(ra1-ra2)*np.cos(np.radians(decm)); pa=float(np.degrees(np.arctan2(dra,dec1-dec2))%180)
                out.append((ra1,dec1,ra2,dec2,ram,decm,pa))
    except Exception as e:
        out=[(np.nan,)*7 for _ in cands]
    finally:
        if os.path.exists(dest): os.remove(dest)
    return out

cand_rows=[]; frame_rows=[]; t00=time.time()
for _,r in EXP.iterrows():
    prog=str(r.prog); exp=str(r.exp); filt=str(r.filt); cls=str(r.cls)
    dets=[1,9,17]
    fl=filt.lower()
    for det in dets:
        key=f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{fl}_cal.asdf"; dest=f"{TMP}/cal_tmp.asdf"
        t0=time.time()
        try:
            get(key,dest)
            with asdf.open(dest) as af:
                ro=af["roman"]; data=np.asarray(ro["data"],dtype=np.float32); dq=np.asarray(ro["dq"])
        except Exception as e:
            frame_rows.append(dict(prog=prog,exp=exp,filt=filt,cls=cls,det=det,exptime=float(r.exptime),status=f"DOWNLOAD_FAIL {e}",n_cand=0,n_rot=np.nan,n_flip=np.nan,n_inv=np.nan,diag_n=np.nan,diag_pa=np.nan,diag_Lmed=np.nan))
            print("FAIL",prog,exp,det,e,flush=True); continue
        finally:
            if os.path.exists(dest): os.remove(dest)
        bkg,sig=bg_sigma(data)
        mask=(data>bkg+5*sig)
        cands,labels,nlab=geom_candidates(mask)
        # controls (geometric counts on transformed masks)
        n_rot=len(geom_candidates(np.rot90(mask))[0]); n_flip=len(geom_candidates(np.fliplr(mask))[0])
        mask_neg=(data<bkg-5*sig); n_inv=len(geom_candidates(mask_neg)[0])
        diag_n,diag_pa,diag_L=float("nan"),np.nan,np.nan
        if cls=="poscontrol": diag_n,diag_pa,diag_L=diag_relaxed(mask)
        # save crop for injections: wfi09 centre of first main exposure per program
        if cls=="first" and det==9 and exp==first_main.get(prog):
            np.savez_compressed(f"{W}/crops/crop_{prog}_{exp}_wfi09.npz",data=data[1536:2560,1536:2560],dq=dq[1536:2560,1536:2560],bkg=bkg,sig=sig)
        # details for candidates passing peak cut (Stage A complete)
        kept=[]
        for c in cands:
            d=verify_detail(data,dq,bkg,sig,c,labels)
            if not (d["peak_snr"]>=8): continue
            d.update(c); kept.append(d)
        if kept:
            wcsres=wcs_convert(prog,exp,filt,det,kept)
        else: wcsres=[]
        for d,wr in zip(kept,wcsres):
            ra1,dec1,ra2,dec2,ram,decm,pasky=wr
            cand_rows.append(dict(prog=prog,exp=exp,filt=filt,cls=cls,det=det,exptime=float(r.exptime),start=str(r.start),
                cx=d["cx"],cy=d["cy"],x1=d["x1"],y1=d["y1"],x2=d["x2"],y2=d["y2"],ra1=ra1,dec1=dec1,ra2=ra2,dec2=dec2,ra_mid=ram,dec_mid=decm,
                length_pix=d["L"],length_arcsec=d["L"]*PIX,axis=d["axis"],width_pix=d["wmin"],n_pix=d["n_pix"],
                pa_pix=d["pa_pix"],pa_sky=pasky,peak_snr=d["peak_snr"],mean_snr_along=d["mean_snr_along"],frac_line=d["frac_line"],
                med_width_pix=d["med_width_pix"],width_ok=d["width_ok"],rms_perp_pix=d["rms_perp_pix"],sat_frac=d["sat_frac"],
                hough_len_pix=d["hough_len_pix"],hough_pa_pix=d["hough_pa_pix"],hough_agree=d["hough_agree"],pix_pass=d["pix_pass"],
                bkg=bkg,sig=sig))
        frame_rows.append(dict(prog=prog,exp=exp,filt=filt,cls=cls,det=det,exptime=float(r.exptime),status="OK",bkg=bkg,sig=sig,
                               ncomp=int(nlab-1),n_geom=len(cands),n_cand=len(kept),n_rot=n_rot,n_flip=n_flip,n_inv=n_inv,
                               diag_n=diag_n,diag_pa=diag_pa,diag_Lmed=diag_L,sec=round(time.time()-t0,1)))
        pd.DataFrame(frame_rows).to_csv(f"{W}/frame_log.csv",index=False)
        pd.DataFrame(cand_rows).to_csv(f"{W}/candidates_stageA.csv",index=False)
        print(f"{prog} {exp} wfi{det:02d} {cls} cand={len(kept)} inv={n_inv} {time.time()-t0:.1f}s elapsed={time.time()-t00:.0f}s",flush=True)
        del data,dq,mask,labels
        if os.path.exists(dest): os.remove(dest)
print("DONE frames",len(frame_rows),"cands",len(cand_rows),"sec",round(time.time()-t00,1))
