import csv,numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates,spline_filter
from scipy.optimize import least_squares
from pathlib import Path
import json, hashlib, sys
base=Path(__file__).resolve().parent
data={r['source_id']:r for r in csv.DictReader((base/'stars.csv').open())}
stars=[data[i] for i in ['3078230858072354432','3078230862366830848','3078230931087078016']]
def col(k):return np.array([float(r[k]) for r in stars])
plx=col('parallax');err=col('parallax_error')
p=np.average(plx,weights=err**-2)
dist=1000/p
print('pc, chi2',dist,sum(((plx-p)/err)**2))
x=(col('ra')-col('ra')[0])*3600*np.cos(np.radians(col('dec')[0]))
y=(col('dec')-col('dec')[0])*3600
for w,m in [(np.array([-1,1,0]),.795),(np.array([-.2/.795,-.595/.795,1]),1.455)]:
 sep=np.hypot(w@x,w@y)
 speed=4.74047*np.hypot(w@col('pmra'),w@col('pmdec'))/p
 print('arcsec, AU, km/s, max escape km/s',sep,sep*dist,speed,np.sqrt(1774*m/(sep*dist)))
print('PA',np.degrees(np.arctan2(x[1],y[1]))%360)
import subprocess
subprocess.run([sys.executable,str(base/'motion.py')],check=True)
if len(sys.argv)==1:
 print('For imaging, supply the FITS file listed in inputs.json as the first argument.')
 sys.exit()
image=Path(sys.argv[1])
if hashlib.sha256(image.read_bytes()).hexdigest()!=json.loads((base/'inputs.json').read_text())['image']['sha256']:
 raise ValueError('Image hash changed. Verify survey version before comparison.')
refs=[r for r in csv.DictReader((base/'field.csv').open()) if r['ruwe'] and float(r['phot_g_mean_mag'])<19.1 and float(r['phot_g_mean_mag'])>17 and float(r['ruwe'])<1.2 and abs(float(r['dec'])-.303153)<.027 and abs(float(r['ra'])-129.361335)<.027 and abs(float(r['dec'])-.303153)<.027]
refs.sort(key=lambda r:abs(float(r['ra'])-129.361335))
Y,X=np.mgrid[-9:10,-9:10]
def fit(a,b,s):
 t=a[8:-8,8:-8];p=spline_filter(b)
 def ps(x,y):return map_coordinates(p,[Y+17-y,X+17-x],order=3,prefilter=False)
 def res(z):
  x,y,f,c=z[:4];r=t-f*ps(x,y)-c
  if len(z)>4:r-=f*z[6]*ps(x+z[4],y+z[5])
  return r.ravel()
 one=least_squares(res,[0,0,1,0],bounds=([-6,-6,0,-1],[6,6,4,1]))
 best=min((least_squares(res,[*one.x,4*np.cos(k),4*np.sin(k),.2],bounds=([-7,-7,0,-1,-6,-6,0],[7,7,4,1,6,6,1]),max_nfev=70) for k in np.arange(0,6.28,1.0472)),key=lambda a:a.cost)
 x,y,q=best.x[4:]
 return np.round([-x*s,y*s,np.hypot(x,y)*s,q,1-best.cost/one.cost,np.sqrt(2*one.cost/361),np.sqrt(2*best.cost/361)],4)
import io
out=io.StringIO();w=csv.writer(out);w.writerow('band target template east north sep ratio fraction_SSE_removed rms1 rms2'.split())
for band in ['Hr','Hg','Hz']:
 ls=band[0]=='H';s=.168 if ls else .25
 im,h=fits.getdata(image,header=True)
 if ls:im=im['grz'.index(band[1])]
 sky=WCS(h).celestial
 stamps=[]
 for r in refs:
  x,y=np.rint(sky.all_world2pix([[float(r['ra']),float(r['dec'])]],0)[0]).astype(int)
  b=im[y-17:y+18,x-17:x+18].astype(float)
  b-=np.nanmedian(b);b/=np.nanmax(b[12:23,12:23]);stamps.append(b)
 for i,a in enumerate(stamps):
  for j,b in enumerate(stamps):
   if (i and j!=1 and j!=2) or j==0 or j==i or not np.isfinite(a+b).all():continue
   z=fit(a,b,s);w.writerow([band,i,j,*z])
   if i==0:print(band,i,j,z)
 out.flush()
print([r['source_id'] for r in refs])

out.seek(0)
actual=list(csv.DictReader(out))
expected=list(csv.DictReader((base/'fits.csv').open()))
assert len(actual)==len(expected)
for a,b in zip(actual,expected):
 assert (a['band'],a['target'],a['template'])==(b['band'],b['target'],b['template'])
 if a['target']=='0' and a['band']!='Hz':
  assert abs(float(a['sep'])-float(b['sep']))<.002
print('Verified target separations, g and r.')
