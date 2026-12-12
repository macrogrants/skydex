import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
# usage: 01_build.py <prog>
# Pool L3 sky-cell L4 cats cached read-only in work/highz/cat/<prog>/*.parquet.
# Per filter: cluster detections within 0.5arcsec grid cells (same scheme as
# code/muse_clusters/01_build_catalog.py), median fluxes/morphology.
# Match other filters to F158 reference within 0.6arcsec. No counts looked at here.
prog=sys.argv[1]
REF="f158"
OTHER=["f062","f087","f106","f129","f184"]
cols=["ra","dec","kron_flux","kron_flux_err","psf_flux","psf_flux_err","aper08_flux","aper08_flux_err","aper02_flux","aper02_flux_err","is_extended","sharpness","semimajor","semiminor","fwhm","fluxfrac_radius_50","kron_radius","ellipticity","psf_flags","det_significance","filt","visit"]
files=sorted(glob.glob(f"work/highz/cat/{prog}/*.parquet"))
print(prog,"cells",len(files),flush=True)
parts=[]
for f in files:
    try: d=pd.read_parquet(f,columns=cols)
    except Exception as e: print("skip",f,e); continue
    parts.append(d)
D=pd.concat(parts,ignore_index=True)
D["filt"]=D["filt"].astype(str).str.lower()
print("rows",len(D), D.filt.value_counts().to_dict(), flush=True)
def per_filter(d):
    if len(d)==0:
        return pd.DataFrame(columns=["ra","dec","kron","kron_e","psf","psf_e","aper08","aper08_e","aper02","aper02_e","ext_frac","sharp","sma","smi","fwhm","r50","kronr","ellip","pf","detsig","n","nvisit"])
    g=pd.DataFrame({
        "ra":d.ra.values,"dec":d.dec.values,
        "kron":d.kron_flux.values,"kron_e":d.kron_flux_err.values,
        "psf":d.psf_flux.values,"psf_e":d.psf_flux_err.values,
        "aper08":d.aper08_flux.values,"aper08_e":d.aper08_flux_err.values,
        "aper02":d.aper02_flux.values,"aper02_e":d.aper02_flux_err.values,
        "ext":d.is_extended.values.astype(float),
        "sharp":d.sharpness.values,"sma":d.semimajor.values,"smi":d.semiminor.values,
        "fwhm":d.fwhm.values,"r50":d.fluxfrac_radius_50.values,"kronr":d.kron_radius.values,
        "ellip":d.ellipticity.values,"pf":d.psf_flags.values,"detsig":d.det_significance.values,
        "visit":d.visit.astype(str).values})
    g=g[np.isfinite(g.ra.values)&np.isfinite(g.dec.values)]
    key=(np.round(g.ra.values*7200).astype(np.int64)*1000003+np.round(g.dec.values*7200).astype(np.int64))
    g["k"]=key
    out=g.groupby("k").agg(ra=("ra","median"),dec=("dec","median"),
        kron=("kron","median"),kron_e=("kron_e","median"),psf=("psf","median"),psf_e=("psf_e","median"),
        aper08=("aper08","median"),aper08_e=("aper08_e","median"),aper02=("aper02","median"),aper02_e=("aper02_e","median"),
        ext_frac=("ext","mean"),sharp=("sharp","median"),sma=("sma","median"),smi=("smi","median"),
        fwhm=("fwhm","median"),r50=("r50","median"),kronr=("kronr","median"),ellip=("ellip","median"),
        pf=("pf","median"),detsig=("detsig","median"),n=("kron","size"),nvisit=("visit","nunique")).reset_index(drop=True)
    return out
def match(ref,other,tol=0.6):
    dec0=np.radians(np.median(ref.dec.values))
    def xy(d): return np.column_stack([d.ra.values*np.cos(dec0),d.dec.values])
    if len(other)==0: return np.zeros(len(ref),bool), np.zeros(len(ref),int)
    tree=cKDTree(xy(other)); dist,idx=tree.query(xy(ref),k=1)
    return dist<=tol/3600.0, idx
ref=per_filter(D[D.filt==REF])
ref=ref.rename(columns={"kron":"kron158","kron_e":"kron158_e","psf":"psf158","psf_e":"psf158_e",
    "aper08":"aper08158","aper08_e":"aper08158_e","aper02":"aper02158","aper02_e":"aper02158_e",
    "ext_frac":"ext158","sharp":"sharp158","sma":"sma158","smi":"smi158","fwhm":"fwhm158","r50":"r50158",
    "kronr":"kronr158","ellip":"ellip158","pf":"pf158","detsig":"detsig158","n":"n158","nvisit":"nvis158"})
print("ref clusters",len(ref),flush=True)
res=ref.copy()
for filt in OTHER:
    sub=D[D.filt==filt]
    if len(sub)==0:
        for s in ["kron","psf","aper08"]: res[f"{s}{filt[1:]}"]=np.nan; res[f"{s}{filt[1:]}_e"]=np.nan
        res[f"n{filt[1:]}"]=0; res[f"ext{filt[1:]}"]=np.nan; res[f"r50{filt[1:]}"]=np.nan; res[f"fwhm{filt[1:]}"]=np.nan
        continue
    o=per_filter(sub); ok,idx=match(ref,o)
    suf=filt[1:]
    for src,dst in [("kron",f"kron{suf}"),("kron_e",f"kron{suf}_e"),("psf",f"psf{suf}"),("psf_e",f"psf{suf}_e"),("aper08",f"aper08{suf}"),("aper08_e",f"aper08{suf}_e")]:
        arr=np.full(len(ref),np.nan); arr[ok]=o[src].values[idx[ok]]; res[dst]=arr
    for src,dst in [("ext_frac",f"ext{suf}"),("r50",f"r50{suf}"),("fwhm",f"fwhm{suf}")]:
        arr=np.full(len(ref),np.nan); arr[ok]=o[src].values[idx[ok]]; res[dst]=arr
    nn=np.zeros(len(ref),int); nn[ok]=o.n.values[idx[ok]]; res[f"n{suf}"]=nn
    print(filt,"clusters",len(o),"matched",int(ok.sum()),flush=True)
def ab(x): return 31.4-2.5*np.log10(np.where(np.asarray(x)>0,x,np.nan))
res["m158_kron"]=ab(res.kron158.values)
res["m158_psf"]=ab(res.psf158.values)
res["m158_aper08"]=ab(res.aper08158.values)
# primary flux: kron if >0 else aper08 (record which)
res["fl158"]=np.where(res.kron158.values>0,res.kron158.values,res.aper08158.values)
res["fl158_e"]=np.where(res.kron158.values>0,res.kron158_e.values,res.aper08158_e.values)
res["m158"]=ab(res.fl158.values)
res["sn158"]=res.fl158.values/res.fl158_e.values
res["kron_psf_ratio"]=res.kron158.values/np.where(res.psf158.values>0,res.psf158.values,np.nan)
res["prog"]=prog
os.makedirs("work/muse_faintcounts/cat",exist_ok=True)
out=f"work/muse_faintcounts/cat/sources_{prog}.parquet"
res.to_parquet(out,index=False)
print("saved",out,len(res),flush=True)
print(res[["m158","sn158","ext158","r50158","fwhm158"]].describe().to_string(),flush=True)
