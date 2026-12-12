"""(a) Pixel checks of ALL unique point-like tier positions (RULES frozen 2026-12-12).
Grouped by (prog,cell,visit,filter): each L3 coadd range-read once via code/highz/l3io (read-only).
Usage: 01_point_pixel.py <prog|all>   outputs work/muse_blueforced/point_pixel_perfilter_<prog>.csv
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io
PX=0.055; OUTD="work/muse_blueforced"
def meta_map(prog):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob(f"work/highz/cat/{prog}/meta_*.csv")],ignore_index=True).drop_duplicates(["cell","visit","filt"])
    m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
    return {(r.cell,r.visit,r.filt):r.ckey for r in m.itertuples()}, {(r.cell,r.visit,r.filt):r.t_mean for r in m.itertuples()}
def load_cat(prog,cell):
    c=pd.read_parquet(f"work/highz/cat/{prog}/{cell}.parquet"); c["visit"]=c.visit.astype(str); c["filt"]=c.filt.astype(str); return c
def peak_off(arr,x,y,swap):
    h=10; xi,yi=int(round(x)),int(round(y))
    sub=arr[yi-h:yi+h+1,xi-h:xi+h+1] if not swap else arr[xi-h:xi+h+1,yi-h:yi+h+1]
    if sub.size==0 or not np.isfinite(sub).any(): return np.inf
    dy,dx=np.unravel_index(int(np.nanargmax(sub)),sub.shape); return float(np.hypot(dx-h,dy-h))
def measure(a2,x,y):
    xi,yi=int(round(x)),int(round(y)); R=45
    sub=a2[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8"); H,W=sub.shape
    yy,xx=np.mgrid[0:H,0:W]; r=np.hypot(xx-R,yy-R)*PX
    sky=float(np.nanmedian(sub[(r>1.4)&(r<2.2)])); s=sub-sky
    m02=r<=0.2; m04=r<=0.4; ap02=r[(r>1.4)&(r<2.2)]
    f02=float(np.nansum(s[m02])); f04=float(np.nansum(s[m04]))
    ann=s[(r>1.4)&(r<2.2)]; ann_std=float(np.nanstd(ann)) if ann.size else np.nan
    pres_sn=f02/(ann_std*np.sqrt(int(m02.sum()))) if ann_std and np.isfinite(ann_std) else np.nan
    m=(r<=0.3)&(s>0)
    if m.sum()>3 and np.nansum(s[m])>0:
        cx=float(np.nansum(xx[m]*s[m])/np.nansum(s[m])); cy=float(np.nansum(yy[m]*s[m])/np.nansum(s[m])); off=float(np.hypot(cx-R,cy-R)*PX)
    else: off=np.inf
    return dict(f02=f02,f04=f04,growth=(f04/f02 if f02 else np.nan),centoff=off,presence_sn=float(pres_sn),sky=sky)
def wedge_toward(a2,x,y,xb,yb):
    xi,yi=int(round(x)),int(round(y)); R=20
    sub=a2[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8"); H,W=sub.shape
    yy,xx=np.mgrid[0:H,0:W]; dx,dy=xx-R,yy-R; r=np.hypot(dx,dy); ang=np.arctan2(dy,dx); ta=np.arctan2(yb-y,xb-x)
    def w(a0):
        d=np.abs((ang-a0+np.pi)%(2*np.pi)-np.pi); m=(r>=3)&(r<=15)&(d<0.35); return float(np.nanmean(sub[m])) if m.any() else np.nan
    return w(ta),w(ta+np.pi)
prog_arg=sys.argv[1] if len(sys.argv)>1 else "all"
pt=pd.read_csv("work/muse_bluecompact/point_tier.csv",dtype={"prog":str})
pt["rk1"]=(pt.ra*3600).round().astype(int).astype(str)+"_"+(pt.dec*3600).round().astype(int).astype(str)
pt=pt.drop_duplicates(["prog","rk1"],keep="first").reset_index(drop=True)
if prog_arg!="all": pt=pt[pt.prog==prog_arg].reset_index(drop=True)
print(f"unique point positions to check ({prog_arg}): {len(pt)}",flush=True)
checked={"1062":["f062","f158","f184"],"1084":["f087","f158","f184"],"1049":["f062","f158"]}
metas={}; orient={}; catcache={}
def get_meta(p):
    if p not in metas: metas[p]=meta_map(p)
    return metas[p]
def get_cat(p,cell):
    k=(p,cell)
    if k not in catcache: catcache.clear(); catcache[k]=load_cat(p,cell)
    return catcache[k]
# determine best visit/row per source-filter
tasks={}  # (prog,cell,visit,filt) -> list of dicts
srcinfo=[]
for i,r in pt.iterrows():
    prog,cell=str(r.prog),r.cell; x,y=float(r.x),float(r.y)
    cat=get_cat(prog,cell); near=cat[np.hypot(cat.x_centroid-x,cat.y_centroid-y)<=4.5]
    info=dict(uid=i,prog=prog,cell=cell,ra=float(r.ra),dec=float(r.dec),x=x,y=y)
    for filt in checked[prog]:
        g=near[near.filt==filt].copy()
        if not len(g):
            info[f"novisit_{filt}"]=True; continue
        g["sncat"]=g.aper02_flux/g.aper02_flux_err
        b=g.sort_values("sncat",ascending=False).iloc[0]; visit=str(b.visit)
        info[f"visit_{filt}"]=visit; info[f"candflux_{filt}"]=float(b.psf_flux) if "psf_flux" in b else float(b.aper02_flux)
        key=get_meta(prog)[0].get((cell,visit,filt))
        info[f"key_{filt}"]=key
        if key is None: info[f"novisit_{filt}"]=True; continue
        tasks.setdefault((prog,cell,visit,filt),[]).append(dict(uid=i,filt=filt))
    srcinfo.append(info)
rows=[]
for (prog,cell,visit,filt),lst in sorted(tasks.items()):
    key=get_meta(prog)[0][(cell,visit,filt)]; cat=get_cat(prog,cell)
    gg=cat[(cat.visit==visit)&(cat.filt==filt)].copy(); gg["sncat"]=gg.aper02_flux/gg.aper02_flux_err
    try: arr=np.asarray(l3io.read_array(key,"data"))
    except Exception as e:
        for t in lst: rows.append(dict(uid=t["uid"],prog=prog,cell=cell,visit=visit,filt=filt,fetch_error=str(e)[:200]))
        print("FETCH FAIL",prog,cell,visit,filt,e,flush=True); continue
    if prog not in orient:
        b=gg.sort_values("sncat",ascending=False).iloc[0]
        offA=peak_off(arr,b.x_centroid,b.y_centroid,False); offB=peak_off(arr,b.x_centroid,b.y_centroid,True)
        orient[prog]=bool(offB<offA); print("orient",prog,"swap",orient[prog],offA,offB,flush=True)
    a2=arr.T if orient[prog] else arr
    # stellar control: brightest sn>=30 at least 200px from all targets in group
    txys=[(srcinfo[t["uid"]]["x"],srcinfo[t["uid"]]["y"]) for t in lst]
    gstar=np.nan; starinfo=""
    cand=gg[gg.sncat>=30].sort_values("sncat",ascending=False).head(300)
    for _,b in cand.iterrows():
        if all(np.hypot(b.x_centroid-tx,b.y_centroid-ty)>200 for tx,ty in txys):
            mm=measure(a2,b.x_centroid,b.y_centroid); gstar=mm["growth"]; starinfo=f"star x={b.x_centroid:.1f} y={b.y_centroid:.1f} sn={b.sncat:.1f}"; break
    for t in lst:
        si=srcinfo[t["uid"]]; x,y=si["x"],si["y"]; mm=measure(a2,x,y)
        candf=si.get(f"candflux_{filt}",np.nan)
        br=gg[(np.hypot(gg.x_centroid-x,gg.y_centroid-y)<272)&(np.hypot(gg.x_centroid-x,gg.y_centroid-y)>5)]
        br=br[br.aper02_flux>50*max(abs(candf or 0),1e-9)] if np.isfinite(candf or np.nan) else br.iloc[0:0]
        spike=False; wnote=""
        if len(br):
            b=br.sort_values("aper02_flux",ascending=False).iloc[0]; wt,wo=wedge_toward(a2,x,y,b.x_centroid,b.y_centroid)
            wnote=f"wt={wt:.3g} wo={wo:.3g} brflux_ratio={b.aper02_flux/max(abs(candf),1e-9):.0f}"
            if np.isfinite(wt) and np.isfinite(wo) and wt>3*max(abs(wo),1e-12) and wt>0: spike=True
        nb=gg[(np.hypot(gg.x_centroid-x,gg.y_centroid-y)<=22)&(np.hypot(gg.x_centroid-x,gg.y_centroid-y)>4.5)]
        nb=nb[nb.aper02_flux>abs(candf)/6.3] if np.isfinite(candf or np.nan) else nb.iloc[0:0]
        rows.append(dict(uid=t["uid"],prog=prog,cell=cell,visit=visit,filt=filt,t_mean=get_meta(prog)[1].get((cell,visit,filt),""),
            ra=si["ra"],dec=si["dec"],x=x,y=y,f02=mm["f02"],f04=mm["f04"],growth=mm["growth"],growth_star=gstar,
            R=(mm["growth"]/gstar if np.isfinite(gstar) and gstar else np.nan),centoff=mm["centoff"],presence_sn=mm["presence_sn"],
            present=bool(mm["presence_sn"]>=5),centred=bool(mm["centoff"]<=0.30),spike_fail=bool(spike),wedge_note=wnote,
            neighbour_fail=bool(len(nb)>0),neighbour_note=(f"{len(nb)} nb" if len(nb) else ""),star_note=starinfo,
            edge_ok=bool(100<=x<4900 and 100<=y<4900),fetch_error=""))
    print("group done",prog,cell,visit,filt,"n=",len(lst),"gstar=",gstar,flush=True)
    del arr,a2
R=pd.DataFrame(rows); R.to_csv(f"{OUTD}/point_pixel_perfilter_{prog_arg}.csv",index=False)
# classification per source (only sources attempted in this run subset)
ver=[]
for si in srcinfo:
    g=R[R.uid==si["uid"]] if len(R) else R
    rec=dict(uid=si["uid"],prog=si["prog"],cell=si["cell"],ra=si["ra"],dec=si["dec"],x=si["x"],y=si["y"],n_checked=len(g))
    if len(g)==0: rec["class"]="INCONCLUSIVE"; rec["reason"]="no filter measured"; ver.append(rec); continue
    rec["median_R"]=float(g.R.median()) if g.R.notna().any() else np.nan
    rec["n_R_ge115"]=int((g.R>=1.15).sum()); rec["max_centoff"]=float(g.centoff.max())
    rec["present_all"]=bool(g.present.all()); rec["centred_all"]=bool(g.centred.all())
    rec["any_spike"]=bool(g.spike_fail.any()); rec["f158_neighbour"]=bool(g[g.filt=="f158"].neighbour_fail.any()) if (g.filt=="f158").any() else False
    rec["filters_present"]=";".join(f"{r.filt}:{r.presence_sn:.1f}" for r in g.itertuples() if np.isfinite(r.presence_sn))
    fetch_fail=bool((g.fetch_error.astype(str)!="").any()) if "fetch_error" in g else False
    if (not rec["present_all"]) or (g.centoff>0.60).any() or int((g.centoff>0.30).sum())>=2 or rec["any_spike"] or rec["f158_neighbour"]:
        rec["class"]="ARTEFACT_OR_MISMATCH"
        rs=[]
        if not rec["present_all"]: rs.append("absent_in_filter")
        if (g.centoff>0.60).any() or int((g.centoff>0.30).sum())>=2: rs.append("centroid_off")
        if rec["any_spike"]: rs.append("spike_wedge")
        if rec["f158_neighbour"]: rs.append("f158_neighbour")
        rec["reason"]=";".join(rs)
    elif fetch_fail or not np.isfinite(rec["median_R"]) or rec["median_R"]<0.80:
        rec["class"]="INCONCLUSIVE"; rec["reason"]="fetch_or_lowR_or_no_star"
    elif rec["median_R"]>=1.15 and rec["n_R_ge115"]>=2:
        rec["class"]="EXTENDED_ANOMALY"; rec["reason"]="medianR>=1.15_and_>=2filters"
    elif 0.80<=rec["median_R"]<1.15:
        rec["class"]="POINTLIKE_CONFIRMED"; rec["reason"]="medianR_in_0.80_1.15"
    else:
        rec["class"]="INCONCLUSIVE"; rec["reason"]="R_ge115_but_not_2filters"
    ver.append(rec)
V=pd.DataFrame(ver); V.to_csv(f"{OUTD}/point_pixel_verdicts_{prog_arg}.csv",index=False)
print(V.groupby(["prog","class"]).size() if len(V) else "empty")
print("done",prog_arg,"sources",len(V))
