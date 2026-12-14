import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calio
ROOT="the project root"; W=ROOT+"/work/muse_lmccrosstalk/"
def load1(): return float(open("/proc/loadavg").read().split()[0])
def gate():
    while load1()>=40.0:
        print("GATE WAIT",load1(),flush=True); time.sleep(15)
# aperture / annulus masks on a 37x37 box centred on the integer pixel
yy,xx=np.mgrid[-18:19,-18:19]; rr=np.hypot(xx,yy)
AP=(rr<=1.818).ravel(); ANN=((rr>=10)&(rr<=16)).ravel()
APIDX=np.where(AP)[0]; ANNIDX=np.where(ANN)[0]; NAP=int(AP.sum())
def apflux(img,dq,x,y):
    if not (18<=x<4070 and 18<=y<4070): return (np.nan,np.nan,True,0)
    ya,yb,xa,xb=y-18,y+19,x-18,x+19
    v=img[ya:yb,xa:xb].ravel(); d=dq[ya:yb,xa:xb].ravel()
    skyv=v[ANNIDX]; skyv=skyv[np.isfinite(skyv)]
    if len(skyv)<20: return (np.nan,np.nan,True,0)
    sky=float(np.median(skyv)); mad=float(np.median(np.abs(skyv-sky)))
    fl=float(v[APIDX].sum()-sky*NAP); err=float(1.4826*mad*np.sqrt(NAP+NAP*NAP/len(skyv)))
    return (fl,err,bool((d[APIDX]!=0).any()),int(((d[APIDX]&2)>0).sum()))
def valid_xy(x,y): return (20<=x<=4067 and 20<=y<=4067)
TRANSFORMS=[
 ("same",lambda x,y:(x,y)),
 ("xmirror",lambda x,y:(4087-x,y)),
 ("ymirror",lambda x,y:(x,4087-y)),
 ("bothmirror",lambda x,y:(4087-x,4087-y)),
 ("transpose",lambda x,y:(y,x)),
 ("transpose_xmirror",lambda x,y:(4087-y,x)),
 ("transpose_ymirror",lambda x,y:(y,4087-x)),
 ("transpose_bothmirror",lambda x,y:(4087-y,4087-x)),
]
SHIFTS=[(37,-29),(-29,41)]
EX=pd.read_csv(W+"exposures.csv",dtype={"prog":str,"exp":str,"filt":str}); AG=pd.read_csv(W+"aggressors.csv",dtype={"prog":str,"exp":str,"filt":str})
rows=[]; fails=[]; t0=time.time()
for (_,e) in EX.iterrows():
    gate()
    prog=str(e.prog); exp=str(e.exp); filt=str(e.filt)
    imgs={}; trees={}
    bad=False
    for det in range(1,19):
        key=f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{filt}_cal.asdf"
        try:
            arr,meta=calio.read_cal(key,names=("data","dq"),nchunk=6)
        except Exception as ex:
            fails.append(dict(prog=prog,exp=exp,filt=filt,det=det,error=repr(ex)[:200])); print("READFAIL",exp,det,repr(ex)[:150],flush=True); bad=True; continue
        imgs[det]=(arr["data"].astype(np.float32)*np.float32(meta["njy_per_pix"]),arr["dq"])
        xy=np.load(f"{W}catxy/{prog}_{exp}_{filt}_wfi{det:02d}.npy")
        trees[det]=cKDTree(xy) if len(xy) else None
    if bad:
        print("exposure incomplete, skipping",exp,flush=True); continue
    sub=AG[(AG.prog==prog)&(AG.exp==exp)]
    if len(sub)==0: raise RuntimeError(f"no aggressors matched for {prog} {exp} (prog dtype check)")
    nbefore=len(rows)
    for ai,a in sub.iterrows():
        adet=int(a.det); xp=int(round(float(a.x))); yp=int(round(float(a.y)))
        aimg,adq=imgs[adet]
        fagg,eagg,_,_=apflux(aimg,adq,xp,yp)
        base=dict(prog=prog,exp=exp,filt=filt,aggr_det=adet,aggr_row=int(ai),aggr_x=xp,aggr_y=yp,
                  ra=float(a.ra),dec=float(a.dec),kron=float(a.kron),ab=float(a.ab),fagg_L2=float(fagg),fagg_err=float(eagg))
        jobs=[]  # (kind,victim_det,transform,channel,cx,cy)
        for vdet in range(1,19):
            if vdet==adet: continue
            for tname,tf in TRANSFORMS:
                cx,cy=tf(xp,yp); jobs.append(("inter",vdet,tname,-1,int(cx),int(cy)))
        c0=(xp+4)//128; o=(xp+4)%128
        for ch in range(32):
            if ch==c0: continue
            jobs.append(("intra",adet,"channel_same",ch,int(128*ch+o-4),yp))
            jobs.append(("intra",adet,"channel_mirror",ch,int(128*ch+127-o-4),yp))
        for (kind,vdet,tname,ch,cx,cy) in jobs:
            vimg,vdq=imgs[vdet]; tree=trees[vdet]
            fc,ec,badc,nsatc=apflux(vimg,vdq,cx,cy) if valid_xy(cx,cy) else (np.nan,np.nan,True,0)
            sflux=[]; serr=[]; sbad=[]; sns=[]
            for (dx,dyy) in SHIFTS:
                sx,sy=cx+dx,cy+dyy
                if valid_xy(sx,sy):
                    f1,e1,b1,n1=apflux(vimg,vdq,sx,sy)
                else:
                    f1,e1,b1,n1=np.nan,np.nan,True,0
                sflux.append(f1); serr.append(e1); sbad.append(b1); sns.append(n1)
            def catd(px,py):
                if tree is None or not valid_xy(px,py): return np.nan
                d,_=tree.query([px,py]); return float(d)
            cd=catd(cx,cy); sd=[catd(cx+dx,cy+dyy) for dx,dyy in SHIFTS]
            valid_sh=[s for s in sflux if np.isfinite(s)]
            fcorr=float(fc-np.mean(valid_sh)) if (np.isfinite(fc) and valid_sh) else np.nan
            clean=bool(np.isfinite(fcorr) and (not badc) and nsatc==0 and all((not b) for b in sbad) and all(n==0 for n in sns)
                       and np.isfinite(cd) and cd>5 and all(np.isfinite(s) and s>5 for s in sd) and len(valid_sh)==2)
            r=dict(base); r.update(kind=kind,victim_det=int(vdet),transform=tname,channel=int(ch),cx=int(cx),cy=int(cy),
                f_centre=float(fc),e_centre=float(ec),f_shift1=float(sflux[0]),f_shift2=float(sflux[1]),
                e_shift1=float(serr[0]),e_shift2=float(serr[1]),f_corr=float(fcorr),
                catdist_centre=float(cd),catdist_shift1=float(sd[0]),catdist_shift2=float(sd[1]),
                dqbad_centre=bool(badc),dqbad_shift1=bool(sbad[0]),dqbad_shift2=bool(sbad[1]),
                nsat_centre=int(nsatc),nsat_shift1=int(sns[0]),nsat_shift2=int(sns[1]),clean=clean)
            rows.append(r)
    print(exp,filt,"rows",len(rows)-nbefore,"load",round(load1(),1),"elapsed_min",round((time.time()-t0)/60,1),flush=True)
R=pd.DataFrame(rows)
R.to_parquet(W+"measurements.parquet",index=False)
pd.DataFrame(fails).to_csv(W+"measure_fails.csv",index=False)
print("TOTAL rows",len(R),"clean",int(R.clean.sum()) if len(R) else 0,"fails",len(fails),flush=True)
print("DONE measure",flush=True)
