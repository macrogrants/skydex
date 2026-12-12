"""Reproduce the conditional eclipse ephemeris from attached timings, or refit pinned public QLP files.
Dependencies: numpy; --refit additionally needs astropy and scipy. No network download occurs.
"""
import argparse, csv, hashlib, json
from pathlib import Path
import numpy as np
E0=3762.110611565931;P0=4.238321735068391

def load(p,col):
 with fits.open(p) as h:
  a=h[1].data;t=np.array(a['TIME'],float);y=np.array(a[col],float);q=np.array(a['QUALITY']);sec=int(h[0].header['SECTOR']);tic=int(h[0].header['TICID'])
 ok=np.isfinite(t)&np.isfinite(y)&(q==0);t=t[ok];y=y[ok];order=np.argsort(t);t=t[order];y=y[order];norm=np.median(y);assert norm>0 and len(t)>100;y/=norm;cad=np.median(np.diff(t));diff=np.diff(y)[np.diff(t)<2*cad];noise=1.4826*np.median(abs(diff-np.median(diff)))/np.sqrt(2);assert noise>0
 return t,y,np.full(len(t),noise),float(cad),sec,tic

def shape(x,center,duration,ingress,cad):
 # Integrate deterministic trapezoid over actual exposure lengths, no fake data.
 z=x[:,None]-center+np.linspace(-.5,.5,9)[None,:]*cad
 return np.mean(np.clip((duration/2-abs(z))/(duration*ingress),0,1),axis=1)

def event(t,y,e,cad,center,degree=1):
 m=abs(t-center)<.6;x=t[m]-center;v=y[m]-1;err=e[m];oot=abs(x)>.2
 if sum(x<-.2)<5 or sum(x>.2)<5 or sum(abs(x)<.08)<3:return None
 A=np.column_stack([x**j for j in range(degree+1)])
 def residual(p,details=False):
  s=shape(x,*p,cad);X=np.column_stack([A,-s]);beta=np.linalg.lstsq(X/err[:,None],v/err,rcond=None)[0];r=v-X@beta
  return (r,beta,X) if details else r/err
 opt=least_squares(residual,[0,.15,.2],bounds=([-.09,.06,.05],[.09,.30,.45]),max_nfev=150)
 res,b,X=residual(opt.x,True);cov=np.linalg.pinv((X/err[:,None]).T@(X/err[:,None]));deptherr=np.sqrt(cov[-1,-1]);amp=float(b[-1]);red=1.
 for width in [.04,.08,.15]:
  ids=np.floor((x-x.min())/width).astype(int);groups=[res[ids==i] for i in np.unique(ids) if sum(ids==i)>=2]
  if len(groups)>2:
   var=np.var([np.mean(g) for g in groups],ddof=1);expect=float(np.mean([np.mean(err)**2/len(g) for g in groups]));red=max(red,float(np.sqrt(var/expect)))
 jcov=np.linalg.pinv(opt.jac.T@opt.jac)*max(1,float(np.sum((res/err)**2)/(len(x)-len(b)-3)));terr=max(float(np.sqrt(jcov[0,0])*red),cad/4)
 return dict(center_btjd=float(center+opt.x[0]),timing_error_days=terr,duration_days=float(opt.x[1]),ingress_fraction=float(opt.x[2]),depth=amp,depth_error=float(deptherr*red),snr=float(amp/(deptherr*red)),red_noise_factor=red,center_bound=bool(abs(opt.x[0])>.088),duration_bound=bool(opt.x[1]<.061 or opt.x[1]>.299),samples=len(x),cadence_days=cad,degree=degree)

def regression(events):
 rows=[r for r in events if r['fit'] and r['fit']['snr']>=5 and not r['fit']['center_bound'] and not r['fit']['duration_bound']];n=np.array([r['cycle'] for r in rows]);tt=np.array([r['fit']['center_btjd'] for r in rows]);ee=np.array([r['fit']['timing_error_days'] for r in rows]);A=np.column_stack([np.ones(len(n)),n]);w=1/ee**2;cov=np.linalg.inv((A*w[:,None]).T@A);b=cov@(A*w[:,None]).T@tt;res=tt-A@b;chi=float(np.sum((res/ee)**2));scale=max(1,chi/max(1,len(n)-2));cov*=scale
 return dict(reference_btjd=float(b[0]),period_days=float(b[1]),reference_error_days=float(np.sqrt(cov[0,0])),period_error_days=float(np.sqrt(cov[1,1])),covariance=cov.tolist(),events_used=len(rows),time_span_days=float(np.ptp(tt)),chi2=chi,dof=len(n)-2,rms_minutes=float(np.sqrt(np.mean(res**2))*1440),timings=[dict(sector=r['sector'],cycle=r['cycle'],center_btjd=r['fit']['center_btjd'],error_days=r['fit']['timing_error_days'],residual_minutes=float(z*1440)) for r,z in zip(rows,res)])


def main():
 ap=argparse.ArgumentParser();ap.add_argument('--refit',type=Path,help='Directory containing the eight pinned public QLP FITS inputs');args=ap.parse_args()
 here=Path(__file__).resolve().parent;expected=json.loads((here/'results.json').read_text());events=[]
 if args.refit:
  global fits,least_squares
  from astropy.io import fits
  from scipy.optimize import least_squares
  for inp in expected['source_products']:
   p=args.refit/inp['url'].split('/')[-1]
   if hashlib.sha256(p.read_bytes()).hexdigest()!=inp['sha256']:raise ValueError('Input checksum mismatch: '+p.name)
   t,y,e,cad,sec,tic=load(p,'SAP_FLUX')
   for cycle in range(int(np.floor((t.min()-E0)/P0)),int(np.ceil((t.max()-E0)/P0))+1):
    result=event(t,y,e,cad,E0+cycle*P0)
    if result:events.append({'sector':sec,'cycle':cycle,'fit':result})
 else:
  for r in csv.DictReader((here/'eclipse_timings.csv').open()):
   events.append({'sector':int(r['sector']),'cycle':int(r['cycle']),'fit':{'center_btjd':float(r['center_btjd']),'timing_error_days':float(r['error_days']),'snr':5,'center_bound':False,'duration_bound':False}})
 result=regression(events);want=expected['fit']
 assert result['events_used']==want['events_used']
 for key in ['period_days','reference_btjd','period_error_days','rms_minutes']:
  assert np.isclose(result[key],want[key],rtol=1e-7,atol=1e-8),(key,result[key],want[key])
 phase=list(csv.DictReader((here/'phase_binned_photometry.csv').open()))
 result['phase_plot_bins']=len(phase);result['phase_plot_exposures']=sum(int(r['exposures']) for r in phase)
 result['phase_plot_minimum_blended_flux']=min(float(r['relative_blended_flux']) for r in phase)
 result.pop('timings');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
