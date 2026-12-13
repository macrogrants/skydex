import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel v2 (Amendment A3): v1 peak/latent columns + single-exposure L4 PSF colour.
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_m13213excess")
from common import read_remote_parquet_columns
ROOT="the project root"; W=f"{ROOT}/work/muse_m13213excess"
R=pd.read_csv(f"{W}/pixel_checks.csv")
sizes={}
for line in open(f"{ROOT}/data/index/keys.tsv"):
    if line.startswith("roman/public/1055/"):
        k=line.rstrip("\n").split("\t"); sizes[k[0]]=int(k[2])
def mag(f): return 31.4-2.5*np.log10(f) if f>0 else np.nan
rows=[]
for n,r in R.iterrows():
    row=dict(ra=float(r.ra),dec=float(r.dec),cat_y=float(r.cat_y),ap_y_v1=float(r.ap_y),pixel_pass_v1=bool(r.pixel_pass))
    psf={}
    for filtl in ["f158","f213"]:
        exp=r[f"exp_{filtl}"]; det=r[f"det_{filtl}"]
        key=f"roman/public/1055/L4/{exp}_{det}_{filtl}_cat.parquet"
        cols,meta,nb=read_remote_parquet_columns(key,sizes[key],["ra","dec","psf_flux","aper02_flux"])
        xy=np.c_[(cols["ra"]-float(r.ra))*np.cos(np.radians(float(r.dec))),cols["dec"]-float(r.dec)]*3600
        d=np.hypot(xy[:,0],xy[:,1]); i=int(np.argmin(d))
        psf[filtl]=mag(float(cols["psf_flux"][i])); row[f"L4psfmag_{filtl}"]=float(psf[filtl]); row[f"catsep_{filtl}"]=float(d[i])
    ypsf=psf["f158"]-psf["f213"]; row["y_psf_L4"]=float(ypsf)
    row["psfcolour_pass"]=bool(np.isfinite(ypsf) and ypsf>=0.0 and abs(ypsf-float(r.cat_y))<=0.40)
    lat=True
    for filtl in ["f158","f213"]:
        pm=r[f"predapmag_{filtl}"]
        ok=bool((not np.isfinite(pm)) or pm>17.5); row[f"latent2v2_{filtl}"]=ok; lat=lat and ok
    row["latent2v2_pass"]=bool(lat)
    row["peak_pass"]=bool(r.peak_pass); row["nn_pass"]=bool(r.nn_pass)
    row["pixel_pass_v2"]=bool(row["peak_pass"] and row["psfcolour_pass"] and row["nn_pass"] and lat)
    rows.append(row); print(n,row,flush=True)
V=pd.DataFrame(rows); V.to_csv(f"{W}/pixel_checks_v2.csv",index=False)
print(f"v2 pixel pass {int(V.pixel_pass_v2.sum())}/{len(V)} psfcolour={int(V.psfcolour_pass.sum())} latent2v2={int(V.latent2v2_pass.sum())} peak={int(V.peak_pass.sum())}",flush=True)
print("PIXEL_V2_DONE",flush=True)
