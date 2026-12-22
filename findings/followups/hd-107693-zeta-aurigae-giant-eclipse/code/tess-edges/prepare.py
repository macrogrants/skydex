"""Optional TESS archive reduction. Run with the path to a local cache of the two TESScut ZIPs."""
from edge_tables import save,save_maps
from pathlib import Path
from hashlib import sha256
import io, sys, csv
from zipfile import ZipFile
import numpy as np
from scipy.ndimage import maximum_filter
from astropy.io import fits
from astropy.wcs import WCS
import requests
cache=Path(sys.argv[1]);cache.mkdir(exist_ok=True,parents=True)
refs=[]; maps={}
for s,url in [(37,'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=185.739246&dec=-44.399762&y=101&x=21&sector=37'),
 (101,'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=185.687933&dec=-44.380779&y=31&x=31&sector=101')]:
 p=cache/f'tess{s}.zip'
 if not p.exists():
  a=requests.get(url,timeout=180); a.raise_for_status(); p.write_bytes(a.content)
 with ZipFile(p) as z:
  raw=z.read(next(i for i in z.namelist() if i.endswith('.fits')))
 refs.append([s,url,sha256(raw).hexdigest()])
 with fits.open(io.BytesIO(raw)) as hd:
  w=WCS(hd[2].header)
  print(s,'raw origin',hd[1].header['1CRV4P'],hd[1].header['2CRV4P'])
  d=hd[1].data; good=np.isfinite(d['TIME'])&(d['QUALITY']==0)
  t=d['TIME'][good].astype(float)
  f=d['FLUX'][good].astype(float)
  if s==37:
   assert np.max(np.abs(np.median(f[:,:,17:],axis=0)))<1
   f=f[:,:,:17]
 x0,y0=map(float,w.world_to_pixel_values(185.687933,-44.380779))
 print(s,'predicted target',x0,y0,'shape',f.shape)
 y,x=np.indices(f.shape[1:])
 r=np.hypot(x-x0,y-y0)
 out={'time':t,'wcs':np.array([x0,y0])}
 sky=np.median(f[:,(r>=4.5)&(r<6)],axis=1)
 out['sky']=sky.astype('f')
 for rad in [2.5,3.5,4.5]:
  ap=(r<rad)
  out[f'a{int(10*rad)}']=(np.sum(f[:,ap],axis=1)-ap.sum()*sky).astype('f')
 # Independent extraction using a quadratic surface on the differenced local sky.
 br=(r>4)&(r<8)
 dx=x-x0; dy=y-y0; design=np.stack([dx*0+1,dx,dy,dx*dy,dx*dx,dy*dy],axis=-1)
 q=np.linalg.lstsq(design[br],f[:,br].T,rcond=None)[0]
 out['quad']=(f[:,r<2.5].sum(axis=1)-design[r<2.5].sum(axis=0)@q).astype('f')
 if s==37:
  # First 800 samples happen long before either edge.
  im=np.median(f[:800],axis=0)
  candidates=(maximum_filter(im,size=5)==im)&(im>500)&(x>=3)&(x<=14)&(y>=3)&(y<=97)&(r>5)
  coords=np.array(sorted([(j,i) for j,i in zip(*np.where(candidates))],key=lambda u:-im[u]))
  out['controls']=coords[:,::-1]; print('controls',out['controls'])
  for k,(yc,xc) in enumerate(coords):
   sep=np.hypot(x-xc,y-yc); b=np.median(f[:,(sep>3)&(sep<4.5)],axis=1)
   for name,ap in [('whole',sep<2.6),('wing',(sep<2.6)&(x<xc))]:
    out[f'{name}{k}']=(f[:,ap].sum(axis=1)-b*ap.sum()).astype('f')
  for key,ap in [('targetWing',np.hypot(x-17,y-50)<2.6),('outer',(x<=15)&(np.hypot(x-17,y-50)<3.5))]:
   sep=np.hypot(x-17,y-50); b=np.median(f[:,(sep>3)&(sep<4.5)],axis=1)
   out[key]=(f[:,ap].sum(axis=1)-b*ap.sum()).astype('f')
 # Collapse the two windows before independently testing spatial nuisance models.
 p=68.6264596098388
 for edge,c,sign in [('fall',2316.552+26*p*(s==101),-1),('rise',4103.0896-26*p*(s==37),1)]:
  before=(t>c-.22)&(t<c-.10); after=(t>c+.10)&(t<c+.22)
  for key,mask in [('bright',before if sign==-1 else after),('faint',after if sign==-1 else before)]:
   maps[f's{s}_{edge}_{key}']=np.median(f[mask],axis=0).astype('f')
 if s==101:
  for k,(l,h) in enumerate([(4100.,4101.3),(4112.,4113.6),(4113.65,4114.5),(4125.,4126.42)]):
   for level,lo,hi in [('high',1450,1650),('low',600,710)]:
    sel=(t>l)&(t<h)&(sky>lo)&(sky<hi)
    maps[f'sweep{k}_{level}']=np.median(f[sel]-sky[sel,None,None],axis=0).astype('f')
 save(s,out)
save_maps(maps)
with open(Path(__file__).resolve().parent/'inputs.csv','w',newline='') as fd:
 c=csv.writer(fd); c.writerow(['sector','url','sha256_raw_fits']); c.writerows(refs)
