from test import *
import pandas as pd
from astropy.coordinates import SkyCoord,EarthLocation
from astropy.utils import iers
iers.conf.auto_download=False
def template(t,f,g):
 a=t[:,None]*np.array([f,2*f,3*f,4*f,g])*2*np.pi
 return np.column_stack([np.sin(a),np.cos(a)])
for k,idpart,ps,ra,dec in [('czev','054829','czev1667',87.12292,29.79228),('close','040137','j040137',60.40522,58.47299)]:
 _,f,g,phi=targets[k]
 z=pd.read_csv(next((root.parent/'ds').glob('*'+idpart+'*csv')))
 z=z[(z.filtercode=='zr')&(z.catflags==0)&(z.magerr<.06)&(z.magerr>0)].drop_duplicates('expid')
 b=np.linalg.lstsq(template(z.hjd.values-2456999.9992,f,g),z.mag.median()-z.mag.values,rcond=None)[0];b[[4,9]]=0
 r=pd.read_csv(root.parent/'ground'/('ps1-'+ps+'-detection.csv'))
 r=r[(r.psfFlux>30*r.psfFluxErr)&(r.psfFluxErr>0)&(r.psfQf>=.9)&((r.infoFlag&(8+16+128+1024+2048+4096+65536+131072))==0)&((r.infoFlag2&64)==0)].drop_duplicates('imageID')
 r=r.groupby('filterID').filter(lambda q:len(q)>=6)
 time=Time(r.obsTime.values,format='mjd',scale='tai',location=EarthLocation.from_geodetic(-156.257,20.707,3055))
 t=(time.tdb+time.light_travel_time(SkyCoord(ra,dec,unit='deg'))).jd-2457000
 y=2500*np.log10(r.psfFlux.values);I=r.filterID.values;D=(I[:,None]==np.unique(I)).astype(float)
 X=np.column_stack([D,D*(template(t,f,g)@b)[:,None],template(t,f,g)[:,[4,9]]])
 for remove in [0,*np.unique(I)]:
  ok=I!=remove;A=X[ok];v=y[ok];P=np.linalg.pinv(A);B=P@v;err=np.std(v-A@B,ddof=np.linalg.matrix_rank(A))
  u=np.array([np.cos(2*np.pi*phi),np.sin(2*np.pi*phi)])
  print(k,len(v),'omit',remove,'primary scales',B[D.shape[1]:-2].round(1),'rms',round(err,2),'projected',round(u@B[-2:],2),'+-',round(err*np.linalg.norm(u@P[-2:]),2),'phase',round(np.arctan2(*B[-2:][::-1])/(2*np.pi),3))
