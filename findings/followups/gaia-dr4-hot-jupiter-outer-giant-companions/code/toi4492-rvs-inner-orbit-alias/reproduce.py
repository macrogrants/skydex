"""Run with numpy, pandas, scipy. Offline by default; --refresh verifies raw Gaia archive SHA256. Public Gaia DR4 epoch RV columns with receipts. No extra barycentric velocity correction."""
import argparse, hashlib, io, json
from pathlib import Path
from urllib.request import urlopen
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.stats import chi2
P=Path(__file__).resolve().parent
rng=np.random.default_rng(4492)
BAD={1,4,5,6,9,11,13,15}
# Period days, midtransit BJD_TDB, K km/s, eccentricity, omega deg.
# WASP-18: 2026 AJ orbit refinement and Triaud+2010; KELT-24: Giovinazzi+2024
# circular recovery as in Binnenfeld+2026; TOI-4492: Lillo-Box+2026 Table 7.
# HATS-63: Hartman+2019, Ivshina & Winn 2022; TOI-1268 Subjak+2022.
EPH={'WASP18':(.94145252,2460933.096346,1.8167,0,0),'KELT24':(5.55149296,2459173.347426,.4491,0,0),'TOI4492':(4.4331824,2460555.31972,.7128,0,0),'HATS63':(3.0566454,2459145.46803,.140,0,0),'TOI1268':(8.1577094,2458711.74770,.0317,.105,-40.6)}

def load(refresh):
 d=pd.read_csv(P/'epoch_rv.csv',dtype={'source_id':str,'transit_id':str})
 if refresh:
  rec=json.loads((P/'sources.json').read_text())['targets'];cols=list(d.columns)[1:]; frames=[]
  for n,s in rec.items():
   b=urlopen(s['url'],timeout=30).read();assert hashlib.sha256(b).hexdigest()==s['sha256'],f'archive changed: {n}';f=pd.read_csv(io.BytesIO(b),dtype={'source_id':str,'transit_id':str})[cols];f.insert(0,'target',n);frames.append(f)
  pd.testing.assert_frame_equal(pd.concat(frames,ignore_index=True),d,check_dtype=False,check_exact=False,rtol=1e-12,atol=1e-12)
 return d

def fit(M,y,s):
 W=M/s[:,None];cov=np.linalg.inv(W.T@W);proj=cov@(W.T/s);c=proj@y;r=y-M@c;return c,np.sqrt(np.diag(cov)),float(np.sum((r/s)**2)),r,proj

def rows(d,name,strict):
 a=d[d.target==name].copy();a=a[a.rv_validity_flag & a.radial_velocity.notna() & (a.radial_velocity_error>0)&a.obs_time_rv.notna() & ~a.outlier_status.isin(BAD)].drop_duplicates('transit_id').sort_values('obs_time_rv')
 if strict:a=a[a.outlier_status==0]
 J=a.obs_time_rv.to_numpy()+2455197.5;T=J-1.550519768e-8*(J-2443144.5003725)-6.55e-5/86400 # IAU 2006 B3
 return a,T,a.radial_velocity.to_numpy(),a.radial_velocity_error.to_numpy()

def orbit(T,params):
 per,t0,K,e,w=params;w=np.deg2rad(w);f0=np.pi/2-w;E0=2*np.arctan2(np.sqrt(1-e)*np.sin(f0/2),np.sqrt(1+e)*np.cos(f0/2));mean=(E0-e*np.sin(E0)+2*np.pi*(T-t0)/per+np.pi)%(2*np.pi)-np.pi;E=mean.copy()
 for _ in range(10):E-=(E-e*np.sin(E)-mean)/(1-e*np.cos(E))
 f=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));return np.cos(f+w)+e*np.cos(w)

def blind(T,y,s):
 t=T-T.mean();z=y/s;f=np.arange(.01,1.25+1e-8,1/(10*np.ptp(t)));scores=[]
 for x in np.array_split(f,max(1,len(f)//256)):
  a=2*np.pi*x[:,None]*t[None,:];M=np.stack([np.ones_like(a),np.cos(a),np.sin(a)],axis=-1)/s[None,:,None];Mt=np.swapaxes(M,1,2);c=np.linalg.solve(Mt@M,(Mt@z)[:,:,None]);r=z-(M@c)[:,:,0];scores.extend(np.sum(r*r,axis=1))
 return float(1/f[np.argmin(scores)])

def analyse(d,name,strict):
 a,T,y,s=rows(d,name,strict); n=len(T); per,t0,K,e,w=EPH[name];t=(T-T.mean())/365.25;ones=np.ones(n);f=orbit(T,EPH[name]);v=K*f;M=np.c_[ones,t];M0=ones[:,None];raw,err,cr,_,_=fit(M,y,s);corrected=y-v;c,se,ch,res,proj=fit(M,corrected,s);c0,e0,ch0,res0,_=fit(M0,corrected,s);cc,ee,cp,_,_=fit(np.c_[ones,f],y,s);cf,ef,cpf,_,_=fit(np.c_[ones,f,t],y,s);cq,eq,chq,_,_=fit(np.c_[ones,t,t*t],corrected,s)
 # 2-day contiguous clusters, Rademacher signs under no-trend null after known planet subtraction.
 g=np.cumsum(np.r_[True,np.diff(T)>2]);N=20000;signs=rng.choice([-1,1],size=(N,len(np.unique(g))));slopes=(signs[:,g-1]*res0[None,:])@proj[1];p=(1+np.sum(abs(slopes)>=abs(c[1])))/(N+1)
 loo=[]
 for i in range(n):
  m=np.arange(n)!=i;loo.append(fit(M[m],corrected[m],s[m])[0][1])
 robust=least_squares(lambda a:(corrected-M@a)/s,c,loss='huber',f_scale=1.345).x
 fov={}
 for k in [1,2]:
  m=np.array([1+((int(z)>>15)&3)==k for z in a.transit_id]);
  if m.sum()>3:
   b,h,_,_,_=fit(M[m],corrected[m],s[m]);fov[str(k)]=[int(m.sum()),float(b[1]),float(h[1])]
 # Circular phase-only alias control, applicable to TOI4492 and circular benchmark cases.
 aliases=None
 if e==0:
  ph=2*np.pi*(T-t0)/per;phase=rng.uniform(0,2*np.pi,N);ali=-K*np.sin(ph[None,:]+phase[:,None])@proj[1];aliases=np.quantile(ali,[.025,.975]).tolist()
 return {'target':name,'strict':strict,'n':n,'span_days':float(np.ptp(T)),'clusters':int(len(np.unique(g))),'raw_slope_kmsyr':float(raw[1]),'raw_se':float(err[1]),'corrected_slope_kmsyr':float(c[1]),'corrected_se':float(se[1]),'scatter_scaled_se':float(se[1]*max(1,np.sqrt(ch/(n-2)))),'planet_alias_slope':float(proj[1]@v),'phase_independent_bound':float(K*sum(abs(proj[1]))),'free_K':float(cc[1]),'free_K_se':float(ee[1]),'free_K_with_linear':float(cf[1]),'free_K_linear_slope':float(cf[2]),'free_K_linear_se':float(ef[2]),'chi2_constant':ch0,'chi2_linear':ch,'chi2_quadratic':chq,'trend_formal_p':float(chi2.sf(max(0,ch0-ch),1)),'block_wild_p':float(p),'block_null_95':np.quantile(slopes,[.025,.975]).tolist(),'phase_alias_95':aliases,'loo_slope_min':float(min(loo)),'loo_slope_max':float(max(loo)),'huber_slope':float(robust[1]),'fov':fov,'blind_period_days':blind(T,y,s) if not strict and name in ('WASP18','KELT24','TOI4492') else None}

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--refresh',action='store_true');args=ap.parse_args();d=load(args.refresh);print(json.dumps([analyse(d,n,b) for n in EPH for b in [False,True]],indent=2))
