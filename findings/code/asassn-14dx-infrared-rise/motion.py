from pathlib import Path
import math,statistics as st,csv
import numpy as np
P=Path(__file__).resolve().parent
def visits(file,ra,dec):
 lines=(P/file).read_text().splitlines()
 k=next(l for l in lines if l.startswith('|')).strip('| ').replace(' ','').split('|')
 rows=[]
 for line in lines:
  if not line.strip() or line[0] in '|\\':continue
  assert len(k)==len(line.split())
  x=dict(zip(k,line.split()))
  if x['cc_flags'][0]!='0' or x['ph_qual'][0]!='A' or int(x['nb'])!=1 or int(x['qual_frame'])<5 or x.get('moon_masked','00')!='00' or float(x.get('qi_fact',1))<.5 or float(x['w1rchi2'])>=3:continue
  rows.append([float(x['mjd']),3600*math.cos(math.radians(dec))*(float(x['ra'])-ra),3600*(float(x['dec'])-dec),float(x['w1mpro'])])
 groups=[]
 for r in sorted(rows):
  if not groups or r[0]-groups[-1][-1][0]>12:groups.append([])
  groups[-1].append(r)
 return np.array([list(np.median(a,axis=0))+[len(a)] for a in groups if len(a)>=5])
a,d=38.61592679761,-4.90868280216
t=visits('neowise_1107.tbl',a,d)
ref=visits('control0.tbl',38.60137290889183,-4.917757322461509)
old=visits('1107_2010.tbl',a,d)
mu=np.array([.085757,-.035757]);refmu=np.array([.01392952459,-.00842888374])
def yr(v):return (v[:,0,None]-57388.5)/365.25
def fit(v,pm):
 u=yr(v);m=v[:,1:3]
 design=np.column_stack([u,np.ones(len(v)),np.cos(2*np.pi*(v[:,0]-56679)/365.25)])
 train=~((v[:,0]>56800)&(v[:,0]<57650))
 coeff=np.linalg.lstsq(design[train],m[train],rcond=None)[0]
 print('visits,fit size',len(v),sum(train),'motion arcsec/yr',coeff[0],'Gaia',pm)
 for test in [pm,np.zeros(2)]:
  res=m-u*test
  nuisance=np.linalg.lstsq(design[train,1:],res[train],rcond=None)[0]
  err=res-design[:,1:]@nuisance
  print('rms arcsec, nonflare, flare',*[np.sqrt(np.mean(np.sum(err[b]**2,axis=1))) for b in [train,~train]])
 for i in np.where(~train)[0]:
  print(round(v[i,0],2),'absolute separation from Gaia trajectory',np.linalg.norm(m[i]-u[i]*pm),'empirical residual',np.linalg.norm(m[i]-design[i]@coeff))
 print('leave one out range',np.percentile([np.linalg.lstsq(design[b],m[b],rcond=None)[0][0] for b in [train&(np.arange(len(v))!=i) for i in np.where(train)[0]]],[0,100],axis=0))
print('Target');fit(t,mu)
print('Field A');fit(ref,refmu)
print('2010',old,old[:,1:3]-yr(old)*mu)
for file,v in [('track.csv',t),('field.csv',ref)]:
 np.savetxt(P/file,v,delimiter=',',header='mjd,east_arcsec,north_arcsec,w1,n',comments='',fmt='%.7f')

# Blend model in a common WISE frame. Baseline at Gaia position, all variable light at a fixed sky point.
u=yr(t);c=np.cos(2*np.pi*(t[:,0]-56679)/365.25)
train=(t[:,0]<56800)|(t[:,0]>57650)
X=np.column_stack((np.ones(len(t)),c))
m=t[:,1:3]
r=m-u*mu-X@np.linalg.lstsq(X[train],(m-u*mu)[train],rcond=None)[0]
print('blend test: baseline, RMS moving vs stationary flare (arcsec), best stationary location relative to 2016')
for base in [13.9,14.1,14.3]:
 f=1-10**(.4*(t[~train,3,None]-base))
 loc=np.linalg.lstsq(f,r[~train]+f*u[~train]*mu,rcond=None)[0]
 diff=r[~train]-f*(loc-u[~train]*mu)
 print(base,np.sqrt(np.mean(np.sum(r[~train]**2,axis=1))),np.sqrt(np.mean(np.sum(diff**2,axis=1))),loc)
 print('centroid residuals',np.round(r[~train],4))
