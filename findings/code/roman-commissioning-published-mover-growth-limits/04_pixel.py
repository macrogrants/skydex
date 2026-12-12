import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, requests, math, sys
from scipy.spatial import cKDTree
B="https://stpubdata.s3.amazonaws.com/roman/public/"
UA={"User-Agent":"RomanActiveAstSearch/1.0 (public-data research)"}
OUT="work/muse_activeast"; TMP=f"{OUT}/tmp_img"; os.makedirs(TMP,exist_ok=True); os.makedirs(f"{OUT}/figures",exist_ok=True)
RADII=[2,4,8,16,24]
def aperture(img,err,x,y,r,sub=3):
    x0,x1=int(np.floor(x-r-1)),int(np.ceil(x+r+1)); y0,y1=int(np.floor(y-r-1)),int(np.ceil(y+r+1))
    if x0<0 or y0<0 or x1>=img.shape[1] or y1>=img.shape[0]: return np.nan,np.nan,0.0
    yy,xx=np.mgrid[y0:y1+1,x0:x1+1]; w=np.zeros(yy.shape)
    for dy in ((np.arange(sub)+0.5)/sub-0.5):
        for dx in ((np.arange(sub)+0.5)/sub-0.5):
            w+=((xx+dx-x)**2+(yy+dy-y)**2)<=r*r
    w/=sub*sub; c=img[y0:y1+1,x0:x1+1].astype(float)
    f=float(np.nansum(w*np.where(np.isfinite(c),c,0.0)))
    e=float(np.sqrt(np.nansum((w*np.where(np.isfinite(err[y0:y1+1,x0:x1+1]),err[y0:y1+1,x0:x1+1],0.0))**2))) if err is not None else np.nan
    return f,e,float(w.sum())
def background(img,x,y,r1=20,r2=30):
    x0,x1=int(np.floor(x-r2-1)),int(np.ceil(x+r2+2)); y0,y1=int(np.floor(y-r2-1)),int(np.ceil(y+r2+2))
    if x0<0 or y0<0 or x1>img.shape[1] or y1>img.shape[0]: return np.nan
    c=img[y0:y1,x0:x1].astype(float); yy,xx=np.mgrid[y0:y1,x0:x1]; rr=np.hypot(xx-x,yy-y); v=c[(rr>=r1)&(rr<=r2)]
    return float(np.nanmedian(v)) if np.isfinite(v).sum()>50 else np.nan
def moments(img,x,y,bkg,pa_pix_rad,r=8):
    x0,x1=int(np.floor(x-r-1)),int(np.ceil(x+r+1)); y0,y1=int(np.floor(y-r-1)),int(np.ceil(y+r+1))
    if x0<0 or y0<0 or x1>=img.shape[1] or y1>=img.shape[0]: return dict(sig_along=np.nan,sig_perp=np.nan,ell=np.nan,pa_pix_deg=np.nan,cen_dx=np.nan,cen_dy=np.nan)
    yy,xx=np.mgrid[y0:y1+1,x0:x1+1]; c=img[y0:y1+1,x0:x1+1].astype(float)-bkg
    m=np.hypot(xx-x,yy-y)<=r; w=np.where(m&np.isfinite(c),np.maximum(c,0.0),0.0); sw=w.sum()
    if sw<=0: return dict(sig_along=np.nan,sig_perp=np.nan,ell=np.nan,pa_pix_deg=np.nan,cen_dx=np.nan,cen_dy=np.nan)
    dx=xx-x; dy=yy-y; cx=(w*dx).sum()/sw; cy=(w*dy).sum()/sw
    ux,uy=math.cos(pa_pix_rad),math.sin(pa_pix_rad); along=dx*ux+dy*uy; perp=-dx*uy+dy*ux
    sa=math.sqrt(max((w*(along-(w*along).sum()/sw)**2).sum()/sw,0)); sp=math.sqrt(max((w*(perp-(w*perp).sum()/sw)**2).sum()/sw,0))
    cxx=(w*(dx-cx)**2).sum()/sw; cyy=(w*(dy-cy)**2).sum()/sw; cxy=(w*(dx-cx)*(dy-cy)).sum()/sw
    tr=cxx+cyy; disc=math.sqrt(max((cxx-cyy)**2/4+cxy**2,0)); l1,l2=tr/2+disc,max(tr/2-disc,0)
    ell=1-math.sqrt(l2/l1) if l1>0 else np.nan
    pa=0.5*math.degrees(math.atan2(2*cxy,cxx-cyy))
    return dict(sig_along=sa,sig_perp=sp,ell=ell,pa_pix_deg=pa,cen_dx=cx,cen_dy=cy)
def measure_point(img,err,x,y,pa):
    b=background(img,x,y); Fs={}; Es={}
    for r in RADII:
        f,e,a=aperture(img,err,x,y,r); Fs[r]=f-b*a if np.isfinite(f) and np.isfinite(b) else np.nan; Es[r]=e
    return Fs,Es,b,moments(img,x,y,b,pa)
def tan_project(ra,dec,ra0,dec0):
    xi=(ra-ra0)*np.cos(np.radians(dec0))*3600.0; eta=(dec-dec0)*3600.0; return xi,eta
def fetch_cat(prog,exp,det,filt):
    fn=f"{TMP}/{exp}_wfi{det:02d}_{filt}_cat.parquet"
    if not os.path.exists(fn):
        r=requests.get(B+f"{prog}/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet",headers=UA,timeout=300); r.raise_for_status(); open(fn,"wb").write(r.content)
    return pd.read_parquet(fn),fn
def download_cal(prog,exp,det,filt):
    stem=f"{exp}_wfi{det:02d}_{filt}"; p=f"{TMP}/{stem}_cal.asdf"
    r=requests.get(B+f"{prog}/L2/{stem}_cal.asdf",headers=UA,timeout=900); r.raise_for_status(); open(p,"wb").write(r.content); return p
def measure_case(prog,exp,det,filt,tx,ty,mra,mdec,rateE,rateN,label,save_stamp=True):
    import asdf
    cat,cfn=fetch_cat(prog,exp,det,filt)
    xc="x_psf" if "x_psf" in cat else "x_centroid"; yc="y_psf" if "y_psf" in cat else "y_centroid"
    rac="ra_psf" if "ra_psf" in cat else "ra"; decc="dec_psf" if "dec_psf" in cat else "dec"
    xi,eta=tan_project(cat[rac].values.astype(float),cat[decc].values.astype(float),mra,mdec)
    near=np.hypot(xi,eta)<60; ok=near&np.isfinite(cat[xc].values)&np.isfinite(cat[yc].values)
    if ok.sum()<10: ok=(np.hypot(xi,eta)<180)&np.isfinite(cat[xc].values)&np.isfinite(cat[yc].values)
    A=np.c_[np.ones(int(ok.sum())),xi[ok],eta[ok]]
    cx_,*_=np.linalg.lstsq(A,cat[xc].values[ok].astype(float),rcond=None); cy_,*_=np.linalg.lstsq(A,cat[yc].values[ok].astype(float),rcond=None)
    J=np.array([[cx_[1],cx_[2]],[cy_[1],cy_[2]]])
    mpix=J@np.array([rateE or 0.0,rateN or 0.0]); pa_pix=math.atan2(mpix[1],mpix[0]) if np.hypot(*mpix)>0 else 0.0
    p=download_cal(prog,exp,det,filt)
    with asdf.open(p) as af:
        ro=af["roman"]; img=np.asarray(ro["data"]).astype(float); err=np.asarray(ro["err"]).astype(float) if "err" in ro else None
    os.remove(p)
    # controls from cat
    f8n=np.nan
    rows_m=np.hypot(cat[xc].values.astype(float)-tx,cat[yc].values.astype(float)-ty)
    jm=int(np.nanargmin(rows_m)); f8n=float(cat["psf_flux"].values[jm])
    pts=np.c_[cat[xc].values.astype(float),cat[yc].values.astype(float)]
    fin=np.isfinite(pts).all(1)&np.isfinite(cat["psf_flux"].values.astype(float))&(cat["psf_flux"].values.astype(float)>0)
    tree=cKDTree(pts[fin]); dd,_=tree.query(pts[fin],k=2); nn=dd[:,1]*0.11; fin_idx=np.nonzero(fin)[0]
    cand=[]
    for j,idx in enumerate(fin_idx):
        if nn[j]<3.0: continue
        if np.isfinite(f8n) and f8n>0 and not (f8n/3<cat["psf_flux"].values[idx]<f8n*3): continue
        if not (60<pts[idx,0]<4020 and 60<pts[idx,1]<4020): continue
        cand.append(idx)
    if len(cand)<10:
        cand=[idx for j,idx in enumerate(fin_idx) if nn[j]>=3.0 and 60<pts[idx,0]<4020 and 60<pts[idx,1]<4020]
        cand=sorted(cand,key=lambda i:-cat["psf_flux"].values[i])[:30]
    cand=cand[:40]; controls=[]; ratios=[]
    for idx in cand:
        x,y=pts[idx]; Fs,Es,b,mo=measure_point(img,err,x,y,pa_pix)
        if np.isfinite(Fs.get(4,np.nan)) and Fs[4]>0 and cat["aper04_flux"].values[idx]>0: ratios.append(cat["aper04_flux"].values[idx]/Fs[4])
        controls.append(dict(kind="control",label=label,exp=exp,det=det,x=float(x),y=float(y),G=(Fs[16]/Fs[4] if Fs.get(4) else np.nan),sig_perp=mo["sig_perp"],sig_along=mo["sig_along"],ell=mo["ell"],**{f"F{r}":Fs[r] for r in RADII},**{f"E{r}":Es[r] for r in RADII}))
    scale=float(np.median(ratios)) if ratios else np.nan
    Fs,Es,b,mo=measure_point(img,err,tx,ty,pa_pix)
    targ=dict(kind="target",label=label,prog=prog,exp=exp,filt=filt,det=det,x_pix=float(tx),y_pix=float(ty),scale_njy_per_pix=scale,n_controls=len(controls),G=(Fs[16]/Fs[4] if Fs.get(4) else np.nan),sig_perp=mo["sig_perp"],sig_along=mo["sig_along"],ell=mo["ell"],pa_pix_deg=mo["pa_pix_deg"],cen_dx_px=mo["cen_dx"],cen_dy_px=mo["cen_dy"],**{f"F{r}":Fs[r] for r in RADII},**{f"E{r}":Es[r] for r in RADII})
    disp=[]
    for nm,(dxi,deta) in dict(N=(0,30),S=(0,-30),E=(30,0),W=(-30,0)).items():
        dp=J@np.array([dxi,deta]); x2,y2=tx+dp[0],ty+dp[1]
        if not (60<x2<4020 and 60<y2<4020): continue
        Fd,Ed,bd,mod=measure_point(img,err,x2,y2,pa_pix)
        disp.append(dict(kind="disp_"+nm,label=label,exp=exp,det=det,x=float(x2),y=float(y2),G=(Fd[16]/Fd[4] if Fd.get(4) else np.nan),**{f"F{r}":Fd[r] for r in RADII}))
    if save_stamp:
        try:
            import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
            h=45; x0,x1=int(tx)-h,int(tx)+h+1; y0,y1=int(ty)-h,int(ty)+h+1
            sub=img[max(y0,0):y1,max(x0,0):x1]
            fig,ax=plt.subplots(figsize=(3.2,3.2)); ax.imshow(np.arcsinh(sub/(np.nanpercentile(sub,99) or 1)*5),cmap="gray",origin="lower")
            ax.plot([tx-max(x0,0)],[ty-max(y0,0)],"r+",ms=12,mew=2); ax.set_title(label[:70],fontsize=7); ax.axis("off")
            fig.savefig(f"{OUT}/figures/stamp_{label}.png",dpi=110,bbox_inches="tight"); plt.close(fig)
        except Exception as e: print("stamp fail",label,e)
    os.remove(cfn)
    return targ,controls,disp,img,err,J,pa_pix
if __name__=="__main__":
    # args: mode file listing cases (label,object,exp,filt,det,x,y,ra,dec,rateE,rateN) OR top1
    M=pd.read_csv(f"{OUT}/measurements_cat.csv"); M=M[M.match_ok==1]
    agg=pd.read_csv(f"{OUT}/object_aggregate.csv")
    mode=sys.argv[1] if len(sys.argv)>1 else "top1"
    cases=[]
    if mode=="top1":
        # highest prim_z object, its best-z exposure (labelled cross-check, not a pass verification unless screen_pass)
        tt=agg.sort_values("prim_z",ascending=False).iloc[0]; oid=tt.object
        g=M[M.object==oid].copy()
        praw="G16_z" if tt.prim=="G16" else "G84_z"; g=g[np.isfinite(g[praw])].sort_values(praw,ascending=False)
        r=g.iloc[0]; cases=[r]
        print(f"TOP1 cross-check object={oid} screen_pass={tt.screen_pass} exp={r.exp_id}")
    else:
        cols=["object","exp_id"]
        # passers: all matched exposures of screen_pass objects
        objs=agg[agg.screen_pass].object.tolist()
        for oid in objs:
            g=M[M.object==oid]
            for r in g.itertuples(): cases.append(r)
    trows=[]; crows=[]; drows=[]
    for r in cases:
        lab=f"{r.object}@{r.exp_id}_{int(r.det)}"
        prog=int(str(r.exp_id)[1:6])
        srow=pd.read_csv(f"{OUT}/sample.csv"); srow=srow[(srow.object==r.object)&(srow.exp_id==r.exp_id)].iloc[0]
        t,c,d,img,err,J,pa=measure_case(prog,str(r.exp_id),int(r.det),str(r.filt),float(r.x_psf),float(r.y_psf),float(srow.ra),float(srow.dec),float(r.rateE),float(r.rateN),lab)
        # recompute stats inline
        Gs=np.array([x["G"] for x in c],float); Gs=Gs[np.isfinite(Gs)]; med=np.median(Gs) if len(Gs) else np.nan; mad=1.4826*np.median(np.abs(Gs-med)) if len(Gs)>2 else np.nan
        t["G_ctrl_median"]=float(med); t["G_ctrl_mad"]=float(mad); t["G_excess"]=float(t["G"]-med) if np.isfinite(t["G"]) else np.nan
        t["G_excess_sig"]=float(mad) if np.isfinite(mad) else np.nan; t["G_z"]=float(t["G_excess"]/mad) if mad and mad>0 else np.nan
        sp=np.array([x["sig_perp"] for x in c],float); sp=sp[np.isfinite(sp)]
        t["sigperp_ctrl_median"]=float(np.median(sp)) if len(sp) else np.nan; t["sigperp_excess"]=float(t["sig_perp"]-np.median(sp)) if len(sp) and np.isfinite(t["sig_perp"]) else np.nan
        t["F8_nJy"]=float(t["F8"]*t["scale_njy_per_pix"]) if np.isfinite(t.get("scale_njy_per_pix",np.nan)) else np.nan
        t["F8_SN"]=float(t["F8_nJy"]/(t["E8"]*t["scale_njy_per_pix"])) if t.get("E8",0) and np.isfinite(t.get("scale_njy_per_pix",np.nan)) else np.nan
        t["object"]=r.object; trows.append(t); crows+=c; drows+=d
        print(lab, "G",t["G"],"excess",t["G_excess"],"z",t["G_z"],"F8SN",t["F8_SN"],"nctrl",len(c),flush=True)
    pd.DataFrame(trows).to_csv(f"{OUT}/pixel_measurements.csv",index=False)
    pd.DataFrame(crows).to_csv(f"{OUT}/pixel_controls.csv",index=False)
    pd.DataFrame(drows).to_csv(f"{OUT}/pixel_displaced.csv",index=False)
