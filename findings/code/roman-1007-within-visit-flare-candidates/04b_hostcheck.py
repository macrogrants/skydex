import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
W="work/muse_1007flare"; OUT=W+"/results"
P=pd.read_csv(OUT+"/pixel_latent.csv")
unk=P[(P.label=="real_headline")&(P.pix_pass==True)]
S=pd.read_parquet(OUT+"/series.parquet")
cosd=np.cos(np.radians(46.39))
rows=[]
for _,r in unk.iterrows():
    dx=(S.ra.values-float(r.ra))*cosd*3600; dy=(S.dec.values-float(r.dec))*3600
    m=np.hypot(dx,dy)<2.0
    sub=S[m].copy(); sub["sep"]=np.hypot(dx[m],dy[m]); sub=sub.sort_values("vidx")
    for _,s in sub.iterrows():
        rows.append(dict(ti=int(r.ti),sid_target=int(r.sid),visit=s.visit,filt=s.filt,det=int(s.det),sep=float(s.sep),
                         ndets=int(s.ndets),magc0=s.magc0,magc1=s.magc1,magc2=s.magc2,magc3=s.magc3,mag_med_all=float(s.mag_med_all)))
    print(f"ti{int(r.ti)} target sid{int(r.sid)}: {len(sub)} series within 2arcsec")
H=pd.DataFrame(rows); H.to_csv(OUT+"/host_crossvisit.csv",index=False)
print(H.to_string() if len(H) else "no cross-visit series")
