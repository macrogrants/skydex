"""Compare independent sky estimates, truncated field stars and image differences."""
import numpy as np, csv
P=68.6264596098388
from edge_tables import light, images as read_maps
maps=read_maps()
def med(a):
 return float(np.median(a))
def shift(a,b):
 return 100*(a-b)/max(a,b)
def cosine(a,b):
 return float(a@b/np.linalg.norm(a)/np.linalg.norm(b))
def change(z):
 return shift(med(z[bright]),med(z[faint]))
def plane(im):
 return im - np.einsum('ijk,k->ij',X,np.linalg.lstsq(X[sky],im[sky],rcond=None)[0])
def centroid(a):
 return np.array([np.average(c[ap],weights=a[ap]) for c in (x,y)])
for s in [37,101]:
 d=light(s);t=d['time']
 c1=2316.552+(s==101)*26*P; c2=4103.0896-(s==37)*26*P
 shape=maps[f's{s}_fall_bright'].shape
 y,x=np.indices(shape);x0,y0=d['wcs']; dx=x-x0;dy=y-y0
 X=np.stack([dx*0+1,dx,dy,dx*dy,dx*dx,dy*dy],axis=-1)
 sep=np.sqrt(dx*dx+dy*dy);ap=sep<3.5;sky=(sep>4)&(sep<8)
 images=[]
 print('\nSector',s)
 for event,c,sign in [('fall',c1,-1),('rise',c2,1)]:
  bright=((t-c)*sign>.10)&((t-c)*sign<.22)
  faint=((t-c)*sign<-.10)&((t-c)*sign>-.22)
  print(event,'reference time',round(c,6),'n bright/faint',bright.sum(),faint.sum())
  for col in ['a25','a35','a45','quad']:
   print(col,round(change(d[col]),4),end=' ')
  print()
  if s==37:
   print('Target left, outer left',round(change(d['targetWing']),3),round(change(d['outer']),3))
   print('Control x y, median wing flux, full and left changes, target divided by wing')
   z=[]
   for k,(xc,yc) in enumerate(d['controls']):
    whole,wing=d['whole'+str(k)],d['wing'+str(k)]
    z.append(wing/np.median(wing))
    print(xc,yc,round(med(wing),2),round(change(whole),3),round(change(wing),3),round(change(d['targetWing']/wing),3))
   print('Target divided by wing ensemble',round(change(d['targetWing']/np.median(z,axis=0)),3))
  before=maps[f's{s}_{event}_bright'].astype(float)
  after=maps[f's{s}_{event}_faint'].astype(float)
  diff=plane(before-after); ref=plane(before)
  print('Image net change %',round(100*diff[ap].sum()/ref[ap].sum(),4),
        'cosine vs bright',round(cosine(ref[ap],diff[ap]),5),
        'centroid distance',round(np.linalg.norm(centroid(ref)-centroid(diff)),4),
        'local peak x,y',tuple(map(int,np.unravel_index(np.argmax(np.where(ap,diff,-np.inf)),diff.shape)[::-1])))
  print('net centroid',np.round(centroid(diff),3),'bright',np.round(centroid(ref),3))
  images.append(diff)
 print('Cosine between opposite edges',round(cosine(images[0][ap],images[1][ap]),5))
 if s==101:
  # Separate sum by detector row. A background ramp with smooth spatial gradients should largely cancel.
  for j in [14,15,16,17]:
   m=ap&(y==j)
   print('row',j,'positive net counts',*[round(im[m].sum(),2) for im in images])
  sweeps=[]
  for k,(l,h) in enumerate([(4100.,4101.3),(4112.,4113.6),(4113.65,4114.5),(4125.,4126.42)]):
   bright=(t>l)&(t<h)&(d['sky']>1450)&(d['sky']<1650)
   faint=(t>l)&(t<h)&(d['sky']>600)&(d['sky']<710)
   print('sweep',k,'n high/low',bright.sum(),faint.sum(),'t high/low',round(med(t[bright]),4),round(med(t[faint]),4),
     'differences (%)',*[round(change(d[col]),3) for col in ['a25','a35','a45','quad']])
   im=maps[f'sweep{k}_high'].astype(float)-maps[f'sweep{k}_low']
   sweeps.append(plane(im)[ap])
  print('After subtracting matched falling sky, cosine with published egress',
     round(cosine(sweeps[0]-sweeps[2],images[1][ap]),5))
  print('Net changes vs bright (%) including all matched sky alternatives',
        *[round(100*(sweeps[0]-a).sum()/ref[ap].sum(),3) for a in sweeps[1:]])
 # Fixed sampling over all other dates. Retain both orbital edges if the windows have at least ten points on both sides.
 for col in ['a25','quad']:
  values=[]
  for center in np.arange(t.min(),t.max(),.025):
   if min(abs(center-c1),abs(center-c2))<.42:continue
   bright=(t>center+.10)&(t<center+.22);faint=(t<center-.10)&(t>center-.22)
   if min(bright.sum(),faint.sum())<10:continue
   values.append((abs(change(d[col])),center))
  print('Blank timing grid',col,len(values),'99th pct',round(np.percentile([i[0] for i in values],99),4),
    'largest |change| and time',np.round(max(values),4))
