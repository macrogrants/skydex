import os
import numpy as np, pandas as pd, sys, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fourier import chi2_grid, fit, design
from astropy.timeseries import LombScargle
import concurrent.futures as cf
v=pd.read_parquet('variables.parquet')
c=v[(v.class_guess!='eclipse_candidate')&v.f146_ab_mag_median.between(18.5,21.0)&v.ls_peak_period_d.between(0.18,1.2)]
l=pd.read_parquet('lc1018.parquet'); l=l[l.source_id.isin(c.source_id)&~l.flagged&(l.flux_njy>0)]
l['t']=l.mjd_utc_start-61361.0  # MJD of 2026-11-17 is 61361
o=pd.read_parquet('phot_other.parquet'); o=o[o.source_id.isin(c.source_id)&(o.psf_flags==0)&(o.psf_flux>0)]
L=dict(tuple(l.groupby('source_id'))); O=dict(tuple(o.groupby('source_id')))
BANDS=['F062','F087','F106','F129','F146','F158','F184','F213']
def mag(f,e): return 31.4-2.5*np.log10(f), 1.0857*np.hypot(e/f,0.005)
def one(sid,f_fixed=None):
    a=L.get(sid); b=O.get(sid)
    if a is None: return None
    t1=a.t.values; m1,e1=mag(a.flux_njy.values,a.flux_err_njy.values)
    bf=b[b.filt=='F146'] if b is not None else None
    if bf is not None and len(bf):
        t=np.r_[t1,bf.t.values]; mm,ee=mag(bf.psf_flux.values,bf.psf_flux_err.values); m=np.r_[m1,mm]; e=np.r_[e1,ee]; src=np.r_[np.zeros(len(t1)),np.ones(len(bf))]
    else: t,m,e,src=t1,m1,e1,np.zeros(len(t1))
    w=1/e**2; n1006=int((src==1).sum())
    extra=np.c_[np.ones_like(t)-src, src] if n1006>=5 else None
    if f_fixed is not None:
        best=(f_fixed,chi2_grid(t,m,w,np.array([f_fixed]),K=4,extra=extra)[0])
    else:
      freq,pw=LombScargle(t,m,e).autopower(minimum_frequency=0.8,maximum_frequency=5.5,samples_per_peak=20)
      # top peaks
      order=np.argsort(pw)[::-1]; peaks=[]
      for i in order:
          if all(abs(freq[i]-q)>0.02 for q in peaks): peaks.append(freq[i])
          if len(peaks)>=6: break
      extra=np.c_[np.ones_like(t)-src, src] if n1006>=5 else None  # separate offsets per program
      best=None
      for f0 in peaks+[2*q for q in peaks[:2]]+[q/2 for q in peaks[:2] if q/2>0.8]:
          fg=np.arange(f0-0.01,f0+0.01,0.0001)
          ch=chi2_grid(t,m,w,fg,K=4,extra=extra)
          j=np.argmin(ch)
          if best is None or ch[j]<best[1]: best=(fg[j],ch[j])
    f=best[0]
    # second-best distinct alias
    fg=np.arange(0.8,5.5,0.0005); 
    beta,mod=fit(t,m,w,f,K=4,extra=extra)
    res=m-mod; rms=np.std(res); chin=best[1]/len(t)
    # intensity mean of F146 (1018 zero point)
    ph=np.linspace(0,1,400,endpoint=False)
    X=design(ph/f,np.array([f]),4)[0][:,1:]
    shape=X@beta[:8]                         # zero-mean-ish Fourier shape
    off1018=beta[8] if extra is not None else beta[0]
    if extra is None: shape=X@beta[1:9]
    Fm=-2.5*np.log10(np.mean(10**(-0.4*(off1018+shape))))
    amp=shape.max()-shape.min(); off=(beta[9]-beta[8]) if extra is not None else np.nan
    # Fourier params from 1-st and 2nd harmonics
    A=[np.hypot(beta[2*k],beta[2*k+1]) for k in range(4)] if extra is not None else [np.hypot(beta[1+2*k],beta[2+2*k]) for k in range(4)]
    cs=beta[:8] if extra is not None else beta[1:9]
    phi=[np.arctan2(-cs[2*k+1],cs[2*k]) for k in range(4)]
    R21=A[1]/A[0]; phi21=(phi[1]-2*phi[0])%(2*np.pi)
    out=dict(source_id=sid,period=1/f,n=len(t),n1006_f146=n1006,amp_f146=amp,F146_mean=Fm,f146_1006_offset=off,rms=rms,chi2n=chin,R21=R21,phi21=phi21,t_span=t.max()-t.min())
    # other bands: m = A_b + s_b*shape(phase)
    def shp(tt): return design(tt,np.array([f]),4)[0][:,1:]@cs
    if b is not None:
        for bd in BANDS:
            g=b[b.filt==bd]
            if len(g)<8: continue
            mb,eb=mag(g.psf_flux.values,g.psf_flux_err.values); s=shp(g.t.values)
            Xb=np.c_[np.ones(len(g)),s]; wb=1/eb**2
            co=np.linalg.solve((Xb*wb[:,None]).T@Xb,(Xb*wb[:,None]).T@mb)
            r=mb-Xb@co; k=np.abs(r)<4*1.4826*np.median(np.abs(r))+0.02
            if k.sum()>=8:
                Xb,mb,wb=Xb[k],mb[k],wb[k]; co=np.linalg.solve((Xb*wb[:,None]).T@Xb,(Xb*wb[:,None]).T@mb); r=mb-Xb@co
            mean=-2.5*np.log10(np.mean(10**(-0.4*(co[0]+co[1]*shape))))
            out[bd+'_mean_1006']=mean; out[bd+'_ampscale']=co[1]; out[bd+'_n']=len(mb); out[bd+'_rms']=np.std(r)
            # phase coverage
            phs=(g.t.values*f)%1; out[bd+'_phcov']=len(np.unique(np.floor(phs*10)))/10
    return out
if __name__=='__main__':
    ids=list(c.source_id); print(len(ids),flush=True)
    with cf.ProcessPoolExecutor(4) as ex: rows=[r for r in ex.map(one,ids,chunksize=8) if r is not None]
    r=pd.DataFrame(rows).merge(v[['source_id','ra','dec','detector','f146_ab_mag_median','ls_peak_period_d','class_guess']],on='source_id')
    r.to_parquet('rrl_fit.parquet'); print(r.describe().T.to_string())
