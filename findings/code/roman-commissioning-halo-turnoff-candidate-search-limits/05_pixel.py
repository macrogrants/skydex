import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0, "code/highz")
import l3io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
C = pd.read_csv("work/muse_metalpoorstars/pixel_set.csv", dtype={"prog": str})
# dedupe sky positions <1 arcsec within prog (keep highest sn_f158)
C = C.sort_values("sn_f158", ascending=False).reset_index(drop=True)
keep=[]
for prog,g in C.groupby("prog"):
    idx=g.index.tolist(); tree=None; kept=[]
    for i in idx:
        if kept:
            kp=C.loc[kept]; d=np.hypot((C.at[i,"ra"]-kp.ra.values)*np.cos(np.radians(C.at[i,"dec"])), C.at[i,"dec"]-kp.dec.values)*3600
            if (d<1.0).any(): continue
        kept.append(i)
    keep+=kept
C=C.loc[sorted(keep)].reset_index(drop=True)
C.to_csv("work/muse_metalpoorstars/pixel_set_unique.csv",index=False)
ONLY=sys.argv[1] if len(sys.argv)>1 else None
if ONLY: C=C[C.prog==ONLY].reset_index(drop=True); print("ONLY prog",ONLY,"n",len(C),flush=True)
print("unique pixel set",len(C),C.groupby(["prog","pixel_group"]).size().to_dict(),flush=True)
os.makedirs("work/muse_metalpoorstars/cutouts", exist_ok=True)
PX = 0.055
metas = {}
def meta(prog):
    if prog not in metas:
        m = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in glob.glob(f"work/highz/cat/{prog}/meta_*.csv")], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
        m["ckey"] = m.key.str.replace("/L4/", "/L3/", regex=False).str.replace("_cat.parquet", "_coadd.asdf", regex=False)
        metas[prog] = {(r.cell, r.visit, r.filt): r.ckey for r in m.itertuples()}
        metas[prog + "_t"] = {(r.cell, r.visit, r.filt): r.t_mean for r in m.itertuples()}
    return metas[prog]
def load_cat(prog, cell): return pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet")
def peak_offset(arr, x, y, swap):
    h = 10; xi, yi = int(round(x)), int(round(y))
    sub = arr[yi - h:yi + h + 1, xi - h:xi + h + 1] if not swap else arr[xi - h:xi + h + 1, yi - h:yi + h + 1]
    if sub.size == 0 or not np.isfinite(sub).any(): return float(np.inf)
    dy, dx = np.unravel_index(np.nanargmax(sub), sub.shape); return float(np.hypot(dx - h, dy - h))
def measure(arr2d, x, y):
    xi, yi = int(round(x)), int(round(y)); R = 45
    sub = arr2d[yi - R:yi + R + 1, xi - R:xi + R + 1].astype("f8")
    yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]; r = np.hypot(xx - R, yy - R) * PX
    sky_m = np.nanmedian(sub[(r > 1.4) & (r < 2.2)]); s = sub - sky_m
    def ap(rr): return float(np.nansum(s[r <= rr]))
    f02, f04 = ap(0.2), ap(0.4)
    m = (r <= 0.3) & (s > 0)
    off = float(np.hypot(float(np.nansum(xx[m]*s[m])/np.nansum(s[m]))-R, float(np.nansum(yy[m]*s[m])/np.nansum(s[m]))-R)*PX) if m.sum()>3 and np.nansum(s[m])>0 else np.inf
    return dict(f02=f02, growth=(f04/f02 if f02 else np.nan), centroid_off_arcsec=off, sky=sky_m)
def wedge_toward(arr2d, x, y, xb, yb):
    xi, yi = int(round(x)), int(round(y)); R = 20
    sub = arr2d[yi - R:yi + R + 1, xi - R:xi + R + 1].astype("f8")
    yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]; dx, dy = xx - R, yy - R; r = np.hypot(dx, dy); ang = np.arctan2(dy, dx); ta = np.arctan2(yb-y, xb-x)
    def wedge(a0):
        d = np.abs((ang-a0+np.pi)%(2*np.pi)-np.pi); m = (r>=3)&(r<=15)&(d<0.35); return float(np.nanmean(sub[m])) if m.any() else np.nan
    return wedge(ta), wedge(ta+np.pi)
rows=[]; orient={}; CACHE={}
def get_array(key):
    if key in CACHE: return CACHE[key]
    a = np.asarray(l3io.read_array(key, "data")); CACHE.clear(); CACHE[key]=a; return a
C = C.sort_values(["prog","cell"]).reset_index(drop=False).rename(columns={"index":"orig_i"})
for _, cand in C.iterrows():
    i=int(cand.orig_i); prog,cell=str(cand.prog), cand.cell; x,y=float(cand.x),float(cand.y)
    cat=load_cat(prog,cell); cat["visit"]=cat.visit.astype(str); cat["filt"]=cat.filt.astype(str)
    near=cat[np.hypot(cat.x_centroid-x,cat.y_centroid-y)<=4.5]
    used=["f062","f158"] if prog=="1049" else (["f062","f158","f184"] if prog=="1062" else ["f087","f158","f184"])
    bluest=used[0]
    rec=dict(cid=f"{prog}_{cell}_{i}",prog=prog,cell=cell,ra=cand.ra,dec=cand.dec,x=x,y=y,pixel_group=cand.pixel_group,gaia_tier=cand.gaia_tier,tier=cand._tier)
    fig,axes=plt.subplots(1,len(used),figsize=(3.2*len(used),3.2)); axes=list(np.atleast_1d(axes)); allpass=True
    for ax,filt in zip(axes,used):
        g=near[near.filt==filt].copy()
        if not len(g): rec[f"present_{filt}"]=False; allpass=False; ax.set_title(f"{filt}: no cat row"); continue
        g["sn"]=g.aper02_flux/g.aper02_flux_err; best=g.sort_values("sn",ascending=False).iloc[0]; visit=str(best.visit)
        key=meta(prog).get((cell,visit,filt)); rec[f"visit_{filt}"]=visit
        if key is None: rec[f"present_{filt}"]=False; allpass=False; continue
        arr=get_array(key)
        okey=(prog,cell,visit,filt)  # Amendment A3: per-key orientation from a central bright source
        if okey not in orient:
            gg0=cat[(cat.visit==visit)&(cat.filt==filt)].copy(); gg0["sn"]=gg0.aper02_flux/gg0.aper02_flux_err
            gg0=gg0[(gg0.x_centroid>500)&(gg0.x_centroid<4500)&(gg0.y_centroid>500)&(gg0.y_centroid<4500)].sort_values("sn",ascending=False)
            b=gg0.iloc[0]
            orient[okey]=False if peak_offset(arr,b.x_centroid,b.y_centroid,False)<=peak_offset(arr,b.x_centroid,b.y_centroid,True) else True
            print("orient",okey,orient[okey],flush=True)
        a2=arr.T if orient[okey] else arr
        gg=cat[(cat.visit==visit)&(cat.filt==filt)].copy(); gg["sn"]=gg.aper02_flux/gg.aper02_flux_err; gg=gg.sort_values("sn",ascending=False)
        gstar=np.nan
        for _,b in gg.head(8).iterrows():
            if np.hypot(b.x_centroid-x,b.y_centroid-y)>200: gstar=measure(a2,b.x_centroid,b.y_centroid)["growth"]; break
        mm=measure(a2,x,y)
        rec[f"present_{filt}"]=True; rec[f"growth_{filt}"]=mm["growth"]; rec[f"growth_star_{filt}"]=gstar; rec[f"centoff_{filt}"]=mm["centroid_off_arcsec"]
        core = filt in ("f158",bluest)
        p1 = (mm["centroid_off_arcsec"]<=0.30) and np.isfinite(gstar) and (mm["growth"]<=1.30*gstar) and (mm["growth"]>=0.60*gstar)
        if core: rec[f"pointlike_{filt}"]=bool(p1)
        if core and not p1: allpass=False
        candf=float(best.aper02_flux)
        br=gg[(np.hypot(gg.x_centroid-x,gg.y_centroid-y)<272)&(np.hypot(gg.x_centroid-x,gg.y_centroid-y)>5)]; br=br[br.aper02_flux>50*max(abs(candf),1e-9)]
        p3=True
        if len(br):
            b=br.sort_values("aper02_flux",ascending=False).iloc[0]; wt,wo=wedge_toward(a2,x,y,b.x_centroid,b.y_centroid)
            if np.isfinite(wt) and np.isfinite(wo) and wt>3*max(abs(wo),1e-12) and wt>0: p3=False
        rec[f"nospike_{filt}"]=bool(p3)
        if not p3: allpass=False
        nb=gg[(np.hypot(gg.x_centroid-x,gg.y_centroid-y)<=22)&(np.hypot(gg.x_centroid-x,gg.y_centroid-y)>4.5)]; nb=nb[nb.aper02_flux>abs(candf)/6.3]
        rec[f"noneighb_{filt}"]=bool(len(nb)==0)
        if len(nb): allpass=False
        xi, yi = int(round(x)), int(round(y)); R=55; sub=a2[yi-R:yi+R+1, xi-R:xi+R+1].astype(float)-mm["sky"]
        peak=np.nanpercentile(sub,99.9) if np.isfinite(sub).any() else 1.0
        ax.imshow(np.arcsinh(np.clip(sub,None,None)/max(peak*0.05,1e-9)),origin="lower",cmap="viridis")
        ax.plot(R,R,"r+",ms=12); ax.set_title(f"{filt} g={mm['growth']:.2f}/{gstar:.2f} off={mm['centroid_off_arcsec']:.2f}",fontsize=8); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"{prog} {cell} ra={cand.ra:.6f} dec={cand.dec:+.6f} {cand.pixel_group}",fontsize=9)
    outp=f"work/muse_metalpoorstars/cutouts/{rec['cid']}.png"; fig.savefig(outp,dpi=90); plt.close(fig)
    rec["cutout"]=outp; rec["pixel_pass"]=bool(allpass); rows.append(rec); print(rec["cid"],"PASS" if allpass else "FAIL",flush=True)
R=pd.DataFrame(rows); R.to_csv(f"work/muse_metalpoorstars/pixel_verdicts_{ONLY}.csv" if ONLY else "work/muse_metalpoorstars/pixel_verdicts.csv",index=False)
print(R.groupby(["prog","pixel_pass"]).size().to_string() if len(R) else "none")
print("DONE05")
