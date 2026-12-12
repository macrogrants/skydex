import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, io, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests, pyarrow.parquet as pq
B="https://stpubdata.s3.amazonaws.com/"; UA={"User-Agent":"sky-gaiaorphans/1.0"}
T=pd.read_csv("work/muse_gaiaorphans/top_subset.csv")
if "prog" not in T: T["prog"]=T["prog_x"] if "prog_x" in T else T.get("prog_y")
T["prog"]=pd.to_numeric(T["prog"],errors="coerce").astype("Int64").astype(str)
T=T[(T.prog.isin(["1049","1062"]))&(T.tri_class.isin(["transient-like-single-visit","artefact-spike-single-exposure"]))]
print("latent targets",len(T),flush=True)
cache={}
def cat(prog,exp,det,filt):
    k=(prog,exp,det,filt)
    if k in cache: return cache[k]
    url=B+f"roman/public/{prog}/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
    r=requests.get(url,headers=UA,timeout=300); r.raise_for_status()
    c=pq.read_table(io.BytesIO(r.content)).to_pandas()
    c=c[c.det==det] if "det" in c else c
    cache[k]=c; return c

rows=[]
for prog,detf,expf in [("1049","work/pm/cosmos/roman_det.parquet","work/pm/cosmos/exposures.csv"),
                       ("1062","work/pm/edfs1062/roman_det.parquet","work/pm/edfs1062/exposures.csv")]:
    ids=sorted(T[T.prog.astype(str)==prog].rid.astype(int).tolist())
    if not ids: continue
    E=pd.read_csv(expf).sort_values("mjd").reset_index(drop=True)
    E["k"]=np.arange(len(E))
    # map ie -> row position in time-sorted E, and exp name stripped of _<filt> suffix
    D=pd.read_parquet(detf,columns=["lab","ie","det","filt","epoch","x_psf","y_psf"])
    D=D[D.lab.isin(ids)]
    ie2k={int(r.ie):int(r.k) for r in E.itertuples()}
    ie2exp={int(r.ie):(r.exp.rsplit("_",1)[0],r.filt,r.mjd) for r in E.itertuples()}
    for r in D.itertuples():
        expname,filt,mjd=ie2exp[int(r.ie)]; k=ie2k[int(r.ie)]
        for back in (1,2):
            if k-back<0: continue
            p=E.iloc[k-back]; pexp=str(p.exp).rsplit("_",1)[0]
            dt=(mjd-p.mjd)*1440
            if dt>120: continue
            try:
                c=cat(prog,pexp,int(r.det),str(p.filt).lower())
                xc="x_psf" if "x_psf" in c else "x_centroid"; yc="y_psf" if "y_psf" in c else "y_centroid"
                fl="kron_flux" if "kron_flux" in c else "psf_flux"
                d=np.hypot(c[xc].values-r.x_psf,c[yc].values-r.y_psf)
                n=c[d<6]; bf=c[d<40]
                rows.append(dict(prog=prog,rid=int(r.lab),exp=expname,filt=filt,det=int(r.det),back=back,prev=pexp,prev_filt=str(p.filt),min_before=round(float(dt),1),
                    n6=int(len(n)),bright6_ab=round(float(31.4-2.5*np.log10(max(n[fl].max(),1e-3))),2) if len(n) else np.nan,
                    bright40_ab=round(float(31.4-2.5*np.log10(max(bf[fl].max(),1e-3))),2) if len(bf) else np.nan,status="ok"))
            except Exception as e:
                rows.append(dict(prog=prog,rid=int(r.lab),exp=expname,filt=filt,det=int(r.det),back=back,prev=pexp,status="FAILED "+repr(e)[:80]))
O=pd.DataFrame(rows); O.to_csv("work/muse_gaiaorphans/latent_top.csv",index=False)
summ=[]
for (prog,rid),g in O.groupby(["prog","rid"]):
    ok=g[g.status=="ok"]
    summ.append(dict(prog=prog,rid=rid,npairs=len(g),nfailed=int((g.status!="ok").sum()),
        hits6=int((ok.n6>0).sum()),brightest6_ab=ok.bright6_ab.min() if len(ok) else np.nan,
        verdict="LATENT-SUSPECT" if (ok.bright6_ab<18).any() else "pass"))
S=pd.DataFrame(summ); S.to_csv("work/muse_gaiaorphans/latent_summary.csv",index=False)
print(S.to_string(index=False),flush=True)
print("1049/1062 cache cats held:",len(cache))
