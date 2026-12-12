import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, numpy as np, pandas as pd
prog=sys.argv[1]
os.makedirs("work/muse_satclumps/samples",exist_ok=True)
D=pd.read_parquet(f"work/muse_streams/linked/{prog}.parquet")
def col(c): return D[c].to_numpy("f8") if c in D else np.full(len(D),np.nan)
def mag(f):
    fl=col("f2_"+f); return 31.4-2.5*np.log10(np.where(fl>0,fl,np.nan))
def sn(f): return col("f2_"+f)/col("e2_"+f)
m158,m062=mag("f158"),mag("f062"); C=m062-m158
maglim=25.5 if prog=="1049" else 26.5
steps=[]
def rec(name,mask): steps.append((name,int(mask.sum()))); return mask
m=np.isfinite(D.ra.values)
rec("linked with ra/dec",m)
m&= sn("f158")>=5; rec("F158 S/N>=5",m)
m&= sn("f062")>=4; rec("F062 S/N>=4",m)
m&= (col("ext_f158")<0.5)&(col("r50_f158")>=0.03)&(col("r50_f158")<=0.30)&(col("fwhm_f158")>=0.08)&(col("fwhm_f158")<=0.45)&(col("sharp_f158")>=0.0)&(col("sharp_f158")<=1.2); rec("point-like F158 morphology",m)
m&= (m158>=20.0)&(m158<=maglim); rec("20<=m158<=lim",m)
m&= np.isfinite(C); rec("finite colour (denominator)",m)
P=D.loc[m,["prog","cell","ra","dec"]].copy()
P["m158"]=m158[m]; P["m062"]=m062[m]; P["C"]=C[m]
P["slice"]=((C[m]>=0.5)&(C[m]<=2.0)).astype(int)
ra0=float(np.median(P.ra)); dec0=float(np.median(P.dec))
P["x"]=(P.ra.values-ra0)*np.cos(np.radians(dec0))*3600.0
P["y"]=(P.dec.values-dec0)*3600.0
P["id"]=np.arange(len(P))
P.to_parquet(f"work/muse_satclumps/samples/{prog}_point.parquet",index=False)
steps.append(("slice 0.5<=C<=2.0",int(P.slice.sum())))
steps.append(("ra0",ra0)); steps.append(("dec0",dec0))
pd.DataFrame(steps,columns=["step","value"]).to_csv(f"work/muse_satclumps/samples/summary_{prog}.csv",index=False)
print(prog,steps,flush=True)
print(P[["m158","C"]].describe().to_string(),flush=True)
