import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd, pyarrow.parquet as pq, json
specs=[
 ("1049","work/pm/cosmos/roman_det.parquet","work/pm/cosmos/exposures.csv"),
 ("1062","work/ucd/edfs1062/det.parquet","work/ucd/edfs1062/exposures.csv"),
 ("1084","work/ucd/p1084_p00/det.parquet","work/ucd/p1084_p00/exposures.csv"),
]
out=[]
for prog,path,exppath in specs:
    pf=pq.ParquetFile(path)
    out.append(f"== {prog} {path} rows={pf.metadata.num_rows} cols={pf.schema_arrow.names}")
    ex=pd.read_csv(exppath)
    out.append(f"exposures n={len(ex)} cols={list(ex.columns)} epochs={sorted(ex.epoch.unique().tolist())} filts={sorted(ex.filt.unique().tolist()) if "filt" in ex else "?"}")
    if "mjd" in ex:
        g=ex.groupby(["epoch","filt"]).agg(n=("ie","size"),mjd_min=("mjd","min"),mjd_max=("mjd","max"),ie_min=("ie","min"),ie_max=("ie","max")).reset_index()
        g["span_h"]=(g.mjd_max-g.mjd_min)*24
        out.append(g.to_string(index=False))
    # counts only: read id_cols
    cols=[c for c in ["lab","ie","det","filt","epoch","is_extended","psf_flags","image_flags","edge","sn","mag","psf_flux","psf_flux_err"] if c in pf.schema_arrow.names]
    t=pq.read_table(path,columns=cols).to_pandas()
    out.append(f"det rows={len(t)} labs={t.lab.nunique()} ie={t.ie.nunique()} epochs={sorted(t.epoch.unique().tolist())} filts={sorted(t.filt.unique().tolist())} dets={sorted(t.det.unique().tolist())[:20]}")
    if "psf_flux" in t:
        f=pd.to_numeric(t.psf_flux,errors="coerce"); e=pd.to_numeric(t.psf_flux_err,errors="coerce")
        sn=f/e
        out.append(f"psf_flux finite={np.isfinite(f).mean():.3f} sn>=20 frac={((sn>=20)&np.isfinite(sn)).mean():.3f} sn>=50 frac={((sn>=50)&np.isfinite(sn)).mean():.3f}")
        mag=np.where(f>0,31.4-2.5*np.log10(np.where(f>0,f,np.nan)),np.nan)
        out.append(f"mag17-22 frac_of_pos={((mag>=17)&(mag<=22)).mean()/max((f>0).mean(),1e-9):.3f} mag<17 frac_of_pos={((mag>=17)&(mag<=22)).mean():.3f}")
    if "mag" in t:
        m=pd.to_numeric(t.mag,errors="coerce")
        out.append(f"mag finite={m.notna().mean():.3f} 17-22={((m>=17)&(m<=22)).mean():.3f} <17={(m<17).mean():.3f}")
    # group size distribution (lab,epoch,filt,det) counts only
    gs=t.groupby(["epoch","filt","det","lab"],observed=True).size()
    out.append("group_size quantiles="+str({str(q):int(gs.quantile(q)) for q in [0.5,0.9,0.99]}))
    out.append("group_size value_counts_top="+str(gs.value_counts().head(8).to_dict()))
    del t
open("work/muse_zpdrift/audit.txt","w").write("\n".join(out)+"\n")
print("\n".join(out))
