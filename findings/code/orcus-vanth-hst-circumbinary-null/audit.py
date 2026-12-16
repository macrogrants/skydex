from twist import *
from astropy.io import fits
from pathlib import Path
import hashlib
r=np.hypot(x,y)
for k in range(len(glob.glob('visit?.npz'))):
 h=np.load('visit%d.npz'%k);mask=(r<358)&(r>18);n=h['n'][mask]
 print(k,'masked fraction',np.mean(n<3),'full',np.mean(n==8),'median time',h['info'][:,5].mean(),'exposure count',len(h['info']))
if len(sys.argv)>1:
 urls=Path('manifest.txt').read_text().splitlines();assert len(urls)==len(set(urls))==48
 with open('inputs.sha256','x') as out:
  for url in urls:
   name=url.split('/')[-1];p=Path(name)
   with fits.open(p,checksum=True) as h:
    h.verify('exception');assert h[0].header['ROOTNAME']==name[:9] and h[1].data.shape==(1024,1024)
   print(hashlib.sha256(p.read_bytes()).hexdigest(),name,file=out)
 print('Verified 48 FITS structures and generated hashes')
