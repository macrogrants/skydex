import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/highz")
import l3io
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
# Pixel verification adapted from muse_bluecompact 04_pixel.py P1-P5 (read-only precedent), own copy/logic here.
# Input candidates.csv -> frozen cap 20/prog by kink_sig desc -> pixel_input.csv + verdicts + cutouts PNG (automated only, no visual claim)
PX=0.055
C=pd.read_csv("work/muse_hiigal/candidates.csv",dtype={"prog":str})
if len(C):
    C=C.sort_values(["prog","kink_sig"],ascending=[True,False])
    C=C.groupby("prog").head(20).reset_index(drop=True)
C.to_csv("work/muse_hiigal/pixel_input.csv",index=False)
print("pixel input",len(C),flush=True)
os.makedirs("work/muse_hiigal/cutouts",exist_ok=True)
metas={}
def meta(prog):
    if prog not in metas:
        m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob(f"work/highz/cat/{prog}/meta_*.csv")],ignore_index=True).drop_duplicates(["cell","visit","filt"])
        m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
        metas[prog]={(r.cell,r.visit,r.filt):r.ckey for r in m.itertuples()}
        metas[prog+"_t"]={(r.cell,r.visit,r.filt):r.t_mean for r in m.itertuples()}
    return metas[prog]
def peak_off(arr,x,y,swap):
    h=10; xi,yi=int(round(x)),int(round(y))
    sub=arr[yi-h:yi+h+1,xi-h:xi+h+1] if not swap else arr[xi-h:xi+h+1,yi-h:yi+h+1]
    if sub.size==0 or not np.isfinite(sub).any(): return np.inf
    dy,dx=np.unravel_index(np.nanargmax(sub),sub.shape); return float(np.hypot(dx-h,dy-h))
def measure(a2,x,y):
    xi,yi=int(round(x)),int(round(y)); R=45
    sub=a2[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8"); H,W=sub.shape
    yy,xx=np.mgrid[0:H,0:W]; r=np.hypot(xx-(xi-(xi-R)),yy-(yi-(yi-R)))*PX
    sky=np.nanmedian(sub[(r>1.4)&(r<2.2)]); s=sub-sky
    f02=float(np.nansum(s[r<=0.2])); f04=float(np.nansum(s[r<=0.4]))
    m=(r<=0.3)&(s>0)
    off=float(np.hypot(np.nansum(xx[m]*s[m])/np.nansum(s[m])-R,np.nansum(yy[m]*s[m])/np.nansum(s[m])-R)*PX) if m.sum()>3 and np.nansum(s[m])>0 else np.inf
    return dict(f02=f02,growth=(f04/f02 if f02 else np.nan),centroid_off_arcsec=off,sky=float(sky))
def wedge_toward(a2,x,y,xb,yb):
    xi,yi=int(round(x)),int(round(y)); R=20; sub=a2[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8"); H,W=sub.shape
    yy,xx=np.mgrid[0:H,0:W]; dx,dy=xx-R,yy-R; r=np.hypot(dx,dy); ang=np.arctan2(dy,dx); ta=np.arctan2(yb-y,xb-x)
    def w(a0):
        d=np.abs((ang-a0+np.pi)%(2*np.pi)-np.pi); m=(r>=3)&(r<=15)&(d<0.35); return float(np.nanmean(sub[m])) if m.any() else np.nan
    return w(ta),w(ta+np.pi)
rows=[]; orient={}; CACHE={}
def get_array(key):
    if key in CACHE: return CACHE[key]
    a=np.asarray(l3io.read_array(key,"data")); CACHE.clear(); CACHE[key]=a; return a
USED={"1062":["f062","f106","f158","f184"],"1084":["f087","f106","f158","f184"]}
for ii,cand in enumerate(C.itertuples()):
    prog=str(cand.prog); cell=cand.cell; x,y=float(cand.x),float(cand.y)
    cat=pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet"); cat["visit"]=cat.visit.astype(str); cat["filt"]=cat.filt.astype(str)
    near=cat[np.hypot(cat.x_centroid-x,cat.y_centroid-y)<=4.5]
    rec=dict(cid=f"{prog}_{cell}_{ii}",prog=prog,cell=cell,ra=cand.ra,dec=cand.dec,x=x,y=y,kink_band=getattr(cand,"kink_band",""),kink_sig=getattr(cand,"kink_sig",np.nan),m_f158=getattr(cand,"m_f158",np.nan),ndates_f158=getattr(cand,"ndates_f158",np.nan),ndates_f184=getattr(cand,"ndates_f184",np.nan))
    used=USED[prog]; fig,axes=plt.subplots(1,len(used),figsize=(3.0*len(used),3.0)); axes=list(np.atleast_1d(axes)); allpass=True
    for ax,filt in zip(axes,used):
        g=near[near.filt==filt].copy()
        if not len(g): rec[f"P_present_{filt}"]=False; allpass=False; ax.set_title(f"{filt} no row"); continue
        g["sn"]=g.aper02_flux/g.aper02_flux_err; best=g.sort_values("sn",ascending=False).iloc[0]; visit=str(best.visit)
        key=meta(prog).get((cell,visit,filt)); rec[f"visit_{filt}"]=visit
        if key is None: rec[f"P_present_{filt}"]=False; allpass=False; continue
        arr=get_array(key)
        if prog not in orient:
            gg=cat[(cat.visit==visit)&(cat.filt==filt)].copy(); gg["sn"]=gg.aper02_flux/gg.aper02_flux_err; b=gg.sort_values("sn",ascending=False).iloc[0]
            oA=peak_off(arr,b.x_centroid,b.y_centroid,False); oB=peak_off(arr,b.x_centroid,b.y_centroid,True); orient[prog]=(oB<oA)
            print(prog,"swap",orient[prog],oA,oB,flush=True)
        a2=arr.T if orient[prog] else arr
        gg=cat[(cat.visit==visit)&(cat.filt==filt)].copy(); gg["sn"]=gg.aper02_flux/gg.aper02_flux_err; gg=gg.sort_values("sn",ascending=False)
        gstar=np.nan
        for b in gg.head(8).itertuples():
            if np.hypot(b.x_centroid-x,b.y_centroid-y)>200: gstar=measure(a2,b.x_centroid,b.y_centroid)["growth"]; break
        mm=measure(a2,x,y); rec[f"growth_{filt}"]=mm["growth"]; rec[f"growth_star_{filt}"]=gstar; rec[f"centoff_{filt}"]=mm["centroid_off_arcsec"]
        p1=(mm["centroid_off_arcsec"]<=0.30) and (not np.isfinite(gstar) or (mm["growth"]>=1.15*gstar and mm["growth"]<=3.0)); rec[f"P1_centred_compact_{filt}"]=bool(p1)
        candf=float(best.aper02_flux); p3=True; note=""
        br=gg[(np.hypot(gg.x_centroid-x,gg.y_centroid-y)<272)&(np.hypot(gg.x_centroid-x,gg.y_centroid-y)>5)&(gg.aper02_flux>50*max(abs(candf),1e-9))]
        if len(br):
            b=br.sort_values("aper02_flux",ascending=False).iloc[0]; wt,wo=wedge_toward(a2,x,y,b.x_centroid,b.y_centroid); note=f"wedge_toward={wt:.3g} opp={wo:.3g}"
            if np.isfinite(wt) and np.isfinite(wo) and wt>3*max(abs(wo),1e-12) and wt>0: p3=False
        rec[f"P3_nospike_{filt}"]=bool(p3); rec[f"P3note_{filt}"]=note
        nb=gg[(np.hypot(gg.x_centroid-x,gg.y_centroid-y)<=22)&(np.hypot(gg.x_centroid-x,gg.y_centroid-y)>4.5)&(gg.aper02_flux>abs(candf)/6.3)]
        rec[f"P4_noneighbour_{filt}"]=bool(len(nb)==0)
        rec[f"P_present_{filt}"]=bool(np.isfinite(mm["f02"]))
        if not (p1 and p3 and len(nb)==0 and np.isfinite(mm["f02"])): allpass=False
        xi,yi=int(round(x)),int(round(y)); R=55; sub=a2[yi-R:yi+R+1,xi-R:xi+R+1]
        ax.imshow(np.log10(np.clip(sub-mm["sky"],1,None)),origin="lower",cmap="viridis"); ax.plot(R,R,"r+",ms=12)
        ax.set_title(f"{filt}\ng={mm["growth"]:.2f} off={mm["centroid_off_arcsec"]:.2f}",fontsize=8); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"{prog} ra={cand.ra:.6f} dec={cand.dec:+.6f} band={rec["kink_band"]}",fontsize=9)
    outp=f"work/muse_hiigal/cutouts/{rec["cid"]}.png"; fig.savefig(outp,dpi=80); plt.close(fig)
    rec["cutout"]=outp; rec["pixel_pass"]=bool(allpass); rows.append(rec); print(rec["cid"],"PASS" if allpass else "FAIL",flush=True)
R=pd.DataFrame(rows); R.to_csv("work/muse_hiigal/pixel_verdicts.csv",index=False)
print(R[["cid","pixel_pass"]].to_string() if len(R) else "no candidates")
