import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
"""Disposition raw bump candidates per RULES: pixel cutout present, cross-filter, SIMBAD/Skydex, latent.
No candidate is claimed unless every applicable check passes; latent indeterminate -> not claimed."""
import glob, os
import numpy as np, pandas as pd
OUT="work/muse_ghostcensus"
try: cand=pd.read_csv(OUT+"/candidates_raw.csv")
except Exception: cand=pd.DataFrame()
try: cross=pd.read_csv(OUT+"/crossfilter.csv")
except Exception: cross=pd.DataFrame()
try: cats=pd.read_csv(OUT+"/catalogue_matches.csv")
except Exception: cats=pd.DataFrame()
cutouts=glob.glob(OUT+"/cutouts/candidate_*.png")
rows=[]; log=[]
if len(cand)==0:
    log.append("No star+filter bin passed the frozen bump rule (z_vs_ctrl>=5 and bump_z>=3): candidate list empty. No individual ghost claimed.")
else:
    for r in cand.itertuples():
        pixel_ok=any((r.cell_id in f and f"star{r.idx}_" in f) for f in cutouts)
        cf=cross[(cross.cell_id==r.cell_id)&(cross.idx==r.idx)] if len(cross) else pd.DataFrame()
        cf_ok=bool(len(cf) and cf.other_pass.iloc[0]==True)
        cat=cats[(cats.cell_id==r.cell_id)] if len(cats) and "cell_id" in cats else pd.DataFrame()
        gal_ok=None
        if len(cat): gal_ok=(str(cat.galaxy_like.iloc[0])=="0")
        verdict="REJECTED/NOT CLAIMED"
        reasons=[]
        if not pixel_ok: reasons.append("pixel cutout missing")
        if not cf_ok: reasons.append("no >=3sigma excess in other filter (cross-filter FAIL)")
        if gal_ok is not True: reasons.append(f"catalogue galaxy check not passed ({cat.galaxy_like.iloc[0] if len(cat) else 'not checked'})")
        reasons.append("latent predecessor-exposure test NOT CHECKED (no per-exposure detector-pixel test run); per rules a candidate resting on a single visit set cannot be claimed without it")
        if pixel_ok and cf_ok and gal_ok is True: reasons.append("all non-latent checks pass but latent NOT CHECKED -> not claimed")
        rows.append(dict(cell_id=r.cell_id,prog=r.prog,filt=r.filt,idx=r.idx,bin=r.bin,rlo=r.rlo,rhi=r.rhi,ra=r.ra,dec=r.dec,z_vs_ctrl=r.z_vs_ctrl,bump_z=r.bump_z,pixel_cutout=pixel_ok,crossfilter_other_max_z=float(cf.other_max_z.iloc[0]) if len(cf) else np.nan,verdict=verdict,reasons="; ".join(reasons)))
        log.append(f"{r.cell_id} star{r.idx} {r.filt} bin{r.bin}: {verdict} ({'; '.join(reasons)})")
pd.DataFrame(rows).to_csv(OUT+"/candidates_dispositioned.csv",index=False)
open(OUT+"/disposition_log.txt","w").write("\n".join(log)+"\n"); print("\n".join(log))
