import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
# Post-hoc PA_sky fill for pixel_results.csv using only _wcs.asdf files (51 KB each):
# the original 08_pixels run used pixel_to_world (SkyCoord) unpacking, which raised and
# left pa_sky NaN; direction of the pixel major axis is taken from pa_pix in the results
# table (dx,dy = cos/sin of pa_pix in pixel x,y), converted with wcs_l2.pixel_to_world_values.
import sys; sys.path.insert(0,"code")
import numpy as np, pandas as pd, asdf
from s3util import get
W="work/muse_streaks"; R=pd.read_csv(f"{W}/pixel_results.csv")
for (prog,exp,filt,det),g in R.groupby(["prog","exp","filt","det"]):
    fl=str(filt).lower(); key=f"roman/public/{int(prog)}/L2/{exp}_wfi{int(det):02d}_{fl}_wcs.asdf"; dest=f"{W}/pixels/tmp/pa_{exp}_wfi{int(det):02d}.asdf"
    try:
        get(key,dest)
        with asdf.open(dest) as af: w=af["roman"].wcs_l2
        for idx,row in g.iterrows():
            if not np.isfinite(row.get("pa_pix",np.nan)): continue
            x=float(row["x_psf"]); y=float(row["y_psf"]); th=np.radians(float(row["pa_pix"])); dx,dy=np.cos(th),np.sin(th)
            ra0,dec0=w.pixel_to_world_values(x,y)
            R.loc[idx,"wcs_offset_arcsec"]=float(np.hypot((float(ra0)-float(row["ra"]))*3600*np.cos(np.radians(float(row["dec"]))),(float(dec0)-float(row["dec"]))*3600))
            p1=w.pixel_to_world_values(x+10*dx,y+10*dy); p2=w.pixel_to_world_values(x-10*dx,y-10*dy)
            dra=(float(p1[0])-float(p2[0]))*np.cos(np.radians(float(row["dec"]))); ddec=float(p1[1])-float(p2[1])
            R.loc[idx,"pa_sky"]=float(np.degrees(np.arctan2(dra,ddec))%180)
        os.remove(dest)
    except Exception as e:
        print("PA fail",prog,exp,filt,det,e,flush=True)
R.to_csv(f"{W}/pixel_results.csv",index=False)
print("pa_sky finite",int(np.isfinite(R["pa_sky"]).sum()),"/",len(R))
print(R[["prog","pa_sky","wcs_offset_arcsec"]].describe().to_string())
