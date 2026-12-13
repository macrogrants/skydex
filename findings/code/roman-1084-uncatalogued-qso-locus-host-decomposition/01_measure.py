import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, time, numpy as np, pandas as pd
sys.path.insert(0,"code/highz")
import l3io
from scipy.optimize import nnls
from scipy.signal import fftconvolve
from scipy import ndimage
PX=0.055; BASE="the project root"
OUT=f"{BASE}/work/muse_qsohosts/results"; ST=f"{BASE}/work/muse_qsohosts/stamps"
os.makedirs(OUT,exist_ok=True); os.makedirs(ST,exist_ok=True)
SAMP=pd.read_csv(f"{OUT}/sample.csv",dtype={"prog":str})
HS=[0.08,0.12,0.18,0.27,0.40,0.60,0.90]
def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception: return 0.0
def gate(wait_max=7200):
    t0=time.time()
    while load1()>=27:
        if time.time()-t0>wait_max: raise RuntimeError("load gate timeout >=27")
        print("gate wait load=%.2f" % load1(),flush=True); time.sleep(20)
metas={}
def meta(prog):
    if prog not in metas:
        m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob(f"{BASE}/work/muse_redcompact/cat_links/{prog}/meta_*.csv")],ignore_index=True).drop_duplicates(["cell","visit","filt"])
        m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
        metas[prog]={(r.cell,str(r.visit),r.filt):r.ckey for r in m.itertuples()}
    return metas[prog]
CATC={}
def load_cat(prog,cell):
    k=(prog,cell)
    if k not in CATC:
        c=pd.read_parquet(f"{BASE}/work/muse_redcompact/cat_links/{prog}/{cell}.parquet")
        c["visit"]=c.visit.astype(str); c["filt"]=c.filt.astype(str); CATC[k]=c
    return CATC[k]
def peak_offset(arr,x,y,swap):
    h=10; xi,yi=int(round(x)),int(round(y))
    sub=arr[yi-h:yi+h+1,xi-h:xi+h+1] if not swap else arr[xi-h:xi+h+1,yi-h:yi+h+1]
    if sub.size==0 or not np.isfinite(sub).any(): return np.inf
    j=np.nanargmax(sub); dy,dx=np.unravel_index(j,sub.shape); return float(np.hypot(dx-h,dy-h))
CACHE={}
def get_array(key):
    if key in CACHE: return CACHE[key]
    gate(); last=None
    for attempt in range(5):
        try:
            a=np.asarray(l3io.read_array(key,"data")); break
        except Exception as e:
            last=e; print("retry",attempt,key,repr(e),flush=True); time.sleep(5*(attempt+1))
    else: raise last
    CACHE.clear(); CACHE[key]=a; return a
def extract(arr,x,y,R):
    xi,yi=int(round(x)),int(round(y))
    sub=arr[max(yi-R,0):yi+R+1, max(xi-R,0):xi+R+1].astype("f8")
    out=np.full((2*R+1,2*R+1),np.nan)
    y0=max(R-(yi-max(yi-R,0)),0); x0=max(R-(xi-max(xi-R,0)),0)
    out[y0:y0+sub.shape[0],x0:x0+sub.shape[1]]=sub
    return out,xi,yi
def sky_sigma(sub,R):
    yy,xx=np.mgrid[0:sub.shape[0],0:sub.shape[1]]
    r=np.hypot(xx-R,yy-R)
    ann=sub[(r>=25)&(r<=40)]
    sky=float(np.nanmedian(ann))
    sig=1.4826*float(np.nanmedian(np.abs(ann-np.nanmedian(ann))))
    if not np.isfinite(sig) or sig<=0: sig=float(np.nanstd(ann)) if np.isfinite(np.nanstd(ann)) else 1.0
    return sky,sig
def centroid(sub_sky,R):
    yy,xx=np.mgrid[0:sub_sky.shape[0],0:sub_sky.shape[1]]
    r=np.hypot(xx-R,yy-R); m=(r<=0.3/PX)&(sub_sky>0)
    if m.sum()>3 and np.nansum(sub_sky[m])>0:
        cx=float(np.nansum(xx[m]*sub_sky[m])/np.nansum(sub_sky[m])); cy=float(np.nansum(yy[m]*sub_sky[m])/np.nansum(sub_sky[m]))
        if np.hypot(cx-R,cy-R)<=0.3/PX: return cx,cy
    return float(R),float(R)
def psf_template(arr2,x,y):
    R=45; sub,xi,yi=extract(arr2,x,y,R); sky,sig=sky_sigma(sub,R); s=sub-sky
    ps=np.clip(s[R-20:R+21,R-20:R+21],0,None)
    yy,xx=np.mgrid[0:41,0:41]; rr=np.hypot(xx-20,yy-20); ps[rr>18]=0.0
    tot=ps.sum()
    if tot<=0 or not np.isfinite(tot): return None,sky,sig,np.nan
    ps=ps/tot
    yy2,xx2=np.mgrid[0:sub.shape[0],0:sub.shape[1]]; r2=np.hypot(xx2-R,yy2-R)
    sum20=float(np.nansum(s[r2<=20]))
    return ps,sky,sig,sum20
def templates(psf41,fitmask,dygrid,dxgrid,shift=(0.0,0.0)):
    pt=np.zeros((43,43)); pt[1:42,1:42]=psf41
    if shift[0]!=0.0 or shift[1]!=0.0:
        pt=ndimage.shift(pt,(shift[1],shift[0]),order=3,mode="constant",cval=0.0)
        pt=np.clip(pt,0,None)
    def renorm(t):
        tt=t.copy(); m=fitmask; s=np.nansum(tt[m])
        return tt/s if s>0 and np.isfinite(s) else tt
    out={0.0:renorm(pt)}
    L=85; yy,xx=np.mgrid[0:L,0:L]; rr=np.hypot(xx-42,yy-42)*PX
    for h in HS:
        e=np.exp(-rr/h); e[rr>3.0]=0.0
        conv=fftconvolve(e,psf41,mode="same")
        t=conv[42-21:42+22,42-21:42+22]
        out[h]=renorm(t)
    return out
def fit_stamp(data43,psf41,mask43,sigma,shift=(0.0,0.0)):
    yy,xx=np.mgrid[0:43,0:43]; dx=xx-21; dy=yy-21
    fitmask=(np.hypot(dx,dy)<=22)&(~mask43)&np.isfinite(data43)
    tmpl=templates(psf41,fitmask,dy,dx,shift=shift)
    y=data43[fitmask]
    def dofit(cols):
        X=np.column_stack([tmpl[c][fitmask] for c in cols])
        coef,_=nnls(X,y)
        resid=y-X@coef; chi2=float(np.sum((resid/max(sigma,1e-30))**2))
        return coef,chi2,X
    coef0,chi20,X0=dofit([0.0])
    best=None
    for h in HS:
        coef,chi2,X=dofit([0.0,h])
        if best is None or chi2<best[1]: best=(h,chi2,coef,X)
    h,chi2,coef,X=best
    Apt,Ahost=float(coef[0]),float(coef[1]); T=Apt+Ahost
    fh=Ahost/T if T>0 else np.nan; sig_fh=np.nan; dof=max(len(y)-2,1)
    try:
        cov=np.linalg.pinv(X.T@X)*(sigma**2)*max(1.0,chi2/dof)
        if T>0:
            g=np.array([-Ahost/T**2, Apt/T**2]); v=float(g@cov@g); sig_fh=float(np.sqrt(v)) if v>=0 else np.nan
    except Exception: pass
    dchi2_scaled=(chi20-chi2)/max(1.0,chi2/dof)
    return dict(chi2_pt=chi20,chi2_best=chi2,dchi2=chi20-chi2,dchi2_scaled=dchi2_scaled,h_best=h,A_pt=Apt,A_host=Ahost,
                fh=fh,sigma_fh=sig_fh,nfit=int(fitmask.sum()),nmask=int((np.hypot(dx,dy)<=22).sum()-fitmask.sum()),tmpl0=tmpl[0.0])
def make_psf(a2,cat,visit,filt,tx,ty):
    gg=cat[(cat.visit==visit)&(cat.filt==filt)].copy()
    gg["snx"]=gg.aper02_flux/gg.aper02_flux_err
    gg["dist_px"]=np.hypot(gg.x_centroid-tx,gg.y_centroid-ty)
    cand=gg[(gg.dist_px>30)&(gg.dist_px<400)].copy()
    if "is_extended" in cand.columns:
        pt=cand[cand.is_extended==False]
        if len(pt)>=1: cand=pt
    cand=cand.sort_values("dist_px")
    tmpls=[]; scale=np.nan; star_aper=np.nan; sgrow={}; first=True
    for b in cand.head(12).itertuples():
        t1,ssky,ssig,sum20=psf_template(a2,b.x_centroid,b.y_centroid)
        if t1 is None: continue
        fx=float(b.x_centroid-round(float(b.x_centroid))); fy=float(b.y_centroid-round(float(b.y_centroid)))
        if fx!=0.0 or fy!=0.0:
            t1=np.clip(ndimage.shift(t1,(-fy,-fx),order=3,mode="constant",cval=0.0),0,None)
            s1=t1.sum()
            if s1>0: t1=t1/s1
        tmpls.append(t1)
        if first:
            star_aper=float(b.aper02_flux)
            if sum20 and np.isfinite(sum20) and sum20!=0: scale=star_aper/sum20
            ssub,sxi,syi=extract(a2,b.x_centroid,b.y_centroid,45); sgrow=growth_of(ssub-ssky,45,45)
            first=False
        if len(tmpls)>=3: break
    if not tmpls:
        gg2=gg.sort_values("snx",ascending=False)
        for b in gg2.head(30).itertuples():
            if b.dist_px>200:
                t1,ssky,ssig,sum20=psf_template(a2,b.x_centroid,b.y_centroid)
                if t1 is None: continue
                tmpls.append(t1); star_aper=float(b.aper02_flux)
                if sum20 and np.isfinite(sum20) and sum20!=0: scale=star_aper/sum20
                ssub,sxi,syi=extract(a2,b.x_centroid,b.y_centroid,45); sgrow=growth_of(ssub-ssky,45,45)
                break
    if not tmpls: return None,np.nan,np.nan,{},0
    stack=np.median(np.stack(tmpls),axis=0); stack=np.clip(stack,0,None)
    ss1=stack.sum()
    if ss1<=0: return None,np.nan,np.nan,{},0
    return stack/ss1,scale,star_aper,sgrow,len(tmpls)
def growth_of(sub_sky,cx,cy):
    yy,xx=np.mgrid[0:sub_sky.shape[0],0:sub_sky.shape[1]]; r=np.hypot(xx-cx,yy-cy)
    tot=float(np.nansum(sub_sky[r<=20])); out={}
    for rr in [2,3,5,8,13,20]:
        out["g%d" % rr]=float(np.nansum(sub_sky[r<=rr])/tot) if tot else np.nan
    return out
tasks=[]
for r in SAMP.itertuples():
    cat=load_cat(str(r.prog),r.cell)
    if str(r.prog)=="1084": fl=["f106","f129","f158","f184"]
    elif str(r.prog)=="1062": fl=["f062","f106","f158","f184"]
    else: fl=["f062","f158"]
    extra=[]
    for f in ["f087","f129","f062"]:
        if f not in fl and ((cat.filt==f)&(np.hypot(cat.x_centroid-r.x,cat.y_centroid-r.y)<=4.5)).any(): extra.append(f)
    for filt in fl+extra:
        g=cat[(cat.filt==filt)&(np.hypot(cat.x_centroid-r.x,cat.y_centroid-r.y)<=4.5)].copy()
        if not len(g): continue
        g["snx"]=g.aper02_flux/g.aper02_flux_err
        b=g.sort_values("snx",ascending=False).iloc[0]; visit=str(b.visit)
        key=meta(str(r.prog)).get((r.cell,visit,filt))
        if key is None: continue
        tasks.append(dict(cid=r.cid,group=r.group,prog=str(r.prog),cell=r.cell,x=float(r.x),y=float(r.y),
                          ra=float(r.ra),dec=float(r.dec),filt=filt,visit=visit,key=key,
                          cat_aper02=float(b.aper02_flux),cand_aper02=float(b.aper02_flux)))
tasks.sort(key=lambda d:(d["prog"],d["cell"],d["visit"],d["filt"],d["cid"]))
print("tasks",len(tasks),flush=True)
orient={}; rows=[]; growrows=[]
for t in tasks:
    prog=t["prog"]; cat=load_cat(prog,t["cell"])
    arr=get_array(t["key"])
    if prog not in orient:
        gg=cat[(cat.visit==t["visit"])&(cat.filt==t["filt"])].copy(); gg["snx"]=gg.aper02_flux/gg.aper02_flux_err
        top=gg.sort_values("snx",ascending=False).head(15)
        offA=[peak_offset(arr,b.x_centroid,b.y_centroid,False) for b in top.itertuples()]
        offB=[peak_offset(arr,b.x_centroid,b.y_centroid,True) for b in top.itertuples()]
        medA=float(np.median(offA)); medB=float(np.median(offB))
        orient[prog]=bool(medB<medA); print("orient",prog,orient[prog],"med_off_yx",medA,"med_off_xy",medB,flush=True)
    a2=arr.T if orient[prog] else arr
    sub,xi,yi=extract(a2,t["x"],t["y"],70)
    sky,sig=sky_sigma(sub,70)
    ss=sub-sky
    cx,cy=centroid(ss,70); fcx,fcy=int(round(cx)),int(round(cy))
    gg=cat[(cat.visit==t["visit"])&(cat.filt==t["filt"])].copy(); gg["snx"]=gg.aper02_flux/gg.aper02_flux_err
    gg=gg.sort_values("snx",ascending=False)
    psf41,scale,star_aper,sgrow,npsf=make_psf(a2,cat,t["visit"],t["filt"],t["x"],t["y"])
    if psf41 is None:
        rows.append({**{k:t[k] for k in ["cid","group","prog","cell","ra","dec","filt","visit"]},"status":"no_psf_star"}); continue
    data43=ss[fcy-21:fcy+22,fcx-21:fcx+22]
    if data43.shape!=(43,43):
        rows.append({**{k:t[k] for k in ["cid","group","prog","cell","ra","dec","filt","visit"]},"status":"edge_stamp"}); continue
    yy,xx=np.mgrid[0:43,0:43]; dxg=xx-21; dyg=yy-21; mask=np.zeros((43,43),bool); nbx=[]; nby=[]
    nbcat=gg[(np.hypot(gg.x_centroid-t["x"],gg.y_centroid-t["y"])>4.5)&(np.hypot(gg.x_centroid-t["x"],gg.y_centroid-t["y"])<80)]
    for b in nbcat.itertuples():
        ndx=int(round((b.x_centroid-(xi-70))-fcx)); ndy=int(round((b.y_centroid-(yi-70))-fcy))
        if np.hypot(ndx,ndy)<28:
            mask |= (dxg-ndx)**2+(dyg-ndy)**2<=25; nbx.append(ndx); nby.append(ndy)
    tgt_shift=(float(cx-fcx),float(cy-fcy))
    fit=fit_stamp(data43,psf41,mask,sig,shift=tgt_shift)
    fh=fit["fh"]; sf=fit["sigma_fh"]; fh95=float(np.clip(fh+1.645*sf,0,None)) if np.isfinite(fh) and np.isfinite(sf) else np.nan
    Atot=fit["A_pt"]+fit["A_host"]
    rec={k:t[k] for k in ["cid","group","prog","cell","ra","dec","filt","visit"]}
    rec.update(status="ok",x=t["x"],y=t["y"],centroid_off_px=float(np.hypot(cx-70,cy-70)),
               chi2_pt=fit["chi2_pt"],chi2_best=fit["chi2_best"],dchi2=fit["dchi2"],dchi2_scaled=fit["dchi2_scaled"],n_psf_stars=npsf,h_best=fit["h_best"],
               A_pt=fit["A_pt"],A_host=fit["A_host"],A_tot=Atot,fh=fh,sigma_fh=sf,fh95=fh95,
               nfit=fit["nfit"],nmask=fit["nmask"],sigma_sky=sig,sky=sky,scale=scale,
               host_flux_njy=(fit["A_host"]*scale if np.isfinite(scale) else np.nan),
               tot_flux_njy=(Atot*scale if np.isfinite(scale) else np.nan),
               star_aper02=star_aper)
    rec["m_host"]=(31.4-2.5*np.log10(rec["host_flux_njy"])) if np.isfinite(rec["host_flux_njy"]) and rec["host_flux_njy"]>0 else np.nan
    rec["m_tot_fit"]=(31.4-2.5*np.log10(rec["tot_flux_njy"])) if np.isfinite(rec["tot_flux_njy"]) and rec["tot_flux_njy"]>0 else np.nan
    rows.append(rec)
    gr=growth_of(ss,fcx,fcy); gr.update({k:t[k] for k in ["cid","group","prog","filt"]}); gr.update({"star_"+k:v for k,v in sgrow.items()}); growrows.append(gr)
    if t["filt"]=="f158":
        stamp_path=ST + "/" + t["cid"] + "_f158.npz"
        np.savez_compressed(stamp_path,stamp141=ss,psf41=psf41,fcx=fcx,fcy=fcy,sigma=sig,sky=sky,
                            scale=scale,nbx=np.array(nbx),nby=np.array(nby),xi=xi,yi=yi,cx=cx,cy=cy)
    print(t["cid"],t["filt"],"fh=",fh,"h=",fit["h_best"],"dchi2=",fit["dchi2"],flush=True)
R=pd.DataFrame(rows); R.to_csv(f"{OUT}/measurements.csv",index=False)
pd.DataFrame(growrows).to_csv(f"{OUT}/growth.csv",index=False)
print(R.groupby(["group","filt"]).size().to_string()); print("done",len(R))
