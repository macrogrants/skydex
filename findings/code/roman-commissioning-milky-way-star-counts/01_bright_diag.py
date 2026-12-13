import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# Bright-only calibration (RULES.md Amendment A1 source). NO star counts
# over the full magnitude range are computed here.
# F158 fields: verify the frozen r50/fwhm thresholds separate the bright
# ext158<0.5 vs ext158>=0.5 loci (same calibration reuse as muse_faintcounts
# A1, recomputed here on the read-only dedup catalogues).
# 1087: subsample every 10th exposure (sorted), bright rows only, to set
# THR_1087 (midpoint of bright ext=False/True median fwhm_px) and
# k1087 (fwhm scatter sigma = k/SN for bright ext=False rows).
rows=[]
for prog in ["1049","1062","1084"]:
    d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet",
                      columns=["m158","sn158","ext158","r50158","fwhm158","kron_psf_ratio","pf158"])
    s=d[np.isfinite(d.m158)&(d.sn158>=20)&(d.sn158<120)&(d.m158>=17)&(d.m158<=23.5)&(d.pf158==0)]
    for lab,sub in [("ext_lt05",s[s.ext158<0.5]),("ext_ge05",s[s.ext158>=0.5])]:
        rows.append(dict(prog=prog,bright=lab,n=len(sub),
            fwhm_med=float(np.nanmedian(sub.fwhm158)),fwhm_p10=float(np.nanpercentile(sub.fwhm158,10)),
            fwhm_p90=float(np.nanpercentile(sub.fwhm158,90)),
            r50_med=float(np.nanmedian(sub.r50158)),r50_p10=float(np.nanpercentile(sub.r50158,10)),
            r50_p90=float(np.nanpercentile(sub.r50158,90)),
            kp_med=float(np.nanmedian(sub.kron_psf_ratio))))
        print(prog,lab,len(sub),flush=True)
    # fraction of bright point/ext samples passing the frozen star cut
    rows.append(dict(prog=prog,bright="starcut_pass_frac_extlt05",n=int((s.ext158<0.5).sum()),
        fwhm_med=float(((s.r50158<0.15)&(s.fwhm158<0.22))[s.ext158<0.5].mean()),fwhm_p10=np.nan,fwhm_p90=np.nan,
        r50_med=np.nan,r50_p10=np.nan,r50_p90=np.nan,kp_med=np.nan))
    rows.append(dict(prog=prog,bright="starcut_pass_frac_extge05",n=int((s.ext158>=0.5).sum()),
        fwhm_med=float(((s.r50158<0.15)&(s.fwhm158<0.22))[s.ext158>=0.5].mean()),fwhm_p10=np.nan,fwhm_p90=np.nan,
        r50_med=np.nan,r50_p10=np.nan,r50_p90=np.nan,kp_med=np.nan))
    del d,s
pd.DataFrame(rows).to_csv("work/muse_starcounts/results/bright_diag_f158.csv",index=False)
print(pd.DataFrame(rows).to_string(index=False),flush=True)

# --- 1087 bright-only subsample ---
files=sorted(glob.glob("work/pm/kepler1087/roman/*_f146.parquet"))[::10]
print("1087 subsample exposures",len(files),flush=True)
cols=["ra_psf","dec_psf","fwhm","sharpness","psf_flux","psf_flux_err","kron_flux","is_extended","psf_flags","det"]
chunks=[]
for f in files:
    try: d=pd.read_parquet(f,columns=cols)
    except Exception as e: print("skip",f,e); continue
    d=d[np.isfinite(d.psf_flux)&np.isfinite(d.psf_flux_err)&(d.psf_flux_err>0)&np.isfinite(d.ra_psf)]
    d["m146"]=31.4-2.5*np.log10(np.where(d.psf_flux.values>0,d.psf_flux.values,np.nan))
    d["sn"]=d.psf_flux.values/d.psf_flux_err.values
    d=d[(d.sn>=10)&(d.m146>=17)&(d.m146<=26)&(d.psf_flags==0)&np.isfinite(d.fwhm)]
    chunks.append(d[["m146","sn","fwhm","is_extended","sharpness"]])
B=pd.concat(chunks,ignore_index=True)
print("1087 bright pool rows",len(B),flush=True)
bright=B[(B.sn>=20)&(B.sn<120)&(B.m146>=20)&(B.m146<=23.5)]
out=[]
for lab,sub in [("ext_False",bright[~bright.is_extended.astype(bool)]),("ext_True",bright[bright.is_extended.astype(bool)])]:
    out.append(dict(sample=lab,n=len(sub),fwhm_med=float(np.median(sub.fwhm)),fwhm_p10=float(np.percentile(sub.fwhm,10)),
                    fwhm_p25=float(np.percentile(sub.fwhm,25)),fwhm_p75=float(np.percentile(sub.fwhm,75)),
                    fwhm_p90=float(np.percentile(sub.fwhm,90)),sharp_med=float(np.nanmedian(sub.sharpness))))
medF=float(np.median(bright[~bright.is_extended.astype(bool)].fwhm)); medT=float(np.median(bright[bright.is_extended.astype(bool)].fwhm))
thr=0.5*(medF+medT)
# fwhm scatter vs SN for ext=False (presumed stars), SN bins
st=B[~B.is_extended.astype(bool)]
ks=[]
for lo,hi in [(10,20),(20,40),(40,80),(80,200),(200,100000)]:
    ss=st[(st.sn>=lo)&(st.sn<hi)]
    if len(ss)<100: continue
    mad=float(1.4826*np.median(np.abs(ss.fwhm.values-np.median(ss.fwhm.values))))
    sng=float(np.sqrt(lo*hi)) if hi<100000 else float(np.median(ss.sn.values))
    out.append(dict(sample=f"starSN{lo}-{hi}",n=len(ss),fwhm_med=float(np.median(ss.fwhm)),fwhm_p10=mad,
                    fwhm_p25=np.nan,fwhm_p75=np.nan,fwhm_p90=np.nan,sharp_med=np.nan))
    ks.append(mad*sng); print("SNbin",lo,hi,len(ss),"mad",round(mad,4),"k",round(mad*sng,2),flush=True)
k1087=float(np.median(ks)) if ks else np.nan
# agreement of candidate THR with is_extended on bright sample
bf=bright[~bright.is_extended.astype(bool)]; bt=bright[bright.is_extended.astype(bool)]
agree=float(min(np.mean(bf.fwhm.values<thr),np.mean(bt.fwhm.values>=thr)))
out.append(dict(sample="THR_candidate_half_medians",n=len(bright),fwhm_med=thr,fwhm_p10=agree,fwhm_p25=np.nan,fwhm_p75=np.nan,fwhm_p90=np.nan,sharp_med=np.nan))
pd.DataFrame(out).to_csv("work/muse_starcounts/results/bright_diag_1087.csv",index=False)
print(pd.DataFrame(out).to_string(index=False),flush=True)
print("THR_1087",thr,"k1087",k1087,"min bright agreement",agree,flush=True)
json.dump(dict(thr1087_px=thr,k1087=k1087,seed=20261212,
               note="Frozen Rule A1 definition: thr = midpoint of bright (SN20-120, m146 20-23.5) ext=False/True median fwhm_px on every-10th-exposure subsample; k1087 = median over SN bins of MAD(fwhm)*SN_geo for ext=False rows."),
          open("work/muse_starcounts/thresholds1087.json","w"),indent=1)
