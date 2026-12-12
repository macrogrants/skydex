import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
TARGETS={"NGC1433":9.04,"NGC3213":21.984,"NGC7145":23.60,"PGC028923":27.79}
def point_mask(M):
    m=np.ones(len(M),bool)
    m&=np.isfinite(M.sn_158.values)&(M.sn_158.values>=8)
    m&=np.isfinite(M.sn_062.values)&(M.sn_062.values>=5)
    m&=np.isfinite(M.fluxfrac_radius_50_158.values)&(M.fluxfrac_radius_50_158.values<=0.22)
    m&=np.isfinite(M.fluxfrac_radius_50_062.values)&(M.fluxfrac_radius_50_062.values<=0.20)
    m&=np.isfinite(M.sharpness_158.values)&(np.abs(M.sharpness_158.values)<=2.0)
    m&=np.isfinite(M.ellipticity_158.values)&(M.ellipticity_158.values<=0.5)
    m&=np.isfinite(M.is_extended_158.values)&(M.is_extended_158.values==0)
    m&=np.isfinite(M.nn_distance_158.values)&(M.nn_distance_158.values>=0.8)
    return m
lines=[]
for name,dist in TARGETS.items():
    ka=206265.0/(dist*1e3)
    M=pd.read_parquet(f"work/muse_gc/sample/{name}_matched.parquet")
    r=M.sep_arcsec.values/ka; pm=point_mask(M)
    lines.append(f"\n{name} dist={dist} (geometric densities, no coverage correction; diagnostic only)")
    for lo,hi in [(0,2),(2,5),(5,10),(10,20),(20,35),(35,50),(50,90)]:
        s=(r>=lo)&(r<hi); area=np.pi*((hi*ka)**2-(lo*ka)**2)
        lines.append(f" {lo}-{hi}kpc: matched={int(s.sum())} dens={s.sum()/area*1e6:.0f}/M as2 point={int((s&pm).sum())} dens_pt={(s&pm).sum()/area*1e6:.0f}")
    # which cut removes inner sources? fraction passing each cut by radius
    cuts={
     "sn": np.isfinite(M.sn_158.values)&(M.sn_158.values>=8)&np.isfinite(M.sn_062.values)&(M.sn_062.values>=5),
     "r50": np.isfinite(M.fluxfrac_radius_50_158.values)&(M.fluxfrac_radius_50_158.values<=0.22),
     "ext": np.isfinite(M.is_extended_158.values)&(M.is_extended_158.values==0),
     "nn": np.isfinite(M.nn_distance_158.values)&(M.nn_distance_158.values>=0.8),
     "ell": np.isfinite(M.ellipticity_158.values)&(M.ellipticity_158.values<=0.5),
    }
    inn=(r>=2)&(r<10); out=(r>=50)&(r<90)
    for k,v in cuts.items():
        lines.append(f"  cut {k}: pass frac inner2-10kpc={v[inn].mean() if inn.sum() else 0:.3f} (n={inn.sum()}) annulus={v[out].mean() if out.sum() else 0:.3f} (n={out.sum()})")
txt="\n".join(lines)+"\n"; print(txt)
open("work/muse_gc/results/diagnostic_radial.txt","w").write(txt)
