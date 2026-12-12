import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
rows=[]
def chk(name,val,exp="",ok=True): rows.append(dict(check=name,value=val,expected=exp,ok=bool(ok))); print(name,val,exp,ok)
P=pd.read_parquet("work/muse_photoz/sample_photoz.parquet")
chk("sample_rows",len(P),54088,len(P)==54088)
chk("z_finite",int(np.isfinite(P.z_phot.values).sum()),54088,int(np.isfinite(P.z_phot.values).sum())==54088)
chk("z_min",float(P.z_phot.min()),"~0.067",abs(float(P.z_phot.min())-0.0666)<0.002)
chk("z_max",float(P.z_phot.max()),"~0.463",abs(float(P.z_phot.max())-0.4633)<0.002)
mets=pd.read_csv("work/muse_photoz/metrics.csv"); print(mets.to_string(index=False))
chk("metrics_rows",len(mets),">0",len(mets)>0)
def tier(name):
 m=(P.z_phot>=0.06)&(P.z_phot<=0.49)&(P.ncol>=3)&(~P.is_outlier.fillna(False).astype(bool))
 if name=="P21": return m&(P.m_f158<=21)
 if name=="P22": return m&(P.m_f158<=22)
for t,exp in [("P21",2431),("P22",7722)]:
 n=int(tier(t).sum()); chk(f"tier_{t}",n,exp,n==exp)
# frozen centres machine-copied from jellyfish list (prog 1084 rows only)
cl=pd.read_csv("work/muse_jellyfish/results/clusters_frozen.csv"); cl=cl[cl.prog==1084].copy()
expcl={262.04197722163764:72.78655985762306,263.9636931346972:72.63655985762306,266.17223231836266:73.6948931909564}
ok=all(any(abs(float(r.ra)-k)<1e-6 and abs(float(r.dec)-v)<1e-6 for k,v in expcl.items()) for r in cl.itertuples())
chk("clusters_1084_n",len(cl),3,len(cl)==3 and ok)
cl.to_csv("work/muse_clusterpairs/clusters_used.csv",index=False)
# unit separation checks (hand computed): 0.01 deg RA at dec60 = 0.01*cos60*3600=18 arcsec; 0.01 deg dec=36
def sep(ra1,dec1,ra2,dec2): return 3600*np.hypot((ra1-ra2)*np.cos(np.radians(dec2)),dec1-dec2)
chk("sep_unit_ra60",float(sep(10.01,60,10.0,60)),18.0,abs(float(sep(10.01,60,10.0,60))-18.0)<1e-6)
chk("sep_unit_dec",float(sep(10.0,60.01,10.0,60.0)),36.0,abs(float(sep(10.0,60.01,10.0,60.0))-36.0)<1e-6)
pd.DataFrame(rows).to_csv("work/muse_clusterpairs/verify.csv",index=False)
bad=[r for r in rows if not r["ok"]]
print("FAIL",bad) if bad else print("ALL VERIFY PASS")
