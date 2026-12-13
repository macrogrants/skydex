import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np
from astropy.timeseries import BoxLeastSquares
TSPAN=13.182
DF=1.0/(5*TSPAN)
FREQS=np.arange(1/12.0,1/0.25+DF,DF)
PERIODS=np.sort(1.0/FREQS)
DURS=[0.04,0.07,0.11,0.16]
def cadence(t,date):
 d=np.diff(t); m=(d>0)&(d<0.01)
 return float(np.median(d[m])) if m.sum() else 0.0019
def bls_best(t,y,dy):
 ok=np.isfinite(y)&np.isfinite(t)&np.isfinite(dy)&(dy>0)
 t=t[ok]; y=y[ok]; dy=dy[ok]
 if len(t)<50: return None
 r=BoxLeastSquares(t,y,dy=dy).power(PERIODS,DURS,objective="snr")
 i=int(np.argmax(r.power)); P=float(r.period[i]); pw=float(r.power[i]); dur=float(r.duration[i]); t0=float(r.transit_time[i]); dep=float(r.depth[i])
 # second distinct peak
 ratio=r.period/P
 excl=np.zeros(len(r.power),bool)
 for rr in (1.0,0.5,2.0,1/3,3.0,2/3,1.5):
  excl|=np.abs(ratio/rr-1)<0.03
 p2=float(r.power[~excl].max()) if (~excl).any() else np.nan
 j2=int(np.where(~excl)[0][np.argmax(r.power[~excl])]) if (~excl).any() else -1
 return dict(P=P,power=pw,dur=dur,t0=t0,depth_bls=dep,power2=p2,P2=float(r.period[j2]) if j2>=0 else np.nan,n=len(t))
def vet(t,y,dy,date,best,depth_cat):
 # returns dict with fold stats and cycle counts at best ephemeris
 ok=np.isfinite(y)&np.isfinite(t); t=t[ok]; y=y[ok]; dy=dy[ok]; date=date[ok]
 P=best["P"]; dur=best["dur"]; t0=best["t0"]
 ph=((t-t0)/P+0.5)%1.0-0.5
 ine=np.abs(ph)*P<=dur/2; out=~ine
 meddy=float(np.median(dy))
 if ine.sum()<5 or out.sum()<20: return dict(SNR_fold=0,depth_fold=0,n_in=int(ine.sum()),n_conf=0,n_contra=0,n_cov=0,passer=False)
 depth_fold=float(-np.median(y[ine]))
 snr=depth_fold/(meddy/np.sqrt(ine.sum()))
 cad=cadence(t,date); expn=max(dur/cad,1)
 ks=np.arange(np.floor((t.min()-t0)/P)-1,np.ceil((t.max()-t0)/P)+2).astype(int)
 nconf=ncontra=ncov=0; cyc=[]
 for k in ks:
  tc=t0+k*P; m=np.abs(t-tc)<=dur/2; n=int(m.sum())
  if n<max(8,0.4*expn): continue
  dw=float(-np.median(y[m])); sw=meddy/np.sqrt(n); ncov+=1
  conf=(dw>=0.5*depth_fold) and (dw>=4*sw)
  contra=(dw<0.3*depth_fold) and ((depth_fold-dw)>5*sw)
  cyc.append((int(k),float(tc),n,dw))
  nconf+=int(conf); ncontra+=int(contra)
 pr=depth_cat
 ratio_ok=(pr>0 and np.isfinite(pr) and 0.4<=depth_fold/pr<=2.0)
 passer=bool(snr>=10 and best["power"]>=10 and nconf>=2 and ncontra==0 and ratio_ok and best["power2"]<0.85*best["power"])
 return dict(SNR_fold=float(snr),depth_fold=depth_fold,n_in=int(ine.sum()),n_conf=nconf,n_contra=ncontra,n_cov=ncov,passer=passer,cycles=cyc)
def scramble_y(y,date,seed):
 rng=np.random.default_rng(seed); out=y.copy()
 for d in np.unique(date[np.isfinite(y)]):
  m=np.isfinite(y)&(date==d); out[m]=rng.permuted(y[m])
 return out
