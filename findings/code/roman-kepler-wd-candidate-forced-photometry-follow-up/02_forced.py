"""Forced pixel photometry (RULES sec.2,6). Range reads only; resumable append."""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import sys
sys.path.insert(0,"code/muse_wdforced"); sys.path.insert(0,"code")
import numpy as np, pandas as pd
import calio
OUT="work/muse_wdforced/results"; os.makedirs(OUT,exist_ok=True)
MEAS=f"{OUT}/forced_measurements.csv"; LOG=f"{OUT}/forced_log.txt"
JITTER=0.0344
def say(s):
    print(s,flush=True)
    with open(LOG,"a") as f: f.write(str(s)+"\n")

def prog_of(exp): return str(int(str(exp)[1:6]))
def cal_key(exp,det,filt):
    base=str(exp).rsplit("_",1)[0] if str(exp).rsplit("_",1)[-1] in ("f062","f158","f146") else str(exp)
    return f"roman/public/{prog_of(exp)}/L2/{base}_wfi{int(det):02d}_{filt}_cal.asdf"

_pk={}
def get_xy(exp,ra,dec):
    if exp not in _pk:
        _pk.clear()
        t=pd.read_parquet(f"work/pm/kepler1087/roman/{exp}_f146.parquet",columns=["ra_psf","dec_psf","x_psf","y_psf","det"])
        t=t[np.isfinite(t.ra_psf.values)&np.isfinite(t.x_psf.values)]
        _pk[exp]=t
    t=_pk[exp]
    d=np.hypot((t.ra_psf.values-ra)*np.cos(np.radians(dec))*3600,(t.dec_psf.values-dec)*3600)
    k=int(np.argmin(d))
    return float(t.x_psf.values[k]),float(t.y_psf.values[k]),int(t.det.values[k]),float(d[k])

def measure(img,err,x,y):
    # img,err in nJy/pix; returns dict for r=2,4,6 + centroid(r4 square box) + bg info
    xi,yi=int(round(x)),int(round(y))
    y0,y1=max(yi-12,0),min(yi+13,img.shape[0]); x0,x1=max(xi-12,0),min(xi+13,img.shape[1])
    if y1-y0<15 or x1-x0<15: return None
    big=img[y0:y1,x0:x1]; bigerr=err[y0:y1,x0:x1]
    border=np.concatenate([big[:3].ravel(),big[-3:].ravel(),big[:,:3].ravel(),big[:,-3:].ravel()])
    bfin=border[np.isfinite(border)]
    if len(bfin)<20: return None
    bg=float(np.median(bfin)); mad=float(np.median(np.abs(bfin-bg)))
    sig_bg_pix=1.4826*mad
    sig_bg_med=1.2533*sig_bg_pix/np.sqrt(len(bfin)) if len(bfin) else np.nan
    yy,xx=np.mgrid[y0:y1,x0:x1]
    dist=np.hypot(xx-x,yy-y)
    out=dict(bg=bg,sigma_bg_pix=sig_bg_pix,n_border=int(len(border)),n_border_finite=int(len(bfin)))
    for r in (2,4,6):
        m=dist<=r
        vals=big[m]; ev=bigerr[m]
        nfin=int(np.isfinite(vals).sum()); nnan=int(m.sum()-nfin)
        f=float(np.nansum(vals-bg))
        ve=float(np.nansum(np.where(np.isfinite(ev),ev,0.0)**2))
        e=float(np.sqrt(ve+(nfin*sig_bg_med)**2)) if np.isfinite(sig_bg_med) else np.nan
        out[f"flux_r{r}"]=f; out[f"err_r{r}"]=e; out[f"n_r{r}"]=int(m.sum()); out[f"nfin_r{r}"]=nfin; out[f"nnan_r{r}"]=nnan
    by0,by1=max(yi-4,0),min(yi+5,img.shape[0]); bx0,bx1=max(xi-4,0),min(xi+5,img.shape[1])
    box=img[by0:by1,bx0:bx1]
    w=np.clip(np.nan_to_num(box-bg),0,None)
    if w.sum()>0:
        by,bx=np.mgrid[by0:by1,bx0:bx1]
        out["cent_x"]=float((w*bx).sum()/w.sum()); out["cent_y"]=float((w*by).sum()/w.sum())
    else:
        out["cent_x"]=np.nan; out["cent_y"]=np.nan
    return out

def read_stamp(exp,det,filt):
    arr,meta=calio.read_cal(cal_key(exp,det,filt),names=("data","dq","err"),nchunk=4)
    sc=float(meta["njy_per_pix"])
    return arr["data"].astype(float)*sc, arr["err"].astype(float)*sc, arr["dq"], meta

# ---- planted test (RULES sec.6) on first disc control, before main loop
samp=pd.read_csv(f"{OUT}/sample_exposures.csv")
planted_path=f"{OUT}/planted.txt"
if not os.path.exists(planted_path):
    disc_first=samp[samp.role=="disc"].sort_values(["target_id","mjd"])
    # first disc control = draw_index 0 in frozen file
    fc=pd.read_csv(f"{OUT}/disc_controls_frozen.csv").iloc[0]
    r0=samp[(samp.target_id==fc.target_id)].sort_values("mjd").iloc[0]
    x,y,det,dsep=get_xy(str(r0.exp),float(r0.ra),float(r0.dec))
    img,erra,dq,meta=read_stamp(str(r0.exp),int(det),str(r0.filt))
    m0=measure(img,erra,x,y)
    F0=m0["flux_r4"]; totinj=0.40*F0
    xi,yi=int(round(x)),int(round(y))
    yy,xx=np.mgrid[0:img.shape[0],0:img.shape[1]]
    # local only for speed: operate on copy window
    img2=img.copy()
    y0,y1,x0,x1=max(yi-12,0),min(yi+13,img.shape[0]),max(xi-12,0),min(xi+13,img.shape[1])
    ly,lx=np.mgrid[y0:y1,x0:x1]
    g=np.exp(-((lx-x)**2+(ly-y)**2)/(2*0.8**2))/(2*np.pi*0.8**2)
    # scale so sum over window = totinj (window captures ~all; record sum actually added)
    added=float(totinj*g.sum()/g.sum())  # = totinj if normalized; use per-pixel = totinj*g / (sum g over infinite?) keep simple: totinj*g with g normalized to unit sum over large plane approx
    # g as defined integrates to 1 over plane; window sum ~1. Add totinj*g:
    img2[y0:y1,x0:x1]=img[y0:y1,x0:x1]+totinj*g
    m1=measure(img2,erra,x,y)
    rec=float(m1["flux_r4"]-F0); ratio=rec/totinj if totinj else np.nan
    txt=(f"PLANTED target={fc.target_id} exp={r0.exp} det={det} filt={r0.filt} x={x:.2f} y={y:.2f}\n"
         f"orig_flux_r4={F0:.1f} injected_total={totinj:.1f} sigma_px=0.8 recovered_increment={rec:.1f} ratio={ratio:.4f}\n"
         f"window_gauss_sum={float(g.sum()):.6f} pass_0.5_1.5={bool(0.5<=ratio<=1.5)}\n")
    with open(planted_path,"w") as f: f.write(txt)
    say(txt.strip())
    del img,img2,erra,dq

# ---- main loop, resumable
done=set()
if os.path.exists(MEAS):
    try:
        old=pd.read_csv(MEAS,usecols=["target_id","exp","det"])
        done=set(zip(old.target_id,old.exp,old.det)); say(f"resume: {len(done)} rows already measured")
    except Exception as e:
        say(f"resume read failed: {e}")
cols=["target_id","role","name","ra","dec","visit","exp","det","filt","mjd","cat_flux","cat_err","x","y","match_sep_arcsec",
      "flux_r2","err_r2","flux_r4","err_r4","flux_r6","err_r6","bg","sigma_bg_pix","n_border_finite","nnan_r4","ndq_r4","cent_x","cent_y","status"]
newfile=not os.path.exists(MEAS)
fh=open(MEAS,"a"); 
if newfile: fh.write(",".join(cols)+"\n"); fh.flush()
samp=samp.sort_values(["exp","det_cat","mjd"]).reset_index(drop=True)
cur=None; img=erra=dq=None
for _,r in samp.iterrows():
    tid=str(r.target_id); exp=str(r.exp)
    try:
        x,y,det,dsep=get_xy(exp,float(r.ra),float(r.dec))
    except Exception as e:
        say(f"XYFAIL {tid} {exp}: {type(e).__name__}: {e}"); continue
    if dsep>=1.0:
        rec=dict(target_id=tid,role=r.role,name=r["name"],ra=r.ra,dec=r.dec,visit=int(r.visit),exp=exp,det=int(det),filt=r.filt,mjd=float(r.mjd),
                 cat_flux=float(r.cat_flux),cat_err=float(r.cat_err),x=x,y=y,match_sep_arcsec=dsep,status="unmatched_gt1arcsec")
        fh.write(",".join(str(rec.get(c,"")) for c in cols)+"\n"); fh.flush(); say(f"UNMATCHED {tid} {exp} sep={dsep:.3f}"); continue
    key=(tid,exp,int(det))
    if key in done: continue
    stampkey=(exp,int(det),str(r.filt))
    if stampkey!=cur:
        try:
            img,erra,dq,meta=read_stamp(exp,int(det),str(r.filt)); cur=stampkey
            say(f"READ {exp} det{det} {r.filt}")
        except Exception as e:
            say(f"READFAIL {exp} det{det}: {type(e).__name__}: {e}"); cur=("FAIL",exp,int(det)); img=None; continue
    if img is None: continue
    m=measure(img,erra,x,y)
    if m is None:
        say(f"MEASUREFAIL edge {tid} {exp} det{det} x={x:.1f} y={y:.1f}"); continue
    xi,yi=int(round(x)),int(round(y))
    yy,xx=np.mgrid[yi-4:yi+5,xi-4:xi+5]
    dist4=np.hypot(xx-x,yy-y)<=4
    ndq=int((np.asarray(dq)[yi-4:yi+5,xi-4:xi+5][dist4]!=0).sum())
    rec=dict(target_id=tid,role=r.role,name=r["name"],ra=float(r.ra),dec=float(r.dec),visit=int(r.visit),exp=exp,det=int(det),filt=str(r.filt),mjd=float(r.mjd),
             cat_flux=float(r.cat_flux),cat_err=float(r.cat_err),x=float(x),y=float(y),match_sep_arcsec=float(dsep),
             flux_r2=m["flux_r2"],err_r2=m["err_r2"],flux_r4=m["flux_r4"],err_r4=m["err_r4"],flux_r6=m["flux_r6"],err_r6=m["err_r6"],
             bg=m["bg"],sigma_bg_pix=m["sigma_bg_pix"],n_border_finite=m["n_border_finite"],nnan_r4=m["nnan_r4"],ndq_r4=ndq,
             cent_x=m["cent_x"],cent_y=m["cent_y"],status="ok")
    fh.write(",".join(str(rec.get(c,"")) for c in cols)+"\n"); fh.flush()
    say(f"MEAS {tid} v{int(r.visit)} {exp} det{det} F4={m[chr(102)+chr(108)+chr(117)+chr(120)+chr(95)+chr(114)+chr(52)]:.0f}+/-{m[chr(101)+chr(114)+chr(114)+chr(95)+chr(114)+chr(52)]:.0f}")
fh.close(); say("DONE02")
