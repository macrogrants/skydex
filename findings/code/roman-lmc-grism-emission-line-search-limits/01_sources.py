import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Build sources.parquet from F146 L4 cats of r0102805006001001001_0001 (same pointing as 1028 grism).
# Downloads 18 det cats (~7MB each), keeps ra_psf/dec_psf/psf_flux/is_extended/fluxfrac_radius_50/psf_flags.
import requests, numpy as np, pandas as pd, io, pyarrow.parquet as pq
B="https://stpubdata.s3.amazonaws.com/roman/public/1028/L4/"
S=requests.Session(); S.headers["User-Agent"]="astro-catalog-client/1.0"
exp="r0102805006001001001_0001"
parts=[]
for det in range(1,19):
    fn="%s_wfi%02d_f146_cat.parquet"%(exp,det)
    local="work/muse_grism_lmc/cat_f146/%s"%fn
    if not os.path.exists(local):
        r=S.get(B+fn,timeout=300); r.raise_for_status(); open(local,"wb").write(r.content)
    c=pq.read_table(local,columns=["ra_psf","dec_psf","psf_flux","is_extended","fluxfrac_radius_50","psf_flags","x_psf","y_psf"]).to_pandas()
    c["det"]=det; parts.append(c); print(fn,len(c),flush=True)
D=pd.concat(parts,ignore_index=True)
D=D[np.isfinite(D.ra_psf)&np.isfinite(D.dec_psf)].reset_index(drop=True)
mag=lambda f: 31.4-2.5*np.log10(np.where(f>0,f,np.nan))
out=pd.DataFrame(dict(ra=D.ra_psf.values,dec=D.dec_psf.values,m_f106=np.nan,m_f129=np.nan,m_f184=np.nan,
    m_f146=mag(D.psf_flux.values),is_extended=D.is_extended.values,r50_f158=D.fluxfrac_radius_50.values,
    psf_flags=D.psf_flags.values,det=D.det.values,x_psf=D.x_psf.values,y_psf=D.y_psf.values))
out["m_f158"]=out.m_f146
out["star"]=(~out.is_extended)&(out.m_f146>16.5)&(out.m_f146<20.5)&(out.psf_flags.fillna(1).values==0)
out=out[out.m_f146<24.5].reset_index(drop=True)
out.to_parquet("work/muse_grism_lmc/spec/sources.parquet",index=False)
print("sources",len(out),"stars",int(out.star.sum()))
print(out.groupby("det").size().to_string())
# delete downloaded cats (retained budget); sources.parquet is the product
import glob
for f in glob.glob("work/muse_grism_lmc/cat_f146/*.parquet"): os.remove(f)
print("cats deleted")
