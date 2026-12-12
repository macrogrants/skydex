"""(b) Forced fixed-position aperture photometry on L3 per-visit coadds (RULES frozen 2026-12-12).
Targets: tentative 1062 suspect ALL covering combos; other 22 unique parent primary passers ONLY missing combos.
Controls per coadd: 20 random (seed 20261212) + 4 cardinal +-3arcsec offsets.
Usage: 02_forced.py [prog|all]  outputs forced_percombo_<arg>.csv, forced_controls_<arg>.csv (+ verdict for 1062 tentative when run)
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io
from scipy.spatial import cKDTree
PX=0.055; OUTD="work/muse_blueforced"
EE={"f062":0.80,"f087":0.79,"f106":0.78,"f129":0.71,"f158":0.62,"f184":0.52}
def meta_all(prog):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob(f"work/highz/cat/{prog}/meta_*.csv")],ignore_index=True).drop_duplicates(["cell","visit","filt"])
    m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
    return m
def load_cat(prog,cell):
    c=pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet"); c["visit"]=c.visit.astype(str); c["filt"]=c.filt.astype(str); return c
def peak_off(arr,x,y,swap):
    h=10; xi,yi=int(round(x)),int(round(y))
    sub=arr[yi-h:yi+h+1,xi-h:xi+h+1] if not swap else arr[xi-h:xi+h+1,yi-h:yi+h+1]
    if sub.size==0 or not np.isfinite(sub).any(): return np.inf
    dy,dx=np.unravel_index(int(np.nanargmax(sub)),sub.shape); return float(np.hypot(dx-h,dy-h))
def measure(a2,e2,x,y):
    xi,yi=int(round(x)),int(round(y)); R=45
    sub=a2[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8"); esub=e2[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8")
    H,W=sub.shape; yy,xx=np.mgrid[0:H,0:W]; r=np.hypot(xx-R,yy-R)*PX
    ann=(r>1.4)&(r<2.2); sky=float(np.nanmedian(sub[ann])); s=sub-sky
    ann_std=float(np.nanstd(sub[ann])) if ann.any() else np.nan
    sky_err=1.253*ann_std/np.sqrt(int(ann.sum())) if ann.any() and np.isfinite(ann_std) else np.nan
    out=dict(sky=sky)
    for name,rr in (("02",0.2),("04",0.4)):
        m=r<=rr; Nap=int(m.sum())
        f=float(np.nansum(s[m]))
        ev=np.nansum(esub[m]**2) if np.isfinite(esub[m]).any() else np.nan
        err=float(np.sqrt(ev+(Nap*sky_err)**2)) if np.isfinite(ev) and np.isfinite(sky_err) else np.nan
        out[f"f{name}_raw"]=f; out[f"e{name}_raw"]=err
    m=(r<=0.3)&(s>0)
    if m.sum()>3 and np.nansum(s[m])>0:
        cx=float(np.nansum(xx[m]*s[m])/np.nansum(s[m])); cy=float(np.nansum(yy[m]*s[m])/np.nansum(s[m])); off=float(np.hypot(cx-R,cy-R)*PX)
    else: off=np.inf
    out["centoff"]=off; out["growth"]=(out["f04_raw"]/out["f02_raw"] if out["f02_raw"] else np.nan)
    return out
arg=sys.argv[1] if len(sys.argv)>1 else "all"
cand=pd.read_csv("work/muse_bluecompact/candidates.csv",dtype={"prog":str})
cand["rk1"]=(cand.ra*3600).round().astype(int).astype(str)+"_"+(cand.dec*3600).round().astype(int).astype(str)
uniq=cand.drop_duplicates(["prog","rk1"],keep="first").reset_index(drop=True)
tent_mask=(np.abs(uniq.ra-58.988976)<1e-3)&(np.abs(uniq.dec+48.994842)<1e-3)
targets=[]
for _,r in uniq.iterrows():
    if arg!="all" and str(r.prog)!=arg: continue
    targets.append(dict(prog=str(r.prog),cell=r.cell,ra=float(r.ra),dec=float(r.dec),x=float(r.x),y=float(r.y),
                        is_tentative=bool(tent_mask.loc[_]) if _ in tent_mask.index else False,
                        parent_c062=r.c062_158 if "c062_158" in r else np.nan,parent_c106=r.c106_158 if "c106_158" in r else np.nan,
                        parent_c158_184=r.c158_184 if "c158_184" in r else np.nan))
# fix tentative flag by position (index alignment safety)
for t in targets: t["is_tentative"]=bool(abs(t["ra"]-58.988976)<1e-3 and abs(t["dec"]+48.994842)<1e-3)
print("targets",arg,len(targets),[t["is_tentative"] for t in targets],flush=True)
metas={}; orient={}; catcache={}
def get_meta(p):
    if p not in metas: metas[p]=meta_all(p)
    return metas[p]
def get_cat(p,cell):
    k=(p,cell)
    if k not in catcache: catcache.clear(); catcache[k]=load_cat(p,cell)
    return catcache[k]
# build combo list
combos=[]  # dict per target-combo
for ti,t in enumerate(targets):
    m=get_meta(t["prog"]); mm=m[m.cell==t["cell"]]
    cat=get_cat(t["prog"],t["cell"])
    for r in mm.itertuples():
        g=cat[(cat.visit==str(r.visit))&(cat.filt==r.filt)]
        dmin=np.inf; catflux=np.nan
        if len(g):
            dd=np.hypot(g.x_centroid-t["x"],g.y_centroid-t["y"])*PX; j=int(np.argmin(dd)); dmin=float(dd.iloc[j]); catflux=float(g.aper02_flux.iloc[j])
        catalogued=bool(dmin<=0.30)
        if t["is_tentative"] or not catalogued:
            combos.append(dict(tid=ti,prog=t["prog"],cell=t["cell"],visit=str(r.visit),filt=r.filt,key=r.ckey,t_mean=r.t_mean,
                               ra=t["ra"],dec=t["dec"],x=t["x"],y=t["y"],is_tentative=t["is_tentative"],catalogued=catalogued,
                               cat_dist_arcsec=dmin,cat_aper02_flux=catflux))
print("combos to measure:",len(combos),"tentative:",sum(c["is_tentative"] for c in combos),"catalogued among them:",sum(c["catalogued"] for c in combos),flush=True)
rows=[]; ctrlrows=[]
for gi,c in enumerate(sorted(combos,key=lambda z:(z["prog"],z["cell"],z["filt"],z["visit"]))):
    prog,cell,visit,filt=c["prog"],c["cell"],c["visit"],c["filt"]
    cat=get_cat(prog,cell); gg=cat[(cat.visit==visit)&(cat.filt==filt)].copy()
    gg["sncat"]=gg.aper02_flux/gg.aper02_flux_err
    try:
        arr=np.asarray(l3io.read_array(c["key"],"data")); err=np.asarray(l3io.read_array(c["key"],"err"))
    except Exception as e:
        rows.append({**c,"fetch_error":str(e)[:200]}); print("FETCH FAIL",c,e,flush=True); continue
    if prog not in orient:
        b=gg.sort_values("sncat",ascending=False).iloc[0]
        offA=peak_off(arr,b.x_centroid,b.y_centroid,False); offB=peak_off(arr,b.x_centroid,b.y_centroid,True)
        orient[prog]=bool(offB<offA); print("orient",prog,"swap",orient[prog],offA,offB,flush=True)
    a2=arr.T if orient[prog] else arr; e2=err.T if orient[prog] else err
    # calibration: up to 20 bright isolated cat sources >=2arcsec from target, greedy
    calib=np.nan; ncal=0; picked=[]
    candgg=gg[gg.sncat>=30].sort_values("aper02_flux",ascending=False).head(200)
    for _,b in candgg.iterrows():
        if len(picked)>=20: break
        if np.hypot(b.x_centroid-c["x"],b.y_centroid-c["y"])*PX<2.0: continue
        if any(np.hypot(b.x_centroid-px,b.y_centroid-py)*PX<2.0 for px,py in picked): continue
        mb=measure(a2,e2,b.x_centroid,b.y_centroid)
        if np.isfinite(mb["f02_raw"]) and mb["f02_raw"]>0:
            picked.append((b.x_centroid,b.y_centroid)); 
            if not np.isfinite(calib): calib=float(b.aper02_flux/mb["f02_raw"]); ratios=[calib]
            else: ratios.append(float(b.aper02_flux/mb["f02_raw"])); calib=float(np.median(ratios))
            ncal=len(ratios)
    calib=float(np.median(ratios)) if ncal else np.nan
    # star growth for morphology
    gstar=np.nan
    for _,b in gg[gg.sncat>=30].sort_values("sncat",ascending=False).head(50).iterrows():
        if np.hypot(b.x_centroid-c["x"],b.y_centroid-c["y"])>200:
            gstar=measure(a2,e2,b.x_centroid,b.y_centroid)["growth"]; break
    mt=measure(a2,e2,c["x"],c["y"])
    rec={**c,"fetch_error":"","calib_factor":calib,"ncal":ncal,"growth_star":gstar,
         "f02_raw":mt["f02_raw"],"e02_raw":mt["e02_raw"],"f04_raw":mt["f04_raw"],"growth":mt["growth"],"centoff":mt["centoff"],
         "R_growth_ratio":(mt["growth"]/gstar if np.isfinite(gstar) and gstar else np.nan)}
    rec["f02_njy_aper02"]=mt["f02_raw"]*calib if np.isfinite(calib) else np.nan
    rec["e02_njy"]=mt["e02_raw"]*calib if np.isfinite(calib) else np.nan
    rec["sn02"]=(rec["f02_njy_aper02"]/rec["e02_njy"] if rec["e02_njy"] and np.isfinite(rec["e02_njy"]) else np.nan)
    rec["f02_njy_ee"]=rec["f02_njy_aper02"]/EE.get(filt,np.nan) if np.isfinite(rec["f02_njy_aper02"]) else np.nan
    rec["coverage_none"]=bool(not np.isfinite(mt["sky"]))
    rows.append(rec)
    # controls
    rng=np.random.default_rng(20261212+gi)
    pts=np.c_[gg.x_centroid.to_numpy(float),gg.y_centroid.to_numpy(float)]
    tree=cKDTree(pts) if len(pts) else None
    def far_from_cat(x,y,rad_px):
        if tree is None: return True
        d,_=tree.query([x,y]); return bool(d>rad_px)
    ntry=0; made=0
    while made<20 and ntry<500:
        ntry+=1; rx=float(rng.uniform(150,4800)); ry=float(rng.uniform(150,4800))
        if np.hypot(rx-c["x"],ry-c["y"])*PX<=2.0: continue
        if not far_from_cat(rx,ry,2.0/PX): continue
        mc=measure(a2,e2,rx,ry); made+=1
        cf=mc["f02_raw"]*calib if np.isfinite(calib) else np.nan; ce=mc["e02_raw"]*calib if np.isfinite(calib) else np.nan
        ctrlrows.append(dict(kind="random",gi=gi,prog=prog,cell=cell,visit=visit,filt=filt,x=rx,y=ry,
            tid=c["tid"],is_tentative=c["is_tentative"],f02_njy=cf,e02_njy=ce,sn02=(cf/ce if ce and np.isfinite(ce) else np.nan),growth=mc["growth"],contaminated=False))
    for dx,dy,lab in ((3/PX,0,"+x"),(-3/PX,0,"-x"),(0,3/PX,"+y"),(0,-3/PX,"-y")):
        ox,oy=c["x"]+dx,c["y"]+dy; mc=measure(a2,e2,ox,oy)
        cf=mc["f02_raw"]*calib if np.isfinite(calib) else np.nan; ce=mc["e02_raw"]*calib if np.isfinite(calib) else np.nan
        cont=not far_from_cat(ox,oy,1.5/PX)
        ctrlrows.append(dict(kind=f"offset{lab}",gi=gi,prog=prog,cell=cell,visit=visit,filt=filt,x=ox,y=oy,
            tid=c["tid"],is_tentative=c["is_tentative"],f02_njy=cf,e02_njy=ce,sn02=(cf/ce if ce and np.isfinite(ce) else np.nan),growth=mc["growth"],contaminated=bool(cont)))
    print("combo",gi+1,"/",len(combos),prog,cell,filt,visit,"cat=",c["catalogued"],"sn02=",round(float(rec["sn02"]),2) if rec["sn02"]==rec["sn02"] else None,"calib_n=",ncal,"R=",rec["R_growth_ratio"],flush=True)
    del arr,err,a2,e2
R=pd.DataFrame(rows); C=pd.DataFrame(ctrlrows)
R.to_csv(f"{OUTD}/forced_percombo_{arg}.csv",index=False); C.to_csv(f"{OUTD}/forced_controls_{arg}.csv",index=False)
print("target combos",len(R),"controls",len(C))
if len(C):
    rnd=C[C.kind=="random"]; print("random control SN>=5 frac",float((rnd.sn02>=5).mean()),"n",len(rnd),"SN>=3 frac",float((rnd.sn02>=3).mean()))
    off=C[C.kind.str.startswith("offset")]; print("offset controls n",len(off),"SN>=5 frac",float((off.sn02>=5).mean()) if len(off) else None)
# tentative verdict
T=R[R.is_tentative==True] if len(R) and "is_tentative" in R else pd.DataFrame()
if len(T):
    n_cov_none=int(T.coverage_none.sum()) if "coverage_none" in T else 0
    if "coverage_none" in T: T=T[~T.coverage_none]
    lines=["no-coverage combos excluded: %d"%n_cov_none]; ok=True; medflux={}
    for filt,g in T.groupby("filt"):
        medflux[filt]=float(g.f02_njy_ee.median())
        det5=bool((g.sn02>=5).any()); medsn=float(g.sn02.median()); frac3=float((g.sn02>=3).mean())
        good=det5 and medsn>=3 and frac3>=0.5; ok=ok and good
        lines.append(f"{filt}: nvis={len(g)} anySN5={det5} medianSN={medsn:.2f} fracSN>=3={frac3:.2f} medianEEflux_njy={medflux[filt]:.1f} pass={good}")
    def mag(f): return 31.4-2.5*np.log10(f) if f and np.isfinite(f) and f>0 else np.nan
    trow=targets[[i for i,t in enumerate(targets) if t["is_tentative"]][0]]
    pairs=[("f062","f158",trow["parent_c062"]),("f106","f158",trow["parent_c106"]),("f158","f184",trow["parent_c158_184"])]
    for a,b,pc in pairs:
        fc=mag(medflux.get(a,np.nan))-mag(medflux.get(b,np.nan)); d=abs(fc-pc) if np.isfinite(fc) and np.isfinite(pc) else np.inf
        lines.append(f"colour {a}-{b}: forced={fc:.3f} parent_cat={pc:.3f} diff={d:.3f} pass={d<=0.30}")
        ok=ok and (d<=0.30)
    medR=float(T.R_growth_ratio.median()) if T.R_growth_ratio.notna().any() else np.nan
    lines.append("median R_growth_ratio = %.3f morphology=%s"%(medR,"broader-than-stellar" if medR>=1.15 else "point-like"))
    lines.append(f"FORCED_CONSISTENT={ok}")
    open(f"{OUTD}/forced_tentative_verdict_{arg}.txt","w").write("\n".join(lines)+"\n")
    print("\n".join(lines))
