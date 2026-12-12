import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# Bright-sample morphology diagnostic ONLY (S/N>=20 or m<23.5): stellar locus vs extended.
# Outputs fractions/quantiles by S/N and mag bins; this is calibration, not faint counts.
rows=[]
for prog in ["1049","1062","1084"]:
    try: d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet")
    except Exception as e: print(prog,"missing",e); continue
    d=d[np.isfinite(d.m158)&np.isfinite(d.sn158)]
    for lo,hi,label in [(15,20,"15-20"),(20,22,"20-22"),(22,23.5,"22-23.5"),(23.5,25,"23.5-25"),(25,26,"25-26"),(26,28,"26-28")]:
        s=d[(d.m158>=lo)&(d.m158<hi)&(d.sn158>=5)]
        if len(s)<20: continue
        ext=s[s.ext158>=0.5]; star=s[s.ext158<0.5]
        def q(x,c): return float(np.nanpercentile(x,c)) if len(x) else np.nan
        rows.append(dict(prog=prog,bin=label,n=len(s),frac_ext=float((s.ext158>=0.5).mean()),
            star_n=len(star), star_fwhm_med=q(star.fwhm158,50), star_fwhm_p90=q(star.fwhm158,90),
            star_r50_med=q(star.r50158,50), star_r50_p90=q(star.r50158,90),
            star_sharp_med=q(star.sharp158,50), star_kp_med=q(star.kron_psf_ratio,50), star_kp_p90=q(star.kron_psf_ratio,90),
            gal_n=len(ext), gal_fwhm_med=q(ext.fwhm158,50), gal_fwhm_p10=q(ext.fwhm158,10),
            gal_r50_med=q(ext.r50158,50), gal_r50_p10=q(ext.r50158,10),
            gal_sharp_med=q(ext.sharp158,50), gal_kp_med=q(ext.kron_psf_ratio,50), gal_kp_p10=q(ext.kron_psf_ratio,10),
            all_fwhm_med=q(s.fwhm158,50), all_r50_med=q(s.r50158,50)))
        print(prog,label,len(s),flush=True)
    # scatter of fwhm / log r50 for presumed stars (ext<0.5) vs S/N, bright
    st=d[(d.ext158<0.5)&(d.sn158>=10)&(d.m158>17)&(d.m158<26)]
    for lo,hi in [(10,20),(20,40),(40,80),(80,200),(200,1e9)]:
        ss=st[(st.sn158>=lo)&(st.sn158<hi)]
        if len(ss)<50: continue
        rows.append(dict(prog=prog,bin=f"starSN{lo}-{hi if hi<1e8 else int(hi)}",n=len(ss),
            frac_ext=np.nan, star_n=len(ss), star_fwhm_med=float(np.nanmedian(ss.fwhm158)),
            star_fwhm_p90=float(np.nanpercentile(ss.fwhm158,90)), star_r50_med=float(np.nanmedian(ss.r50158)),
            star_r50_p90=float(np.nanpercentile(ss.r50158,90)), star_sharp_med=float(np.nanmedian(ss.sharp158)),
            star_kp_med=float(np.nanmedian(ss.kron_psf_ratio)), star_kp_p90=float(np.nanpercentile(ss.kron_psf_ratio,90)),
            gal_n=0,gal_fwhm_med=np.nan,gal_fwhm_p10=np.nan,gal_r50_med=np.nan,gal_r50_p10=np.nan,gal_sharp_med=np.nan,gal_kp_med=np.nan,gal_kp_p10=np.nan,
            all_fwhm_med=np.nan,all_r50_med=np.nan))
out=pd.DataFrame(rows); out.to_csv("work/muse_faintcounts/results/bright_morph_diag.csv",index=False)
print(out.to_string(index=False),flush=True)
