import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, sys, time
import requests, pandas as pd, numpy as np, pyarrow.parquet as pq
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from astropy.time import Time

sys.path.insert(0, "code/muse_gaiadr4ecliptic")
from common import tan_xy

OUT="work/muse_gaiadr4ecliptic"
SLIM=f"{OUT}/cat303_slim"; os.makedirs(SLIM, exist_ok=True)
UA={"User-Agent":"sky-gaiadr4ecliptic-cat303/1.0"}
B="https://stpubdata.s3.amazonaws.com/"
COLS=["ra_psf","dec_psf","ra_centroid","dec_centroid","x_psf","y_psf","psf_flux","psf_flux_err","aper04_flux","aper04_flux_err","aper08_flux","sharpness","fwhm","is_extended","nn_distance","image_flags","psf_flags","det_significance"]

tz=pd.read_csv("work/trapezium/l2_index_1083.csv")
tz=tz[tz.ra_ref>200].copy()
tz["exp"]=tz.file.str.rsplit("_wfi",n=1).str[0]
exps=tz.drop_duplicates("exp")[["exp","filt","start"]].sort_values("start").reset_index(drop=True)
chosen=[]
for filt, g in exps.groupby("filt"):
    g=g.sort_values("start").reset_index(drop=True)
    idx=sorted({0, len(g)//3, (2*len(g))//3, len(g)-1})
    for i in idx:
        chosen.append(g.iloc[i])
    print(filt, len(g), [g.iloc[i].exp for i in idx], flush=True)
chosen=pd.DataFrame(chosen).sort_values("start").reset_index(drop=True)
chosen.to_csv(f"{OUT}/exposures303_chosen.csv", index=False)
print("chosen exposures", len(chosen), flush=True)

exp_mjd={}
for _,r in chosen.iterrows():
    exp_mjd[r.exp]=Time(r.start).mjd

rows=[]
for _,r in chosen.iterrows():
    sub=tz[tz.exp==r.exp]
    for _,drow in sub.iterrows():
        fname=drow.file  # e.g. r0108301..._wfi01_f146
        key=f"roman/public/1083/L4/{fname}_cat.parquet"
        slim=f"{SLIM}/{fname}.parquet"
        if os.path.exists(slim):
            d=pq.read_table(slim).to_pandas()
        else:
            tmp=f"{OUT}/tmp303_raw.parquet"
            for attempt in range(3):
                try:
                    resp=requests.get(B+key, headers=UA, timeout=300)
                    if resp.status_code==200:
                        open(tmp,"wb").write(resp.content); break
                    print("HTTP", resp.status_code, key, flush=True)
                except Exception as e:
                    print("FAIL", e, key, flush=True)
                time.sleep(5)
            else:
                print("SKIP FAILED", key, flush=True); continue
            pf=pq.ParquetFile(tmp)
            have=[c for c in COLS if c in pf.schema_arrow.names]
            d=pq.read_table(tmp, columns=have).to_pandas()
            os.remove(tmp)
            for c in COLS:
                if c not in d: d[c]=np.nan
            d.to_parquet(slim, index=False)
        d=d[np.isfinite(d.ra_psf)&np.isfinite(d.dec_psf)&np.isfinite(d.psf_flux)&(d.psf_flux_err>0)].copy()
        # fall back to centroid where psf position missing (already filtered psf; keep psf only)
        d["sect_file"]=fname; d["exp"]=r.exp; d["filt"]=r.filt
        d["det"]=int(fname.split("_wfi")[1][:2]); d["mjd"]=exp_mjd[r.exp]
        d["sn"]=d.psf_flux/d.psf_flux_err
        rows.append(d[COLS+["sect_file","exp","filt","det","mjd","sn"]])
    print("done", r.exp, r.filt, flush=True)

D=pd.concat(rows, ignore_index=True)
print("detections", len(D), flush=True)
ra0=float(np.median(D.ra_psf)); dec0=float(np.median(D.dec_psf))
xi,eta=tan_xy(D.ra_psf.values, D.dec_psf.values, ra0, dec0)
D["xi"]=xi; D["eta"]=eta
# FoF in slabs (0.3 arcsec)
R=0.3; width=400.0
order=np.argsort(xi); xs=xi[order]; I=[]; J=[]; lo=xs[0]
while lo<xs[-1]:
    a=np.searchsorted(xs, lo-R); b=np.searchsorted(xs, lo+width)
    idx=order[a:b]
    if len(idx)>1:
        pr=cKDTree(np.c_[xi[idx],eta[idx]]).query_pairs(R, output_type="ndarray")
        I.append(idx[pr[:,0]]); J.append(idx[pr[:,1]])
    lo+=width
I=np.concatenate(I); J=np.concatenate(J)
nobj, lab=connected_components(coo_matrix((np.ones(len(I),np.int8),(I,J)), shape=(len(D),len(D))), directed=False)
D["rid"]=lab.astype(np.int64)
print("objects", nobj, flush=True)
# master
M=pd.DataFrame({"rid":np.arange(nobj)})
M["ra"]=pd.Series(D.ra_psf.values).groupby(lab).mean().reindex(np.arange(nobj)).values
M["dec"]=pd.Series(D.dec_psf.values).groupby(lab).mean().reindex(np.arange(nobj)).values
M["ndet"]=np.bincount(lab, minlength=nobj)
M["nfilt"]=pd.Series(D.filt.values).groupby(lab).nunique().reindex(np.arange(nobj)).values
M["mjd"]=pd.Series(D.mjd.values).groupby(lab).mean().reindex(np.arange(nobj)).values
for f in sorted(D.filt.unique()):
    m=(D.filt.values==f)
    iv=np.where(m, 1.0/D.psf_flux_err.values**2, 0.0)
    s=np.bincount(lab, weights=iv, minlength=nobj)
    with np.errstate(invalid="ignore", divide="ignore"):
        fl=np.bincount(lab, weights=iv*D.psf_flux.values, minlength=nobj)/s
    M[f"f_{f}"]=fl; M[f"e_{f}"]=1/np.sqrt(s)
    M[f"n_{f}"]=np.bincount(lab[m], minlength=nobj)
    flmin=pd.Series(D.psf_flux.values[m]).groupby(lab[m]).min().reindex(np.arange(nobj)).values
    flmax=pd.Series(D.psf_flux.values[m]).groupby(lab[m]).max().reindex(np.arange(nobj)).values
    M[f"fmin_{f}"]=flmin; M[f"fmax_{f}"]=flmax
    M[f"snmax_{f}"]=pd.Series(D.sn.values[m]).groupby(lab[m]).max().reindex(np.arange(nobj)).values
    M[f"ext_{f}"]=pd.Series(D.is_extended.values[m].astype(float)).groupby(lab[m]).mean().reindex(np.arange(nobj)).values
M.to_parquet(f"{OUT}/master303.parquet", index=False)
D[["rid","exp","filt","det","mjd","ra_psf","dec_psf","xi","eta","x_psf","y_psf","psf_flux","psf_flux_err","sn","sharpness","is_extended"]].to_parquet(f"{OUT}/det303.parquet", index=False)
chosen2=chosen.copy(); chosen2["mjd"]=chosen2.exp.map(exp_mjd)
chosen2.to_csv(f"{OUT}/exposures303_chosen.csv", index=False)
print("BUILD303 DONE objects", len(M), flush=True)
