import os, glob, json
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
OUT="./work/muse_orionvars"; W="./work/irvar"
ix=pd.read_csv(os.path.join(OUT,"orion_exposures_index.csv"))
ix["detector"]=ix.file.str.extract(r"_(wfi\d+)_")[0]
pdets=pd.read_csv(os.path.join(OUT,"pixel_dets.csv"))
top=pd.read_csv(os.path.join(OUT,"pixel_top50.csv"))
mjd1028={2160:pd.to_datetime("2026-10-08T20:24:06.013").to_julian_date()-2400000.5,2161:pd.to_datetime("2026-10-08T20:32:52.740").to_julian_date()-2400000.5}
def det_mjd(fi):
    return ix.mjd.values[int(fi)] if int(fi)<2160 else mjd1028[int(fi)]
FLUX17=10**((31.4-17.0)/2.5)
catcache={}
def load_cat(prog,file):
    if file in catcache: return catcache[file]
    if prog==1083: fn=os.path.join(W,"l4","orion",file+".parquet")
    else: fn=os.path.join(OUT,"l4_1028",file+".parquet")
    try: t=pd.read_parquet(fn,columns=["x_psf","y_psf","psf_flux"])
    except Exception: t=None
    catcache[file]=t; return t
# exposure-detector timeline per detector (1083 + 1028)
timeline={}
for _,r in ix.iterrows(): timeline.setdefault(r.detector,[]).append((float(r.mjd),1083,r.file))
for fn in sorted(glob.glob(os.path.join(OUT,"l4_1028","*.parquet"))):
    stem=os.path.basename(fn)[:-len(".parquet")]
    det=stem.split("_")[-2]; fi=2161 if "0001002" in stem else 2160
    timeline.setdefault(det,[]).append((mjd1028[fi],1028,stem))
for k in timeline: timeline[k]=sorted(timeline[k])
rows=[]
for rank,gg in pdets.groupby("rank"):
    b=gg.loc[gg.catmag.idxmin()]
    fi=int(b.fi); tb=det_mjd(fi); detname=str(b.file).split("_")[-2] if False else None
    import re
    m=re.search(r"_(wfi\d+)_",str(b.file)); detname=m.group(1) if m else "?"
    preds=[e for e in timeline.get(detname,[]) if e[0]<tb-1e-9][-2:]
    worst=None; verdict="clear"
    for (tm,prog,file) in preds:
        t=load_cat(prog,file)
        if t is None: verdict="not_checked"; continue
        sep=np.hypot(t.x_psf.values-float(b.x),t.y_psf.values-float(b.y))
        sel=sep<=2.0
        if sel.any():
            fm=float(np.nanmax(t.psf_flux.values[sel])); mag=31.4-2.5*np.log10(fm) if fm>0 else np.nan
            if fm>FLUX17: verdict="LATENT_SUSPECT"
            if worst is None or fm>worst[0]: worst=(fm,mag,file)
    rows.append(dict(rank=int(rank),cid=int(b.cid),filt=b.filt,bright_file=b.file,bright_mjd=tb,detector=detname,pred_files=[p[2] for p in preds],worst_pred_mag=(worst[1] if worst else None),latent=verdict))
    print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv(os.path.join(OUT,"latent_top50.csv"),index=False)
print("latent counts:",pd.DataFrame(rows).latent.value_counts().to_dict())
# V2455 Ori positive control within-night
st=pd.read_parquet(os.path.join(OUT,"groups.parquet"))
for nm,(ra,dec) in {"V2455Ori":(83.861879,-5.156775),"J05345802":(83.741757,-5.633006)}.items():
    dd=np.hypot((st.ra.values-ra)*np.cos(np.radians(dec))*3600,(st.dec.values-dec)*3600)
    j=np.argmin(dd); cid=st.cid.values[j]
    print(nm,"sep",float(dd[j]),"cid",int(cid)); print(st[st.cid==cid][["filt","n","medsn","satfrac","medmag","dm_range","quality","pass"]].to_string())
# local catalogue disposition for top50: skydex index + irvar arch/known tables
def sph(ra,dec,r0,d0): return np.hypot((np.asarray(ra)-r0)*np.cos(np.radians(d0))*3600,(np.asarray(dec)-d0)*3600)
disp=[]
sky=None
for cand in ["./work/skydex_index/findings.csv","./work/skydex_index/positions.csv"]:
    if os.path.exists(cand):
        try: sky=pd.read_csv(cand); print("skydex file",cand,list(sky.columns)[:20],len(sky)); break
        except Exception as e: print("sky read err",e)
tables=[]
for pat in [os.path.join(W,"arch","orion","*.parquet"),os.path.join(W,"known","orion_*.parquet"),os.path.join(W,"known","*.parquet")]:
    for fn in sorted(glob.glob(pat)): tables.append(fn)
print("local tables",len(tables))
tabdata=[]
for fn in tables:
    try:
        t=pd.read_parquet(fn)
        rc=next((c for c in ["ra","_RAJ2000","RA_ICRS","RAJ2000","ra_icrs"] if c in t.columns),None)
        dc=next((c for c in ["dec","_DEJ2000","DEC_ICRS","DEJ2000","dec_icrs"] if c in t.columns),None)
        if rc is None or dc is None: continue
        tabdata.append((os.path.basename(fn),t,rc,dc))
    except Exception: pass
print("tables with coords",[x[0] for x in tabdata])
for _,r in top.iterrows():
    hits=[]
    if sky is not None:
        rac=next((c for c in sky.columns if c.lower() in ("ra","ra_deg","raj2000")),None); dcc=next((c for c in sky.columns if c.lower() in ("dec","dec_deg","dej2000")),None)
        if rac and dcc:
            s=sph(pd.to_numeric(sky[rac],errors="coerce").values,pd.to_numeric(sky[dcc],errors="coerce").values,r["ra"],r["dec"])
            if np.nanmin(s)<10: hits.append(f"skydex_index:{float(np.nanmin(s)):.1f}arcsec")
    for nm,t,rc,dc in tabdata:
        s=sph(pd.to_numeric(t[rc],errors="coerce").values,pd.to_numeric(t[dc],errors="coerce").values,r["ra"],r["dec"])
        if len(s) and np.nanmin(s)<3: hits.append(f"{nm}:{float(np.nanmin(s)):.2f}arcsec")
    disp.append(dict(rank=int(r["rank"]),cid=int(r.cid),ra=float(r["ra"]),dec=float(r["dec"]),hits=";".join(hits)))
pd.DataFrame(disp).to_csv(os.path.join(OUT,"catalogue_top50_local.csv"),index=False)
print(pd.DataFrame(disp).head(50).to_string())
print("DONE")
