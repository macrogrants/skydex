"""Local JWST NIRSpec S3D check. Supply one or more folders containing the public cubes.
Run: python check_nt33.py folder1 folder2
Requires Python 3, astropy, numpy, scipy, matplotlib. No network access.
Angles east of north. Two Gaussians of common elliptical shape are a diagnostic
of asymmetry only. No correction for wavelength-dependent PSF, dither covariance
or slice artifacts. The two bands are from the same visits.
"""
from pathlib import Path
import sys,csv
from scipy.ndimage import gaussian_filter

import numpy as np
from scipy.optimize import least_squares
from astropy.io import fits
import warnings
warnings.simplefilter('ignore')
def fit(frame):
 cy,cx=[i//2 for i in frame.shape]
 Y0,X0=np.indices(frame.shape)
 smooth=gaussian_filter(np.nan_to_num(frame,nan=0.),1.0)
 y,x=np.unravel_index(np.argmax(np.where(np.hypot(Y0-cy,X0-cx)<=7,smooth,-np.inf)),frame.shape)
 Y,X=np.indices(frame.shape)
 mask=(np.hypot(Y-y,X-x)<5.6)&np.isfinite(frame)
 bg=np.nanmedian(frame[(np.hypot(Y-y,X-x)>6)&(np.hypot(Y-y,X-x)<10)])
 t=(frame[mask]-bg)/(frame[y,x]-bg)
 xx=X[mask]-x; yy=Y[mask]-y
 def ps(q,dx,dy):
  u=(xx-q[0]-dx)/q[2];v=(yy-q[1]-dy)/q[3]
  return np.exp(-.5*(u*u+v*v+2*q[4]*u*v))
 def rr(q):
  return q[5]*(ps(q,0,0)+(q[9]*ps(q,q[7],q[8]) if len(q)>7 else 0))+q[6]-t
 b1=[-1.4,-1.4,.42,.42,-.65,.4,-.12];b2=[1.4,1.4,2,2,.65,2,.15]
 a=least_squares(rr,[0,0,1,1,0,1,0],bounds=(b1,b2),loss="soft_l1",f_scale=.04)
 sol=min([least_squares(rr,[*a.x,2.2*np.cos(phi),2.2*np.sin(phi),.12],bounds=(b1+[-4.5,-4.5,0],b2+[4.5,4.5,1]),loss="soft_l1",f_scale=.04,max_nfev=120) for phi in np.arange(8)*np.pi/4],key=lambda s:s.cost)
 q=sol.x;E,N=-q[7]*100,q[8]*100
 return [x+q[0],y+q[1],np.hypot(E,N),np.degrees(np.arctan2(E,N))%360,q[9],np.linalg.norm(a.fun)/np.linalg.norm(sol.fun),bg,frame[y,x]-bg]

files=sorted({f for base in sys.argv[1:] for f in Path(base).glob('jw*s3d.fits') if f.name.startswith(('jw02418-o124_', 'jw02418124001_', 'jw04627-o002_', 'jw04627002001_', 'jw02418-o011_', 'jw04627-o004_', 'jw04627-o005_'))})
base=Path(__file__).resolve().parent
res=[];panels=[]
for f in files:
 with fits.open(f) as hd:
  h=hd['SCI'].header;v=hd[0].header;z=hd['SCI'].data
  wave=h['CRVAL3']+(np.arange(z.shape[0])+1-h['CRPIX3'])*h['CDELT3']
  assert h['PC1_1']==-1 and h['PC2_2']==1 and abs(h['CDELT1']*3600-.1)<1e-6
  target='NT33' in v['TARGNAME']
  visit='2022' if f.name.startswith('jw02418') else '2024'
  kind='combined' if '-o' in f.name else 'individual'
  for lo,hi in [(3.4,4.1),(2.91,3.05)]:
   frame=np.nanmedian(z[(wave>=lo)&(wave<=hi)],axis=0)
   x,y,sep,pa,ratio,gain,bg,peak=fit(frame)
   res.append([f.name,v['TARGNAME'],visit,kind,lo,hi,*np.round([x,y,sep,pa,ratio,gain,h['PA_V3']],5)])
   if target and kind=='individual' and lo==3.4:panels.append((visit,frame,x,y,sep,pa,bg,peak))
   print(f.name[:25],lo,round(sep,1),round(pa,1),round(ratio,3),round(gain,3))
with (base/'measurements.csv').open('w',newline='',encoding='utf8') as out:
 w=csv.writer(out);w.writerow('product object year level um_min um_max x0 y0 sep_mas PA_deg secondary_primary rms_single_over_double PA_V3_deg'.split());w.writerows(res)
if len(panels)!=8:sys.exit('Need 8 target exposures for figure')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
fig=plt.figure(figsize=(12.8,8.1),facecolor='#0c1929')
def label(x,y,msg,color='white',sz=11,bold=False,ha='left'):
 fig.text(x,y,msg,color=color,fontsize=sz,weight='bold' if bold else 'normal',ha=ha)
label(.037,.943,'(444030) 2004 NT33     /     Candidate companion',sz=20,bold=True)
label(.037,.903,'JWST   +   NIRSpec IFU     •     3.4–4.1 μm     /     Individual S3D exposures     /     North up, east left',color='#c4d2e6')
panels.sort(key=lambda p:p[0])
assert [e[0] for e in panels]==['2022']*4+['2024']*4
for k,(yr,frame,x,y,sep,pa,bg,peak) in enumerate(panels):
 row,col=divmod(k,4);left=.038+.236*col;bottom=.525-.386*row;clr=['#70e6d2','#ffcc7d'][row]
 if col==0:label(left,bottom+.321,['2022 DEC 06    /    PID 2418     •     PRISM','2024 NOV 07    /    PID 4627     •     G395M'][row],clr,12,True)
 ax=fig.add_axes([left,bottom,.212,.302]);ax.axis('off')
 norm=np.arcsinh((frame-bg)/peak*12)/np.arcsinh(12)
 ax.imshow(norm,cmap='magma',origin='lower',vmin=-.02,vmax=1,interpolation='bilinear')
 ax.set_xlim(x-6,x+6);ax.set_ylim(y-6,y+6)
 rad=np.deg2rad(pa)
 ax.add_patch(Circle((x-sep/100*np.sin(rad),y+sep/100*np.cos(rad)),.94,fill=False,color=clr,lw=1.5))
 ax.plot([x-5.15,x-3.15],[y-5.05,y-5.05],color='white',lw=1.8)
 ax.text(x-5.15,y-4.65,'0.2″',color='white',fontsize=9)
 ax.text(x+5.25,y+4.6,f'{col+1:02d}',color=clr,ha='right',fontsize=10)
 label(left+.106,bottom-.022,f'{sep:.0f} mas     /     PA {pa:.1f}°',clr,10,True,'center')
label(.037,.063,'Circles mark fitted secondary centroids. Interpolation is for display only. The data do not establish a bound orbit.',color='#e0e8f0',sz=10)
label(.037,.032,'NASA / ESA / CSA / STScI   •   Teams of N. Pinilla-Alonso and M. E. Brown   •   Earlier candidate report by K. Thakuria (Skydex)',color='#9bb1cf',sz=9)
fig.savefig(base/'NT33.png',dpi=140);plt.close(fig)
