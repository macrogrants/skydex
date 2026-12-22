"""Optional full re-enumeration from the indicated catalogs, using NumPy and SciPy.
Usage: python rescan.py /path/to/all.syn /path/to/proper_catalog24.tab
Only matching frozen catalogs will be verified. This is a second implementation of the selection audit.
"""
import sys,csv,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
here=Path(__file__).parent
def metric(x,y):
 m=(x[...,0]+y[...,0])*.5
 return 29784.69183*np.sqrt((1.25*((x[...,0]-y[...,0])/m)**2+2*(x[...,1]-y[...,1])**2+2*(x[...,2]-y[...,2])**2)/m)
def scan(key,raw,sha):
 data=Path(raw)
 assert hashlib.sha256(data.read_bytes()).hexdigest()==sha,'Archive snapshot changed.'
 names=[];coords=[]
 with data.open('rb') as inn:
  for line in inn:
   if line.startswith(b'%'):continue
   q=line.split()
   if key=='AstDyS':k,a,e,i=q[0],q[2],q[3],q[4]
   else:k,a,e,i=q[-1],q[0],q[2],q[4]
   if 2.05<float(a)<3.28:
    names.append(k.decode());coords.append((float(a),float(e),float(i)))
 x=np.asarray(coords);del coords
 assert len(names)=={'AstDyS':1112020,'PDS':1209585}[key]
 # Over the selected belt this embedding lower-bounds every exact distance.
 u=x*(29784.69183/np.sqrt(3.28))*np.array([np.sqrt(1.25)/3.28,np.sqrt(2.),np.sqrt(2.)])
 tree=cKDTree(u);pairs=tree.query_pairs(12.000000001,output_type='ndarray')
 values=metric(x[pairs[:,0]],x[pairs[:,1]])
 comp={};parts={};manual={}
 for h in np.argsort(values):
  d=values[h]
  if d>12:break
  j,k=map(int,pairs[h]);a=comp.get(j,j);b=comp.get(k,k)
  if a==b:continue
  p=parts.pop(a,[a]);q=parts.pop(b,[b])
  if len(p)<len(q):a,b=b,a;p,q=q,p
  for i in q:comp[i]=a
  parts[a]=p+q
  if len(parts[a])==6:manual[tuple(sorted(parts[a]))]=d
 with (here/(key+'_comparison.csv')).open() as f:
  expected={frozenset(r['members'].split(',')):(float(r['link']),float(r['gap'])) for r in csv.DictReader(f)}
 target_ids={r['alias'] for r in list(csv.DictReader((here/(key+'.csv')).open()))[:6]}
 obs={}
 for group,L in manual.items():
  members=np.array(group)
  # Any outsider sets a safe bound. Check all candidates able to beat it.
  _,idx=tree.query(u[members[0]],k=7)
  first=next(h for h in idx if h not in group)
  upper=min(metric(x[members],x[first]))
  check=set().union(*tree.query_ball_point(u[members],upper+1.e-8))-set(group)
  choices=np.array(sorted(check))
  dist=metric(x[members,None,:],x[choices])
  G=dist.min()
  if G<=L:continue # no open interval at a tied merge
  unique=frozenset(names[i] for i in group)
  assert len(unique)==6 and unique not in obs
  obs[unique]=(L,G)
  if unique==target_ids:
   full=np.full(len(x),np.inf)
   for h in members:full=np.minimum(full,metric(x,x[h]))
   full[members]=np.inf
   outside=names[full.argmin()]
   assert abs(full.min()-G)<1.e-7
   assert outside==list(csv.DictReader((here/(key+'.csv')).open()))[6]['alias']
 assert set(obs)==set(expected)
 worst=max(max(abs(a-b) for a,b in zip(v,expected[k])) for k,v in obs.items())
 assert worst<1.e-7
 L,G=obs[frozenset(target_ids)]
 print(key,len(names),'six-member components',len(obs),'max link or gap error',worst,'nearest outsider',outside,'rank',1+sum(g/l>G/L for l,g in obs.values()))
if __name__=='__main__':
 scan('AstDyS',sys.argv[1],'8c04792fe85ce0ac9fbccdc96c0aee39ae1f19435b50c3fa6e77adafd88754e7')
 scan('PDS',sys.argv[2],'02fcb60a25daec3ac4ac33f493e37ca06464d316e0fae8034a3fa21e7aed4459')
