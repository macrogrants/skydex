from pathlib import Path
import numpy as np, itertools,csv,sys,hashlib
from astropy.io import fits
from astropy.cosmology import FlatLambdaCDM
from scipy.spatial import cKDTree
from collections import defaultdict
C=299792.458
N=100000
grid=np.linspace(.799,3.501,5001)
da=FlatLambdaCDM(H0=70,Om0=.3).angular_diameter_distance(grid).value*1000/206264.806247
assert da.min()*32>220
def dv(a,b):return C*np.abs(a-b)/(1+(a+b)/2)
def dist(z,ang):
 return np.maximum.reduce([np.interp((z[...,i]+z[...,j])*.5,grid,da)*ang[...,k] for k,(i,j) in enumerate([(0,1),(0,2),(1,2)])])
def score(z,ang):
 v=dv(z.min(axis=-1),z.max(axis=-1));r=dist(z,ang)
 return (r<=220)&(v<=940),(r<=220)&(v<=1500),(ang.max(axis=-1)<=30)&(v<=1500)
def data(path):
 with open(path,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='a65604303cc29af8865db9193a23934b2540591b16c5afd2a4bea2d61464aef4'
 d=fits.getdata(path)
 zz=d['Z'];err=d['ZERR']*C/(1+zz)
 good=(zz>=.8)&(zz<=3.5)&(err>0)&(err<500)&(d['SPECTYPE']=='QSO')&(d['COADD_FIBERSTATUS']==0)&(d['ZWARN']==0)
 inds=np.flatnonzero(good);inds=inds[np.argsort(err[inds],kind='stable')]
 s=inds[np.unique(d['TARGETID'][inds],return_index=True)[1]]
 assert len(s)==1395883
 vals=lambda k:d[k][s].astype(float)
 return vals('TARGET_RA'),vals('TARGET_DEC'),vals('Z'),d['TARGETID'][s].astype('i8'),22.5-2.5*np.log10(np.maximum(vals('FLUX_R'),.001)),(d['SURVEY'][s]=='main')&(d['PROGRAM'][s]=='dark')
def triangles(ra,dec):
 a,b=np.deg2rad(ra),np.deg2rad(dec)
 pos=np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)]).T.copy()
 i,j=cKDTree(pos).query_pairs(2*np.sin(np.deg2rad(32/7200)),output_type='ndarray').T
 ss=np.rad2deg(2*np.arcsin(np.linalg.norm(pos[i]-pos[j],axis=1)/2))*3600
 adj=defaultdict(dict)
 for x,y,r in zip(i,j,ss):
  if r>=5:adj[x][y]=r
 t=[];s=[]
 for x,vs in list(adj.items()):
  for y in vs:
   for q in vs.keys() & adj.get(y,{}).keys():
    t.append([x,y,q]);s.append([vs[y],vs[q],adj[y][q]])
 return np.array(t,dtype=int).reshape(-1,3),np.array(s).reshape(-1,3)
def save(name,records):
 with open(name+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=records[0].keys());w.writeheader();w.writerows(records)
def counts(name,ra,dec,z):
 t,ang=triangles(ra,dec)
 s=score(z[t],ang)
 row=dict(survey=name,sources=len(z),sky30=int((ang.max(axis=1)<=30).sum()),compact940=s[0].sum(),compact1500=s[1].sum(),angular1500=s[2].sum())
 print(row,flush=True);return row,t,ang
def main(path,mock):
 ra,dec,z,tid,mag,main=data(path)
 r,t,ang=counts('DESI all',ra,dec,z)
 assert r['sky30']==84 and r['angular1500']==3
 np.savez_compressed('sky.npz',ra=ra,dec=dec,z=z,tid=tid,mag=mag,main=main,t=t,ang=ang)
 cut=z<2.1
 rows=[r,counts('DESI z < 2.1',ra[cut],dec[cut],z[cut])[0]]
 for k in [0,1]:
  cat=[]
  for cap in ('NGC','SGC'):
   fn=f'mock{k}_QSO_complete_{cap}_clustering.dat.fits'
   with open(Path(mock)/fn,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest() in Path('mock.log').read_text()
   d=fits.getdata(Path(mock)/fn)
   cat.append(np.array([d[s].astype(float) for s in ('RA','DEC','Z')]))
  rows.append(counts(f'Abacus complete {k}',*np.hstack(cat))[0])
 save('lightcones',rows)
if __name__=='__main__':main(*sys.argv[1:])
