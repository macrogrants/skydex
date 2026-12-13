import os
for k in ["OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
import numpy as np, pandas as pd
ROOT="."; OUT=ROOT+"/work/muse_m13wd/results"
VMAP={"f062":"v02001001002001_f062.parquet","f106":"v02001001003001_f106.parquet","f213":"v02001001001001_f213.parquet","f146":"v02001001007001_f146.parquet"}
errcurve={}
for filt,fn in VMAP.items():
 t=pd.read_parquet(ROOT+"/work/m13/colors/"+fn,columns=["psf_flux","psf_flux_err"])
 ok=np.isfinite(t.psf_flux)&(t.psf_flux>0)&np.isfinite(t.psf_flux_err)
 mag=31.4-2.5*np.log10(t.psf_flux.values[ok]); em=1.0857*t.psf_flux_err.values[ok]/t.psf_flux.values[ok]
 bins=np.arange(15,28.1,0.5); cen=[]; med=[]
 for lo,hi in zip(bins[:-1],bins[1:]):
  m=(mag>=lo)&(mag<hi)
  if m.sum()>50: cen.append((lo+hi)/2); med.append(float(np.median(em[m])))
 errcurve[filt]=(np.array(cen),np.array(med)); print(filt,"errcurve bins",list(zip(np.round(cen,1),np.round(med,3))))
def epred(filt,m):
 cen,med=errcurve[filt]; return float(np.interp(m,cen,med,left=med[0],right=med[-1]))
piv={"062":0.620,"106":1.060,"146":1.464,"213":2.130}
def bbcol(T):
 lam=np.array([piv[k] for k in piv]); nu=1/lam; x=14387.77/(lam*T); B=nu**3/(np.exp(x)-1)
 i213=list(piv).index("213"); return {k:float(-2.5*np.log10(B[i]/B[i213])) for i,k in enumerate(piv)}
# empirical A1 clean fraction by m146 bin (date1 qual)
st=pd.read_parquet(ROOT+"/work/m13/results/startable.parquet"); d1=st[(st.date==1)&st.qual].copy()
cleanA1=(np.isfinite(d1.m_f062)&np.isfinite(d1.m_f106)&np.isfinite(d1.m_f213)&(d1.e_f062<0.15)&(d1.e_f106<0.15)&(d1.e_f213<0.15))
d1["cleanA1"]=cleanA1
frac={}
for zlo,zhi,lab in [(0,8,"cluster"),(15,999,"field"),(0,999,"all")]:
 s=d1[(d1.r_arcmin>=zlo)&(d1.r_arcmin<zhi)]
 for lo in np.arange(23,26.01,0.5):
  ss=s[(s.mag>=lo)&(s.mag<lo+0.5)]; frac[(lab,round(float(lo),2))]=float(ss.cleanA1.mean()) if len(ss) else np.nan
print("cleanA1 frac sample",{k:round(v,3) for k,v in list(frac.items())[:12]})
rng=np.random.default_rng(20261213); rows=[]
for T in [6000,8000,10000,12000]:
 col=bbcol(T)
 for m146 in np.arange(23.0,26.01,0.25):
  m213=m146-col["146"]; m062=m213+col["062"]; m106=m213+col["106"]
  e062,e106,e213=epred("f062",m062),epred("f106",m106),epred("f213",m213)
  N=4000; dm062=rng.normal(0,e062,N); dm106=rng.normal(0,e106,N); dm213=rng.normal(0,e213,N)
  C1o=(m062+dm062)-(m213+dm213); C2o=(m106+dm106)-(m213+dm213)
  inbox=float(np.mean((C1o>=-2.20)&(C1o<=-0.35)&(C2o>=-1.60)&(C2o<=-0.35)))
  errpass=1.0 if (e062<0.15 and e106<0.15 and e213<0.15) else 0.0
  lo_bin=round(float(np.floor(m146*2)/2),2)
  fc=frac.get(("cluster",lo_bin),np.nan); ff=frac.get(("field",lo_bin),np.nan)
  rows.append(dict(T=T,m146=float(m146),m062=float(m062),m106=float(m106),m213=float(m213),e062=e062,e106=e106,e213=e213,errpass=errpass,p_inbox=inbox,cleanfrac_cluster=fc,cleanfrac_field=ff,recovery_cluster=errpass*inbox*fc if np.isfinite(fc) else np.nan,recovery_field=errpass*inbox*ff if np.isfinite(ff) else np.nan))
res=pd.DataFrame(rows); res.to_csv(OUT+"/injection_model.csv",index=False)
print(res[res.m146.isin([23.0,23.5,24.0,24.5,25.0,25.5,26.0])].to_string(index=False))
print("INJECT_DONE catalogue-level model only (pixel stage excluded)")
