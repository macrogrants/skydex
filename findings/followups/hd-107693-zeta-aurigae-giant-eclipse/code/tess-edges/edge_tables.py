"""Read and write decimal tables without rounding single-precision reduced fluxes."""
import numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
def save(s,d):
 cols=[k for k in d if k not in ('wcs','controls')]
 # Preserve WCS, coordinates of comparison sources and masks explicitly.
 np.savetxt(HERE/f'positions{s}.csv',np.array([list(d['wcs'])]+[list(a) for a in d.get('controls',[])]),delimiter=',',header='x,y',comments='',fmt='%.15g')
 fields=np.column_stack([d[k] for k in cols])
 for i,j in enumerate(range(0,len(fields),1300 if s==37 else 5000)):
  np.savetxt(HERE/f'edges{s}_{i}.csv',fields[j:j+(1300 if s==37 else 5000)],delimiter=',',header=','.join(cols),comments='',fmt=['%.16g']+['%.9g']*(len(cols)-1))
def light(s):
 p=np.loadtxt(HERE/f'positions{s}.csv',ndmin=2,delimiter=',',skiprows=1)
 d=dict(wcs=p[0],controls=p[1:].astype(int))
 chunks=sorted(HERE.glob(f'edges{s}_*.csv'))
 names=chunks[0].read_text().splitlines()[0].split(',')
 cols=np.vstack([np.loadtxt(f,delimiter=',',skiprows=1) for f in chunks])
 for k,v in zip(names,cols.T):
  d[k]=v if k=='time' else v.astype('f')
 return d
def save_maps(maps):
 for s in [37,101]:
  keys=[k for k in maps if k.startswith(f's{s}_') or (s==101 and k.startswith('sweep'))]
  v=np.column_stack([maps[k].ravel() for k in keys])
  np.savetxt(HERE/f'images{s}.csv',v,delimiter=',',fmt='%.9g',header=','.join(keys),comments='')
def images():
 m={}
 for s,shape in [(37,(101,17)),(101,(31,31))]:
  path=HERE/f'images{s}.csv'
  for k,a in zip(path.read_text().splitlines()[0].split(','),np.loadtxt(path,delimiter=',',skiprows=1).T):
   m[k]=a.reshape(shape).astype('f')
 return m
