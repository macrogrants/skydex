"""Run from the evidence directory. Source inputs and download URLs are in inputs.json."""
import numpy as np, pandas as pd, json
from pathlib import Path
from astropy.timeseries import LombScargle
from astropy.coordinates import EarthLocation,SkyCoord
from astropy.time import Time
from astropy.utils import iers
from astropy import units as u
import matplotlib.pyplot as plt
iers.conf.auto_download=False
rng=np.random.default_rng(20261213)
src=pd.read_csv('gaia_source85.csv').sort_values('phot_g_mean_mag')
eb=pd.read_csv('vari_eclipsing_binary85.csv').set_index('source_id')
site=EarthLocation.from_geodetic(-116.86,33.36,1700)
def wrap(x):return (x+.5)%1-.5
def delta(y,p):
 if not (np.any(abs(p)<.055) and np.any((abs(p)>.17)&(abs(p)<.33))): return None
 return np.median(y[abs(p)<.055])-np.median(y[(abs(p)>.17)&(abs(p)<.33)])
def times(d,r):
 tm=Time(d.mjd.values,format='mjd',scale='utc',location=site)
 return (tm.tcb+tm.light_travel_time(SkyCoord(r.ra,r.dec,unit='deg'))).jd-2455197.5
def fit(x,y,m):
 f=m.frequency+np.linspace(-.001,.001,1001)*m.frequency
 l=LombScargle(x,y,nterms=4)
 k=l.power(f,method='chi2').argmax()
 grid=np.arange(1000)/1000
 offset=grid[l.model(m.reference_time+grid/f[k],f[k]).argmax()]
 return f[k],offset
def assess(y,p):
 obs=delta(y,p)
 return [len(y),float(obs)]
def evaluate(j,r,other,ax):
 raw=pd.read_csv(f'z85_{j}.csv')
 d=raw.query('catflags==0 and magerr<0.1').drop_duplicates('expid').sort_values('mjd').copy()
 cut=d.mjd.median()
 early=(d.mjd<cut).values
 y=(d.mag-d.groupby(['oid',d.mjd<cut]).mag.transform('median')).values
 x=times(d,r);m=eb.loc[r.source_id]
 f,o=fit(x[early],y[early],m)
 p=wrap((x-m.reference_time)*f-o)
 pred=wrap((x-m.reference_time)*m.frequency-m.derived_primary_ecl_phase)
 result=dict(raw=len(raw),usable=len(d),mjd=[d.mjd.min(),cut,d.mjd.max()],P_training=1/f,P_Gaia=1/m.frequency,offset=wrap(o-m.derived_primary_ecl_phase),fixed_Gaia=assess(y,pred))
 xx=(d.ra.values-r.ra)*3600*np.cos(np.deg2rad(r.dec));yy=(d.dec.values-r.dec)*3600
 result['position_median_arcsec']=np.hypot(np.median(xx),np.median(yy))
 result['centroid_shift_arcsec']=np.hypot(*[delta(a,p) for a in (xx,yy)])
 for b,color in [('zg','#06776c'),('zr','#b6442e')]:
  h=(d.filtercode==b).values&~early
  ph=p[h];v=y[h];N=len(v)
  if N<40:
   result[b]=dict(sparse=N)
   continue
  bins=np.linspace(-.5,.5,33);centers=(bins[1:]+bins[:-1])/2
  med=np.array([np.median(v[(ph>=l)&(ph<rr)]) if np.any((ph>=l)&(ph<rr)) else np.nan for l,rr in zip(bins,bins[1:])])
  ax.scatter(ph,v,s=4,alpha=.16,color=color,linewidths=0)
  ax.plot(centers,med,'o-',ms=3,lw=1.4,color=color,label=b[1]+' band')
  shift=wrap((x[h]-other.reference_time)*other.frequency-other.derived_primary_ecl_phase)
  nights=np.floor(d.mjd.values[h]-.5)
  a=np.unique(nights)
  def nightly(q):
   return pd.Series(v[q]).groupby(nights[q]).median().values
  inn=nightly(abs(ph)<.055);out=nightly((abs(ph)>.17)&(abs(ph)<.33))
  boot=lambda w:np.median(rng.choice(w,(5000,len(w))),axis=1)
  result[b]=dict(test=assess(v,ph),nights=[len(inn),len(out)],nightly_CI95=np.quantile(boot(inn)-boot(out),[.025,.975]).tolist(),swapped=assess(v,shift),fixed=assess(v,pred[h]),peak_bin=centers[np.nanargmax(med)])
 return result
fig,axes=plt.subplots(2,1,figsize=(7,5.6),layout='constrained')
res=[]
for j,ax in enumerate(axes):
 r=src.iloc[j];other=eb.loc[src.source_id.iloc[1-j]]
 out=evaluate(j+1,r,other,ax);res.append(out)
 ax.set_title(f"{'AB'[j]}     {out['P_training']:.7f} days",loc='left',fontsize=12,weight='bold')
 ax.set_xlim(-.5,.5);ax.set_ylim([(.36,-.29),(.69,-.44)][j]);ax.set_ylabel('Magnitude change')
 ax.spines[['right','top']].set_visible(False);ax.legend(frameon=False,ncol=2,fontsize=9)
 ax.axvline(0,lw=.7,c='#777',ls='--')
axes[1].set_xlabel('Orbital phase relative to predicted primary eclipse')
fig.suptitle('ZTF eclipses at two separate sky positions',fontsize=14)
fig.savefig('folds.png',dpi=145)
Path('folds.json').write_text(json.dumps(res,indent=2))
