import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
prog=sys.argv[1]
second="f062" if prog=="1049" else "f106"
FILTS=["f158",second]
COLS=["ra","dec","semimajor","fluxfrac_radius_50","ellipticity","aper08_flux","aper08_flux_err","kron_flux","is_extended","psf_flags","visit","filt"]
files=sorted(glob.glob("work/highz/cat/%s/*.parquet"%prog))
print(prog,len(files),"cell files; filters",FILTS,flush=True)
parts=[]
for f in files:
    try: d=pd.read_parquet(f,columns=COLS)
    except Exception as e: print("skip",f,e,flush=True); continue
    d["filt"]=d.filt.astype(str).str.lower()
    d=d[d.filt.isin(FILTS)].copy()
    if len(d)==0: continue
    d["gx"]=np.round(d.ra.values*7200).astype(np.int64)
    d["gy"]=np.round(d.dec.values*7200).astype(np.int64)
    d["extf"]=d.is_extended.astype(float).values
    with np.errstate(divide="ignore",invalid="ignore"):
        d["sn08"]=d.aper08_flux.values/d.aper08_flux_err.values
    parts.append(d[["gx","gy","filt","ra","dec","ellipticity","semimajor","fluxfrac_radius_50","sn08","extf","psf_flags","visit","kron_flux","aper08_flux"]])
D=pd.concat(parts,ignore_index=True); del parts
print(prog,"rows in 2 filters",len(D),flush=True)
agg=dict(ra=("ra","median"),dec=("dec","median"),nrows=("ra","size"),nvis=("visit","nunique"),
 ellipticity=("ellipticity","median"),semimajor=("semimajor","median"),r50=("fluxfrac_radius_50","median"),
 sn08=("sn08","median"),ext_mean=("extf","mean"),psf_flags_med=("psf_flags","median"),
 kron_flux=("kron_flux","median"),aper08_flux=("aper08_flux","median"))
G=D.groupby(["gx","gy","filt"]).agg(**agg).reset_index(); del D
flux=np.where(G.kron_flux.values>0,G.kron_flux.values,G.aper08_flux.values)
with np.errstate(divide="ignore",invalid="ignore"):
    G["mag"]=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
G["prog"]=prog
print(prog,"consolidated groups",len(G), G.filt.value_counts().to_dict(),flush=True)
G.to_parquet("work/muse_galellip/cons_%s.parquet"%prog,index=False)
print(json.dumps(dict(prog=prog,files=len(files),groups=int(len(G)))))
