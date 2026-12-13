from modes import *
from astropy.io import fits
from astropy.wcs import WCS
import io,zipfile
for folder,fn,f,g in [('fifth','near24',10.395207776641382,12.925144925411754),('ds','neigh',10.235967370625051,10.182142407476512)]:
 path=Path(folder+'/'+fn+'.csv')
 if path.exists():
  z=pd.read_csv(path)
  for band in ['zr','zg']:
   t,y=data(z,band)
   if len(t)>50:print(folder,band,len(t),fit(t,y,f,g)[1:])
 near=pd.read_csv(folder+'/near')
 for p in sorted(Path(folder).glob('*.zip.npz')):
  with zipfile.ZipFile(str(p)[:-4]) as z:
   with fits.open(io.BytesIO(z.read(z.namelist()[0]))) as h:
    X,Y=WCS(h[2].header).world_to_pixel_values(near.ra.values,near.dec.values)
  B=np.load(p)['B']
  y,x=np.indices((7,7));q=B[0,:49].reshape(7,7);r=B[4,:49].reshape(7,7)
  def cent(q):
   w=np.maximum((q*np.exp(-1j*np.angle(q.sum()))).real,0)**2
   return np.array([(w*x).sum(),(w*y).sum()])/w.sum()
  a,b=map(cent,[q,r]);j=0 if folder=='fifth' else 2
  print(p,'primary-secondary',np.round(b-a,3),'distance to target vs bright neighbor',np.round(np.hypot(b[0]-X[[j,1]],b[1]-Y[[j,1]]),3))

