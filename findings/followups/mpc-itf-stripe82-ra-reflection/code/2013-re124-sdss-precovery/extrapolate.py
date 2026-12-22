from fit import *
from pathlib import Path
import io
def read_horizons(f):
 tables=[]
 for n in range(0,len(f),30):
  lines=Path(f'horizons{n}.txt').read_text().split('$$SOE')[1].split('$$EOE')[0].strip()
  t=pd.read_csv(io.StringIO(lines),header=None)
  tables.append(t)
 h=pd.concat(tables,ignore_index=True)
 assert np.max(abs(h[0].values-2400000.5-f.t.values))<1.e-7
 shift=np.column_stack([(((h[3]-f.ra+180)%360)-180)*np.cos(np.radians(f.dec)),h[4]-f.dec])*3600
 return np.column_stack([shift,h[5].values/3,h[6].values/3])
def build():
 d=obs(Path('official.txt').read_text());b=obs(Path('isolated.txt').read_text(),True)
 y=init(pd.read_csv('elements.csv').iloc[0])
 m=pd.read_csv('measure.csv')
 h=read_horizons(m)
 out=m[['run','band','year','held']].copy()
 for i,k in enumerate(['hrzE','hrzN','hrzS_E','hrzS_N']):out[k]=h[:,i]
 f=m.assign(site='705',mjd=m.t)
 cnt=d.groupby(d.mjd.astype(int)).site.transform('size').values
 opts={'published':(d,np.full(len(d),.16)),
       'night':(d,.16*np.sqrt(cnt)),
       'noold':(d[d.mjd!=d.mjd.iloc[1]],np.full(len(d)-1,.16)),
       'itf':(pd.concat([d,b]),np.r_[np.full(len(d),.16),np.full(len(b),.32)])}
 bank={}
 for label,(u,w) in opts.items():
  x,r,e,s,chi,cov=fit(y,u,w);err,J=calc(x,f)(x)
  B=J@np.linalg.cholesky(cov)
  bank[label]=(err,B)
  print(label,chi,'RMS',np.mean(r*r)**.5,'a,q',e[:2])
  for yr in [2005,2006,2007]:
   ok=(f.year==yr)&f.held; A=B[ok].mean(axis=0)
   print(yr,'pred shift',err[ok].mean(axis=0),'sigma',np.sqrt((A*A).sum(1)),'corr',np.corrcoef(A)[0,1])
  if label=='published':pd.concat([d,pd.DataFrame(-r,columns=['obsE','obsN'])],axis=1).to_csv('postfit.csv',index=False)
  for i,o in enumerate('EN'):
   out[label+o]=err[:,i]
   if label in ['published','night']:
    for j in range(6):out[label+o+str(j)]=B[:,i,j]
 print('Horizons shifts and sigmas')
 print(out[out.held].groupby('year')[['hrzE','hrzN','hrzS_E','hrzS_N']].mean())
 out.to_csv('prediction.csv',index=False,float_format='%.9f')
if __name__=='__main__':build()
