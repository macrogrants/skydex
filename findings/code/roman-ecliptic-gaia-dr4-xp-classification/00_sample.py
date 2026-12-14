import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, json
import pyarrow.parquet as pq
from scipy.spatial import cKDTree
from astropy.time import Time
OUT=pathlib.Path("work/muse_gaiadr4eclipticxp"); OUT.mkdir(parents=True,exist_ok=True)
SRC="work/muse_gaiadr4ecliptic"
meta=pd.read_csv(f"{SRC}/roman_sample_meta.csv")
def abmag(f):
    f=np.asarray(f,float)
    with np.errstate(invalid="ignore"):
        return np.where(f>0, 31.4-2.5*np.log10(np.where(f>0,f,np.nan)), np.nan)
def nn_arcsec(ra,dec):
    ra=np.asarray(ra,float); dec=np.asarray(dec,float)
    ra0=float(np.nanmedian(ra)); dec0=float(np.nanmedian(dec))
    x=(ra-ra0)*np.cos(np.radians(dec0))*3600.0; y=(dec-dec0)*3600.0
    ok=np.isfinite(x)&np.isfinite(y); nn=np.full(len(ra),np.nan)
    tree=cKDTree(np.c_[x[ok],y[ok]])
    dist,_=tree.query(np.c_[x[ok],y[ok]],k=2,workers=1)
    nn[ok]=dist[:,1]
    return nn
frames=[]; counts={}
for _,mr in meta.iterrows():
    field=str(mr.field); prog=str(mr.prog)
    epoch_year=float(Time(float(mr.mjd_median),format="mjd").decimalyear)
    s=pq.read_table(f"{SRC}/roman/sample_{field}.parquet").to_pandas()
    n0=len(s)
    if field.startswith("s1020"):
        p=pq.read_table(f"work/ucd/{field}/master.parquet",columns=["rid","f_f062","e_f062","f_f158","e_f158","ext_f158","snmax_f158"]).to_pandas()
        p=p.drop_duplicates("rid").set_index("rid")
        idx=s.rid.values
        def g(col): return s.rid.map(p[col]).values.astype(float) if col in p.columns else np.full(len(s),np.nan)
        f062,e062,f158,e158,ext158,sn158=g("f_f062"),g("e_f062"),g("f_f158"),g("e_f158"),g("ext_f158"),g("snmax_f158")
        m158=abmag(f158); croman=abmag(f062)-m158; kind="c062_158"
        nnd=s.nn.values.astype(float) if "nn" in s else np.full(len(s),np.nan)
    elif field=="1083_orion":
        p=pq.read_table("work/irvar/master/orion_master.parquet",columns=["cid","ra","dec","f_f062","e_f062","f_f158","e_f158","ext_f158"]).to_pandas()
        print("orion parent rows",len(p),"computing NN on full master...",flush=True)
        nn_all=nn_arcsec(p.ra.values,p.dec.values)
        p=p.assign(nn_d=nn_all).drop_duplicates("cid").set_index("cid"); del nn_all
        def g(col): return s.rid.map(p[col]).values.astype(float) if col in p.columns else np.full(len(s),np.nan)
        f062,e062,f158,e158,ext158=g("f_f062"),g("e_f062"),g("f_f158"),g("e_f158"),g("ext_f158")
        with np.errstate(invalid="ignore",divide="ignore"): sn158=f158/e158
        m158=abmag(f158); croman=abmag(f062)-m158; kind="c062_158"; nnd=g("nn_d")
    elif field=="1083_303":
        p=pq.read_table(f"{SRC}/master303.parquet",columns=["rid","ra","dec","f_f106","e_f106","f_f158","e_f158","ext_f158","snmax_f158"]).to_pandas()
        print("303 parent rows",len(p),"computing NN...",flush=True)
        nn_all=nn_arcsec(p.ra.values,p.dec.values)
        p=p.assign(nn_d=nn_all).drop_duplicates("rid").set_index("rid"); del nn_all
        def g(col): return s.rid.map(p[col]).values.astype(float) if col in p.columns else np.full(len(s),np.nan)
        f106,e106,f158,e158,ext158,sn158=g("f_f106"),g("e_f106"),g("f_f158"),g("e_f158"),g("ext_f158"),g("snmax_f158")
        m158=abmag(f158); croman=abmag(f106)-m158; kind="c106_158"; nnd=g("nn_d")
    else:
        raise ValueError(field)
    d=pd.DataFrame(dict(field=field,prog=prog,rid=s.rid.values,ra=s.ra.values,dec=s.dec.values,
        mjd=s.mjd.values,ndet=s.ndet.values,snmax=s.snmax.values,best_filt=s.best_filt.values,
        best_ab=s.best_ab.values,ext_best=s.ext_best.values,nn_d=nnd,m_f158=m158,sn_f158=sn158,
        ext_f158=ext158,c_roman=croman,colour_kind=kind,epoch_year=epoch_year,
        epoch_mjd_median=float(mr.mjd_median)))
    q=(np.isfinite(d.m_f158)&(d.m_f158>=15.0)&(d.m_f158<=22.0)&np.isfinite(d.sn_f158)&(d.sn_f158>=20.0)
       &np.isfinite(d.ext_f158)&(d.ext_f158<0.2)&np.isfinite(d.nn_d)&(d.nn_d>=2.0))
    sub=d[q].reset_index(drop=True)
    counts[field]=dict(parent_quality=int(n0),sample=int(len(sub)))
    print(field,"quality",n0,"sample",len(sub),f"epoch_yr {epoch_year:.3f} colour_finite_in_sample {int(np.isfinite(sub.c_roman).sum())}",flush=True)
    frames.append(sub)
S=pd.concat(frames,ignore_index=True)
S.to_parquet(OUT/"roman_bright_ecliptic.parquet",index=False)
json.dump(counts,open(OUT/"sample_counts.json","w"),indent=1)
print("TOTAL sample",len(S),"fields",S.field.nunique(),flush=True)
print(S.groupby("prog").size().to_string(),flush=True)
print("done")
