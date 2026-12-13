import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel verification of top Tier-B novel objects (steering: verify first). Aperture flux on L2 cal
# cutouts (ranged reads, nothing retained) in member exposures of the catalogue-extreme visits.
# Pattern copied read-only from code/highz/09_l2check.py (wcs/sky2pix) and code/bulge2/pix.py (cutout).
import sys, io, re, glob, json, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, requests, asdf
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
sys.path.insert(0,os.path.join(ROOT,"code/bulge2")); import pix as L2PIX
OUT=os.path.join(ROOT,"work/muse_gaia4var/results")
BUCKET="https://stpubdata.s3.amazonaws.com/"; S=requests.Session(); S.headers["User-Agent"]="sky-gaia4var/1.0"
def get(k,tries=3):
    for t in range(tries):
        try:
            r=S.get(BUCKET+k,timeout=120)
            if r.status_code==200: return r.content
            print("GET",k,r.status_code,flush=True)
            if r.status_code==404: return None
        except Exception as e:
            print("GETFAIL",k,repr(e),flush=True)
    return None
_w={}
def wcs(prog,stem):
    k=f"roman/public/{prog}/L2/{stem}_wcs.asdf"
    if k not in _w:
        raw=get(k)
        if raw is None: _w[k]=None
        else:
            af=asdf.open(io.BytesIO(raw)); _w[k]=af["roman"]["wcs_l2"]
    return _w[k]
def sky2pix(w,ra,dec):
    x,y=2044.0,2044.0
    for _ in range(12):
        r0,d0=w(x,y); r1,d1=w(x+1,y); r2,d2=w(x,y+1); cd=np.cos(np.radians(dec))
        A=np.array([[(r1-r0)*cd,(r2-r0)*cd],[d1-d0,d2-d0]]); b=np.array([((ra-r0+180)%360-180)*cd,dec-d0])
        try: dx,dy=np.linalg.solve(A,b)
        except Exception: return np.nan,np.nan
        x+=dx; y+=dy
        if abs(dx)+abs(dy)<1e-4: break
    return float(x),float(y)
def aperture(st,x,y):
    # st['data'] half=12 stamp centred near (x,y); sum r<=4px minus border-median background
    d=np.asarray(st["data"],dtype=float); cy,cx=d.shape[0]//2,d.shape[1]//2
    yy,xx=np.mgrid[0:d.shape[0],0:d.shape[1]]; r=np.hypot(xx-cx,yy-cy)
    border=np.nanmedian(d[(r>=9)&(r<=12)]); bg=np.nanmedian(d[r>=10]) if np.isfinite(np.nanmedian(d[r>=10])) else 0.0
    return float(np.nansum((d-bg)[r<=4]))

CANDS=[("1049","3836285610788760320"),("1062","4829783839244123776"),("1062","4829819680745116800")]
results=[]
for prog,sid in CANDS:
    G=pd.read_csv(os.path.join(OUT,f"deduped_{prog}.csv"),dtype={"source_id":str})
    base=G[G.tier.isin(["primary_pm","secondary_nopm_cat"])].reset_index(drop=True)
    srow=base[base.source_id==sid]
    if not len(srow): print(prog,sid,"not in base"); continue
    si=int(srow.index[0]); ra=float(srow.ra_prop.iloc[0]); dec=float(srow.dec_prop.iloc[0])
    cells=pd.read_csv(os.path.join(OUT,f"tierB_cells_{prog}_real.csv"),dtype={"visit":str})
    cells=cells[cells.star_idx==si]
    B=pd.read_csv(os.path.join(OUT,"tierB_results.csv"),dtype={"source_id":str})
    bb=B[(B.source_id==sid)&(B.prog.astype(str)==prog)&(B.control=="real")&(B.pass_tierb)]
    if not len(bb): print(prog,sid,"no tierB pass cells"); continue
    filt=str(bb.sort_values("frac_range",ascending=False).iloc[0].filt)
    cf=cells[cells.filt.astype(str)==filt].copy()
    cf=cf[np.isfinite(cf.flux)]
    vmin=str(cf.loc[cf.flux.idxmin(),"visit"]); vmax=str(cf.loc[cf.flux.idxmax(),"visit"])
    fmin=float(cf.flux.min()); fmax=float(cf.flux.max())
    print(f"{prog} {sid} filt={filt} catflux min={fmin:.0f}@{vmin} max={fmax:.0f}@{vmax} ratio={fmax/fmin:.3f}",flush=True)
    meta=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob(os.path.join(ROOT,f"work/highz/cat/{prog}/meta_*.csv"))],ignore_index=True)
    visit_med={}
    for lab,visit in [("min",vmin),("max",vmax)]:
        # find tile file containing this star in this visit/filt
        cosd=np.cos(np.radians(dec)); cellname=None
        for f in sorted(glob.glob(os.path.join(ROOT,f"work/highz/cat/{prog}/*.parquet"))):
            try: d=pd.read_parquet(f,columns=["ra","dec","visit","filt","psf_flux"])
            except Exception: continue
            m=(d.visit.astype(str)==visit)&(d.filt.astype(str)==filt)&np.isfinite(d.psf_flux)
            if not m.any(): continue
            dd=d[m]; sep=np.hypot((dd.ra.values-ra)*cosd,(dd.dec.values-dec))*3600
            if sep.min()<=0.6: cellname=os.path.basename(f)[:-8]; break
        print(f"  {lab} visit {visit} cell={cellname}",flush=True)
        if cellname is None: continue
        mm=meta[(meta.cell==cellname)&(meta.visit.astype(str)==visit)&(meta.filt.astype(str)==filt)]
        if not len(mm): print("   no meta row"); continue
        key=str(mm.iloc[0].key); asnkey=key.replace("/L4/","/L3/").replace("_cat.parquet","_asn.json")
        raw=get(asnkey)
        if raw is None: print("   asn fetch failed",asnkey); continue
        members=sorted(m["expname"].replace("_cal.asdf","") for m in json.loads(raw)["products"][0]["members"])
        sample=members[::max(1,len(members)//4)][:4]
        fluxes=[]
        for stem in sample:
            sprog=str(int(stem[1:6])); w=wcs(sprog,stem)
            if w is None: continue
            x,y=sky2pix(w,ra,dec)
            if not (16<=x<4072 and 16<=y<4072): continue
            k=f"roman/public/{sprog}/L2/{stem}_cal.asdf"
            try:
                st=L2PIX.cutout(k,x,y,half=12,names=("data",))
                if st is None: continue
                fl=aperture(st,x,y); fluxes.append(fl); print(f"   {lab} {stem} pix=({x:.1f},{y:.1f}) aper={fl:.1f}",flush=True)
            except Exception as e:
                print(f"   {lab} {stem} cutout failed {e!r}",flush=True)
        visit_med[lab]=float(np.median(fluxes)) if fluxes else np.nan
        results.append(dict(prog=prog,source_id=sid,filt=filt,visit_lab=lab,visit=visit,cat_flux=(fmin if lab=="min" else fmax),pixel_median_ap=visit_med[lab],n_exp=len(fluxes)))
    if "min" in visit_med and "max" in visit_med and np.isfinite(visit_med["min"]) and visit_med["min"]!=0:
        print(f"RESULT {prog} {sid}: catalogue ratio max/min={fmax/fmin:.3f} pixel ratio={visit_med['max']/visit_med['min']:.3f} (pixel min={visit_med['min']:.1f} max={visit_med['max']:.1f})",flush=True)
pd.DataFrame(results).to_csv(os.path.join(OUT,"pixel_tierB_top.csv"),index=False)
print(pd.DataFrame(results).to_string(index=False) if results else "no pixel results")
