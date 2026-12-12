import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
OUT="work/muse_crowding"; d=pd.read_csv(OUT+"/pixel_measurements_all.csv")
d["rec5"]=(d.snr.values>=5)&(d.offset_pix.values<=1.42)
d["rec_fc"]=d.rec5.values&(d.ratio.values>=0.5)&(d.ratio.values<=2.0)
real=d[d.kind=="real"]; blank=d[d.kind=="blank"]
print("flux-consistent recovery by mag (pooled quintiles):")
print(real.groupby("mag_true").agg(n=("rec5","size"),frac5=("rec5","mean"),frac_fc=("rec_fc","mean"),med_ratio=("ratio","median")).to_string())
print("\nflux-consistent by mag x q_cut (n>=15 only):")
t=real.groupby(["mag_true","q_cut"]).agg(n=("rec5","size"),frac5=("rec5","mean"),frac_fc=("rec_fc","mean"))
print(t[t.n>=15].to_string())
print("\nisolated subset nn>=2 arcsec:")
for lab,sub in [("real",real[real.nn_arcsec.values>=2]),("blank",blank[blank.nn_arcsec.values>=2])]:
    print(lab,"n",len(sub),"rec5",float(sub.rec5.mean()) if len(sub) else np.nan)
    if len(sub): print(sub.groupby("mag_true").agg(n=("rec5","size"),frac5=("rec5","mean"),frac_fc=("rec_fc","mean")).to_string())
print("\nblank by nn bins:")
blank2=blank.copy(); blank2["nnbin"]=pd.cut(blank2.nn_arcsec,[0,0.5,1,2,4,100])
print(blank2.groupby("nnbin",observed=True).agg(n=("rec5","size"),frac5=("rec5","mean")).to_string())
print("\nreal flux ratio percentiles by mag:")
for mg,g in real.groupby("mag_true"):
    r=g.ratio.values; print(mg,"p16/50/84",[round(float(np.nanpercentile(r,p)),3) for p in (16,50,84)],"frac ratio>2",float(np.nanmean(r>2)),"frac ratio<0",float(np.nanmean(r<0)))
with open(OUT+"/secondary_diag.txt","w") as f:
    f.write(real.groupby("mag_true").agg(n=("rec5","size"),frac5=("rec5","mean"),frac_fc=("rec_fc","mean"),med_ratio=("ratio","median")).to_string()+"\n")
    f.write("\nmag x q_cut n>=15\n"); f.write(t[t.n>=15].to_string()+"\n")
