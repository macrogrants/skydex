from pathlib import Path
import numpy as np,csv,json
from astropy.time import Time
root=Path(__file__).resolve().parent
targets={'czev':('3443560711847598592',10.395207776641382,12.925144925411754,-.18566),'close':('469991644075321600',10.235967370625051,10.182142407476512,.39393)}
for name,(a,b,p,q) in json.loads((root/'controls.json').read_text()).items():targets[name]=(None,1/p,1/q,None)
def data(name,band='G',loose=False):
 lines=[s for s in (root/(name+'.tsv')).read_text().splitlines() if s.strip() and not s.startswith('#')]
 if not lines:return None
 rows=list(csv.DictReader(lines[:1]+lines[3:],delimiter='\t'))
 ids=set(r['Source'].strip() for r in rows)
 assert len(ids)==1 and (targets[name][0] is None or targets[name][0] in ids) and len(rows)<1000
 valid=[r for r in rows if r[band+'mag'].strip() and r['Time'+band].strip() and (loose or (r[band+'rVFlag']=='0' and (int(r['NG'])>=5 if band=='G' else r[band+'rFlag']=='0')))]
 t=Time([2455197.5+float(r['Time'+band]) for r in valid],format='jd',scale='tcb').tdb.jd-2457000
 return t,-1000*np.array([float(r[band+'mag']) for r in valid]),ids.pop()
def calc(t,y,f,g,phi,h=3,sim=True):
 y=y-y.mean();d=np.floor(t).astype(int);days=np.unique(d)
 w=2*np.pi*t[:,None]*np.arange(1,h+1)*f
 A=np.column_stack([np.ones(len(t)),np.sin(w),np.cos(w)])
 S=np.stack([np.sin(2*np.pi*g*t),np.cos(2*np.pi*g*t)],1)
 X=np.column_stack([A,S]);P=np.linalg.pinv(X);B=P@y;e=y-X@B;C=P@P.T*(e@e)/(len(y)-len(B))
 amp=np.linalg.norm(B[-2:]);unit=B[-2:]/amp;err=np.sqrt(unit@C[-2:,-2:]@unit)
 phase=np.arctan2(*B[-2:][::-1])/(2*np.pi)
 a=2*np.pi*(phi if phi!=None else phase);v=np.array([np.cos(a),np.sin(a)])
 def drop(k):
  idx=d!=k;return v@np.linalg.lstsq(X[idx],y[idx],rcond=None)[0][-2:]
 p=None
 if sim:
  r=y-A@np.linalg.lstsq(A,y,rcond=None)[0]
  con=np.stack([P[-2:,d==k]@r[d==k] for k in days])
  rng=np.random.default_rng(41329)
  null=rng.choice([-1.,1.],(50000,len(days)))@con
  p=(1+(np.linalg.norm(null,axis=1)>=amp-1e-9).sum())/50001
 return dict(n=len(t),days=len(days),primary=np.hypot(B[1],B[h+1]),amp=amp,err=err,sn=amp/err,phase=phase,offset=None if phi is None else (phase-phi+.5)%1-.5,min_drop=min(map(drop,days)),p=p)
if __name__=='__main__':
 rows=[]
 for name,(_,f,g,phi) in targets.items():
  for mode in ['G','BP','RP','loose','h2','h4','daily']:
   dat=data(name,mode if mode in ['BP','RP'] else 'G',mode=='loose')
   if dat is None:print(name,'no rows');break
   t,y,sid=dat
   if mode=='daily':
    ii=np.unique(np.floor(t),return_index=True)[1];t,y=t[ii],y[ii]
   if len(t)<18 or len(np.unique(np.floor(t)))<8:print(name,mode,'insufficient',len(t));continue
   row=dict(name=name,id=sid,mode=mode,**calc(t,y,f,g,phi,{'h2':2,'h4':4}.get(mode,3)))
   rows.append(row)
   if mode=='G' or phi!=None:print(name,mode,*[round(float(row[k]),5) if row[k]!=None else '-' for k in ['n','days','primary','amp','err','sn','phase','offset','min_drop','p']])
 with (root/'scores.csv').open('w',newline='') as out:
  w=csv.DictWriter(out,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
