import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# Colour-binned star counts (indicative corrected, RULES v1) + raw
# multi-filter star counts (no correction outside primary band).
TH=json.load(open("work/muse_starcounts/thresholds.json"))
AREAS={"1049":0.7938,"1062":0.7301,"1084":2.0688}
COLFILT={"1049":"062","1062":"062","1084":"106"}
counts=pd.read_csv("work/muse_starcounts/results/counts_f158.csv",dtype={"prog":str})
edges=np.arange(17.5,27.01,0.5); cbins=[(-np.inf,0.0,"<0"),(0.0,0.5,"0-0.5"),(0.5,1.0,"0.5-1"),(1.0,1.5,"1-1.5"),(1.5,np.inf,">=1.5")]
def ab(f): return np.where(np.asarray(f)>0,31.4-2.5*np.log10(np.where(np.asarray(f)>0,f,np.nan)),np.nan)
rows=[]; mrows=[]; msum=[]
FILTS=["062","087","106","129","158","184"]
def area_for(prog,suf):
    if prog=="1049":
        if suf=="158": return 0.7938,"faintcounts 08_area"
        try:
            a=pd.read_csv(f"work/muse_faintcounts/results/area_1049_f{suf}.csv"); v=float(a.area_deg2.iloc[0])
            return (v,"08b recomputed") if v>0 else (0.0,"08b recomputed (zero: filter absent)")
        except Exception: return np.nan,"missing"
    a=pd.read_csv(f"work/highz/sel/area_{prog}.csv"); r=a[a.item.str.lower()==f"f{suf}"]
    return (float(r.area_deg2.iloc[0]),"highz table") if len(r) else (np.nan,"absent in highz table")
for prog in ["1049","1062","1084"]:
    d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet")
    A=AREAS[prog]; cf=COLFILT[prog]
    qmask=np.isfinite(d.m158.values)&(d.sn158.values>=5)&(d.m158.values>=17)&(d.m158.values<=27.5)&(d.pf158.values==0)
    star=qmask&(d.r50158.values<TH["r50_max"])&(d.fwhm158.values<TH["fwhm_max"])
    # colour
    kf=d[f"kron{cf}"].values; ke=d[f"kron{cf}_e"].values
    m_other=ab(kf); sn_other=np.where(np.isfinite(ke)&(ke>0),kf/np.where(ke>0,ke,np.nan),np.nan)
    col=m_other-d.m158.values; colok=np.isfinite(col)&(sn_other>=3)
    for lo,hi in zip(edges[:-1],edges[1:]):
        c=0.5*(lo+hi); inbin=star&(d.m158.values>=lo)&(d.m158.values<hi)
        crow=counts[(counts.prog==prog)&(np.isclose(counts.mag_c,c))]
        corr_factor=np.nan
        if len(crow) and crow.n_star_raw.iloc[0]>0 and np.isfinite(crow.N_star_true.iloc[0]):
            corr_factor=float(crow.N_star_true.iloc[0]/crow.n_star_raw.iloc[0])
        for clo,chi,lab in cbins:
            m=inbin&colok&(col>=clo)&(col<chi); n=int(m.sum())
            rows.append(dict(prog=prog,band="F158",colour_filt=f"F{cf}",mag_lo=float(lo),mag_hi=float(hi),mag_c=c,colour_bin=lab,
                n_star_raw=n,dens_raw_perdeg2_permag=n/(A*0.5),corr_factor_magbin=corr_factor,
                dens_indicative_corr=(n*corr_factor/(A*0.5) if np.isfinite(corr_factor) else np.nan)))
        nall=int(inbin.sum()); ncol=int((inbin&colok).sum())
        rows.append(dict(prog=prog,band="F158",colour_filt=f"F{cf}",mag_lo=float(lo),mag_hi=float(hi),mag_c=c,colour_bin="no_colour",
            n_star_raw=nall-ncol,dens_raw_perdeg2_permag=(nall-ncol)/(A*0.5),corr_factor_magbin=corr_factor,
            dens_indicative_corr=((nall-ncol)*corr_factor/(A*0.5) if np.isfinite(corr_factor) else np.nan)))
    # multi-filter raw star counts
    for suf in FILTS:
        kc=f"kron{suf}"; ke2=f"kron{suf}_e"
        if kc not in d.columns or d[kc].notna().sum()==0:
            msum.append(dict(prog=prog,filt=f"f{suf}",present=False,n_finite=0,area_deg2=np.nan,area_src="absent")); continue
        fl=d[kc].values.astype(float); fe=d[ke2].values.astype(float)
        mag=ab(fl); sn=np.where(np.isfinite(fe)&(fe>0),fl/np.where(fe>0,fe,np.nan),np.nan)
        ok=np.isfinite(mag)&(sn>=5)&(mag>=17)&(mag<=27.5)&(d.pf158.values==0)
        st=ok&(d[f"r50{suf}"].values<TH["r50_max"])&(d[f"fwhm{suf}"].values<TH["fwhm_max"])
        Af,src=area_for(prog,suf)
        msum.append(dict(prog=prog,filt=f"f{suf}",present=True,n_finite=int(np.isfinite(mag).sum()),n_quality=int(ok.sum()),n_star_allbins=int(st.sum()),area_deg2=Af,area_src=src))
        for lo,hi in zip(edges[:-1],edges[1:]):
            n=int((st&(mag>=lo)&(mag<hi)).sum())
            mrows.append(dict(prog=prog,filt=f"f{suf}",mag_lo=float(lo),mag_hi=float(hi),mag_c=0.5*(lo+hi),area_deg2=Af,area_src=src,
                n_star_raw=n,dens_raw_perdeg2_permag=(n/(Af*0.5) if np.isfinite(Af) and Af>0 else np.nan)))
        print(prog,suf,"star allbins",int(st.sum()),"area",Af,src,flush=True)
    del d
pd.DataFrame(rows).to_csv("work/muse_starcounts/results/counts_colour.csv",index=False)
pd.DataFrame(mrows).to_csv("work/muse_starcounts/results/counts_multifilter_raw.csv",index=False)
pd.DataFrame(msum).to_csv("work/muse_starcounts/results/multifilter_summary.csv",index=False)
print(pd.DataFrame(msum).to_string(index=False),flush=True)
