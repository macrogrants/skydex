import numpy as np,sys,os
from pathlib import Path
import erfa
from astropy.time import Time
sys.path.insert(0,'lib')
from jplephem.spk import SPK
sdir=Path('.')
codes={}
for line in (sdir/'sites.txt').read_text(errors='ignore').splitlines():
 try:codes[line[:3].encode()]=[float(line[a:b]) for a,b in [(4,13),(13,21),(21,30)]]
 except:pass
k=SPK.open(os.getenv('SPK','de440s.bsp'))
au=149597870.7;sec=206264.806247;mu=.000296309;light=173.14463267
def norm(a):return np.linalg.norm(a,axis=-1)
def unit(a):return a/norm(a)[...,None]
def dot(a,b):return np.sum(a*b,axis=-1)
def obs(t,site,fast=True):
 time=Time(t,format='mjd',scale='utc')
 jd=time.tdb.jd
 R,V=[(a+b).T/au for a,b in zip(k[0,3].compute_and_differentiate(jd),k[3,399].compute_and_differentiate(jd))]
 lon,cs,sn=np.array([codes[i] for i in site]).T
 l=np.radians(lon)
 r=np.stack([cs*np.cos(l),cs*np.sin(l),sn],axis=1)*6378.137/au
 c=erfa.c2t00b if fast else erfa.c2t06a
 m=c(2400000.5,jd-2400000.5,2400000.5,t,0.,0.)
 rot=lambda u:np.einsum('ijk,ij->ik',m,u)
 return R+rot(r),V+rot(np.cross([0,0,6.30038749],r))
def basis(ra,dec):
 a=np.radians(ra);b=np.radians(dec)
 return np.column_stack((np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b))),np.column_stack((-np.sin(a),np.cos(a),0*a)),np.column_stack((-np.cos(a)*np.sin(b),-np.sin(a)*np.sin(b),np.cos(b)))
