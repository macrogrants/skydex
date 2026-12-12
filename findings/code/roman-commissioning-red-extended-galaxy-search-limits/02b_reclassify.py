import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Amendment A2 reclassification from recorded pixel metrics (no re-download).
# Resolved = growth AND extent > star median+3sigma. smaj diagnostic only.
# NaN growth (f02<=0) = not detected at catalogue position. Order preserved from 02_pixels.
import shutil, numpy as np, pandas as pd
for prog in ["1062","1084","1049"]:
    src=f"work/muse_redextended/results/pixel_{prog}.csv"
    shutil.copy(src,f"work/muse_redextended/results/pixel_{prog}_v1.csv")
    D=pd.read_csv(src)
    def cls(r):
        if r.pixel_class.startswith("NOT CHECKED"): return r.pixel_class
        if np.isfinite(r.neighbour_min_arcsec) and r.neighbour_min_arcsec<1.0: return "blend"
        if bool(r.spike_align) or bool(r.edge): return "artefact (spike/edge)"
        if not np.isfinite(r.growth): return "not detected at catalogue position in F158 coadd"
        res_g=r.growth>r.star_growth_med+3*r.star_growth_sig
        res_e=r.extent>r.star_extent_med+3*r.star_extent_sig
        if not (res_g and res_e): return "star (unresolved at pixel level)"
        if not (np.isfinite(r.offset_px) and r.offset_px*0.055<0.55): return "artefact (centroid offset)"
        sec_ok=(np.isfinite(r.sec_ratio) and 0.4<=r.sec_ratio<=2.5) or (np.isfinite(r.sec_growth) and r.sec_growth>r.star_growth_med+3*r.star_growth_sig)
        sec_snr_ok=np.isfinite(r.sec_sn10) and r.sec_sn10>(3 if prog=="1049" else 5)
        if not sec_ok or not sec_snr_ok: return "inconsistent second filter"
        if bool(r.single_date): return "single-date - claim withheld (latent)"
        return "red extended candidate (pixel pass)"
    D["pixel_class_A2"]=D.apply(cls,axis=1)
    D["pixel_class"]=D["pixel_class_A2"]
    D.to_csv(f"work/muse_redextended/results/pixel_{prog}.csv",index=False)
    D.to_csv(f"work/muse_redextended/results/pixel_{prog}_A2.csv",index=False)
    print(prog, D.pixel_class.value_counts().to_dict())
