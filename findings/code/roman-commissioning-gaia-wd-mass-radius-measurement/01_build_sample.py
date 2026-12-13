import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
# muse_wdmass step 01: deduped Gaia-supported sample from wdseq tables (read-only).
# Frozen in work/muse_wdmass/RULES.md 2026-12-13 14:04 UTC sec.1.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT="work/muse_wdmass/results"; WDS="work/muse_wdseq/results"
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
frames=[]; dup_info=[]
for prog,role in [(1084,"headline"),(1049,"headline"),(1062,"supplementary")]:
    p=pd.read_parquet(f"{WDS}/passers_gaia_{prog}.parquet")
    sup=p[p.gaia_support==True].copy(); sup["prog"]=prog; sup["role"]=role
    print(prog,"tierAB passers",len(p),"supported rows",len(sup),"unique stored gaia ids",sup.gaia_source_id.nunique())
    # dedupe: smallest gaia_sep, then largest sn_f158
    sup=sup.sort_values(["gaia_sep","sn_f158"],ascending=[True,False])
    kept=sup.drop_duplicates(subset=["gaia_source_id"],keep="first").copy()
    dropped=sup[~sup.index.isin(kept.index)]
    for _,r in dropped.iterrows():
        k=kept[kept.gaia_source_id==r.gaia_source_id]
        dup_info.append(dict(prog=prog,ra=r.ra,dec=r.dec,gaia_source_id=r.gaia_source_id,
                             kept_ra=float(k.ra.iloc[0]),kept_dec=float(k.dec.iloc[0]),
                             dropped_m_f158=r.m_f158,kept_m_f158=float(k.m_f158.iloc[0]),
                             dropped_sn_f158=r.sn_f158,kept_sn_f158=float(k.sn_f158.iloc[0]),
                             sep_arcsec=float(np.hypot((r.ra-k.ra.iloc[0])*np.cos(np.radians(r.dec)),r.dec-k.dec.iloc[0])*3600)))
    print("  deduped unique",len(kept),"dropped duplicate rows",len(dropped))
    frames.append(kept)
df=pd.concat(frames,ignore_index=True)
df["plx_snr"]=df.gaia_plx/df.gaia_plxerr
def ptier(s):
    return np.where(s>=10,"T1",np.where(s>=5,"T2",np.where(s>3,"T3","below")))
df["plx_tier"]=ptier(df.plx_snr.values)
print(df.groupby(["prog","plx_tier"]).size())
print("plx_snr range by prog:"); print(df.groupby("prog").plx_snr.describe())
# measurement requirements (RULES sec.1/2)
req=["m_f158","sn_f158","gaia_bp_rp","gaia_plx","gaia_plxerr","gaia_G"]
bad=df[~np.isfinite(df[req]).all(axis=1)]
print("excluded non-finite requirement rows:",len(bad))
if len(bad): print(bad[["prog","ra","dec"]+req].to_string())
df=df[np.isfinite(df[req]).all(axis=1)].copy()
assert (df.gaia_plx>0).all() and (df.gaia_plxerr>0).all()
# Roman colour where available
roman_col=np.full(len(df),np.nan); roman_col_name=[]
for i,r in df.iterrows():
    if r.prog in (1049,1062) and np.isfinite(r.get("m_f062",np.nan)):
        roman_col[df.index.get_loc(i)]=r.m_f062-r.m_f158; roman_col_name.append("F062-F158")
    elif r.prog==1084 and np.isfinite(r.get("m_f106",np.nan)):
        roman_col[df.index.get_loc(i)]=r.m_f106-r.m_f158; roman_col_name.append("F106-F158")
    else: roman_col_name.append("")
df["roman_colour"]=roman_col; df["roman_colour_name"]=roman_col_name
# wdseq pixel status join by position (<2 arcsec to pixel_sample gaia_supported rows; pixel_ table gives status/growth)
pix_stat=[]; pix_growth=[]; pix_kind=[]; pix_lat=[]
for _,r in df.iterrows():
    px=pd.read_csv(f"{WDS}/pixel_{int(r.prog)}.csv")
    px=px[px.sample_kind=="gaia_supported"]
    sep=np.hypot((px.ra.values-r.ra)*np.cos(np.radians(r.dec)),px.dec.values-r.dec)*3600
    j=np.argmin(sep) if len(px) else -1
    if j>=0 and sep[j]<2.0:
        pix_stat.append(str(px.status.values[j])); pix_growth.append(px.growth.values[j]); pix_kind.append("gaia_supported")
        lat=pd.read_csv(f"{WDS}/pixel_latent_{int(r.prog)}.csv")
        m=(np.abs(lat.ra.values-r.ra)<1e-6)&(np.abs(lat.dec.values-r.dec)<1e-6)
        pix_lat.append(float(np.nanmax(lat.latent_frac_of_pixel_f4.values[m])) if m.any() and "latent_frac_of_pixel_f4" in lat else np.nan)
    else:
        pix_stat.append("not_pixel_checked_by_wdseq"); pix_growth.append(np.nan); pix_kind.append(""); pix_lat.append(np.nan)
# latent frac is in pixel_ table itself; prefer that
df["wdseq_pixel_status"]=pix_stat; df["wdseq_pixel_growth"]=pix_growth; df["wdseq_pixel_kind"]=pix_kind
# overwrite latent from pixel_ rows
lat2=[]
for _,r in df.iterrows():
    px=pd.read_csv(f"{WDS}/pixel_{int(r.prog)}.csv"); px=px[px.sample_kind=="gaia_supported"]
    sep=np.hypot((px.ra.values-r.ra)*np.cos(np.radians(r.dec)),px.dec.values-r.dec)*3600
    j=np.argmin(sep) if len(px) else -1
    lat2.append(float(px.latent_frac_of_pixel_f4.values[j]) if (j>=0 and sep[j]<2.0 and "latent_frac_of_pixel_f4" in px) else np.nan)
df["wdseq_latent_frac"]=lat2
cols=["prog","role","ra","dec","tier","plx_tier","gaia_source_id","gaia_sep","gaia_G","gaia_plx","gaia_plxerr","plx_snr",
      "gaia_bp_rp","gaia_MG","m_f158","sn_f158","roman_colour","roman_colour_name","nn_parent_arcsec","wdseq_pixel_status","wdseq_pixel_growth","wdseq_latent_frac"]
for c in ["m_f062","m_f106"]:
    if c in df: cols.append(c)
df=df[cols].copy()
df.to_parquet(f"{OUT}/sample_deduped.parquet",index=False)
pd.DataFrame(dup_info).to_csv(f"{OUT}/duplicate_rows_dropped.csv",index=False)
print(df[["prog","role","ra","dec","plx_tier","gaia_plx","plx_snr","gaia_G","m_f158","sn_f158","gaia_bp_rp","wdseq_pixel_status","wdseq_pixel_growth"]].to_string())
print("TOTAL deduped",len(df)," headline",int((df.role=='headline').sum())," primary T1+T2 headline",int(((df.role=='headline')&(df.plx_tier.isin(['T1','T2']))).sum()))
print("DONE01")
