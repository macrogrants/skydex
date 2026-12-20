"""Regenerate the two Skydex plots from survey arrays with python plot.py CACHE [--download].
Needs Python 3.11+, NumPy, Astropy, SciPy and Matplotlib. Allow ~670 MB for four public files.
"""
import csv,sys,hashlib,urllib.request
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter
from matplotlib.patches import Circle
import matplotlib.patheffects as fx
base=Path(__file__).resolve().parent
out=base.parents[1]/'assets'/'j1013-0148'
out.mkdir(parents=True,exist_ok=True)
cache=Path(sys.argv[1]);cache.mkdir(exist_ok=True,parents=True)
def read(name):
 with (base/name).open() as f:return list(csv.DictReader(f))
def obtain(r):
 path=cache/r['file']
 if '--download' in sys.argv and not path.exists():urllib.request.urlretrieve(r['url'],path)
 with path.open('rb') as f:
  if hashlib.file_digest(f,'sha256').hexdigest()!=r['sha256']:raise ValueError(f'Check source version for {path}')
 return path
rows=read('redshifts.csv')
ra,dec=np.array([[float(r['ra']),float(r['dec'])] for r in rows]).T
colors=['#5cf1dc','#ffc469','#e6a0ff']
bg,fg,sub='#081523','#f3f7ff','#bbccdf'
url='https://www.legacysurvey.org/viewer/fits-cutout?ra=153.415164&dec=-1.816965&layer=ls-dr10&pixscale=0.36&size=760&bands=grz'
hsh='a4b5936d454c5a8956247768dcd74d188dad88bcd87b316a322c84845e78ab7a'
arr,h=fits.getdata(obtain(dict(file='Q005.fits',url=url,sha256=hsh)),header=True)
w=WCS(h,naxis=2)
x,y=w.world_to_pixel_values(ra,dec)
cx,cy=w.world_to_pixel_values(ra.mean(),dec.mean())
px=abs(w.pixel_scale_matrix[0,0])*3600
signal=gaussian_filter(np.mean(arr,axis=0),.72)
fig=plt.figure(figsize=(5.12,5.12),dpi=100)
ax=fig.add_axes([0,0,1,1])
from matplotlib.colors import LinearSegmentedColormap
cmap=LinearSegmentedColormap.from_list('night',['#050a12','#112337','#435c7a','#bed7ed','#fffefa'])
ax.imshow(np.arcsinh((signal-np.median(signal))/.002),origin='lower',interpolation='nearest',cmap=cmap,vmin=-.52,vmax=3.65)
ax.set(xlim=(cx-30/px,cx+30/px),ylim=(cy-30/px,cy+30/px))
ax.axis('off')
for a,b,c,r,sign in zip(x,y,colors,rows,[1,-1,1]):
 ax.add_patch(Circle((a,b),3.1/px,fill=False,lw=1.6,edgecolor=c))
 ax.text(a,b+sign*5.45/px,r['member'],color=c,ha='center',va='center',weight='bold',fontsize=15,path_effects=[fx.withStroke(linewidth=2,foreground=bg)])
fig.savefig(out/'cutout.png')
plt.close(fig)
fig=plt.figure(figsize=(6,6),facecolor=bg,dpi=146)
def label(x,y,t,size,col=fg,bold=False,align='left'):
 fig.text(x,y,t,fontsize=size,weight='bold' if bold else 'normal',color=col,ha=align,va='center')
label(.052,.94,'J1013−0148   /   Candidate triplet',17,fg,True)
label(.052,.882,'DESI DR1    •    Three spectra near redshift 1.51',12,sub)
bins=np.arange(3640,7650,12.)
zbar=np.mean([float(r['DESI_z']) for r in rows])
for j,(r,file,c) in enumerate(zip(rows,read('association/inputs.csv'),colors)):
 num=np.zeros(len(bins)-1);den=num.copy()
 with fits.open(obtain(file)) as h:
  ix=np.flatnonzero(h['FIBERMAP'].data['TARGETID']==int(r['targetid'])).item()
  for cam in 'BRZ':
   wave=h[cam+'_WAVELENGTH'].data
   f,iv,m=(h[cam+'_'+k].data[ix] for k in ('FLUX','IVAR','MASK'))
   ok=(m==0)&np.isfinite(f)&(iv>0)
   for dest,weights in [(num,iv*f),(den,iv)]:
    dest+=np.histogram(wave[ok],bins,weights=weights[ok].astype(float))[0]
 flux=np.divide(num,den,out=np.full_like(num,np.nan),where=den>0)
 ax=fig.add_axes([.122,.643-.219*j,.827,.185],facecolor=bg)
 ax.plot((bins[1:]+bins[:-1])/2,flux,lw=1.12,c=c)
 ax.set_xlim(bins[0],bins[-1]);ax.set_yticks([]);ax.spines[:].set_visible(False)
 ax.tick_params(colors=sub,labelsize=10)
 if j<2:ax.set_xticks([])
 else:ax.set_xticks([4000,5000,6000,7000])
 ax.text(-.09,.42,r['member'],transform=ax.transAxes,color=c,fontsize=15,weight='bold')
 ax.text(.695,.77,f"z = {float(r['DESI_z']):.5f}",transform=ax.transAxes,ha='right',fontsize=11,color=c)
 for line,l in [(1549,'C IV'),(1909,'C III]'),(2798,'Mg II')]:
  a=line*(1+zbar)
  ax.axvline(a,ls='--',color=sub,lw=.85,alpha=.58)
  if not j:ax.text(a,1.01,l,transform=ax.get_xaxis_transform(),ha='center',color=fg,fontsize=10)
label(.52,.119,'Observed wavelength (Å)',11,fg,False,'center')
label(.5,.053,'Relative flux   •   Separate vertical scales   •   12 Å bins',10,sub,False,'center')
fig.savefig(out/'spectra.png')
plt.close(fig)
for name in ('cutout.png','spectra.png'):
 size=(out/name).stat().st_size
 print(name,size)
 assert size<=150000
