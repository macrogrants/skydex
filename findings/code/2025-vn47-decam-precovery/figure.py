"""Make a finder plate and timeline from the tabulated cutouts and astrometry."""
import numpy as np,pandas as pd,matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.ndimage import gaussian_filter
from math import sqrt
from astropy.time import Time
from pathlib import Path
bg='#09172a';teal='#58e2d3';gold='#ffc470';ink='#f2f7ff';light='#b0c6df'
cmap=LinearSegmentedColormap.from_list('sky',['#050c1b','#152e4b','#548aa7','#aeebee','#f4fff7'])
fig=plt.figure(figsize=(9,6.2),facecolor=bg)
def txt(x,y,s,sz,col=ink,weight='normal',**kw):fig.text(x,y,s,color=col,fontsize=sz,fontweight=weight,**kw)
txt(.059,.913,'2025 VN47',24,weight='bold')
txt(.94,.923,'DECam  /  Rubin',12,light,ha='right')
txt(.059,.855,'Earlier images extend the orbit record to 12.36 years',16,teal)
d=pd.read_csv('fit.csv')
st=np.loadtxt('stamps.csv',delimiter=',').reshape(4,45,45)
for j,(date,im) in enumerate(zip(['03 Jul 2014  ·  07:26','03 Jul 2014  ·  08:40','03 Jul 2014  ·  10:16','19 Aug 2015  ·  04:26'],st)):
 x=.06+.224*j
 ax=fig.add_axes([x,.492,.205,.302]);ax.imshow(gaussian_filter(im,.9),cmap=cmap,vmin=-.68,vmax=2.15,origin='lower')
 for ex,ey in [(1,0),(0,1)]:
  for q in [-1,1]:
   z=np.array([6.7,10.5])*q
   ax.plot(22+z*ex,22+z*ey,color=gold,lw=1.4)
 ax.axis('off')
 txt(x,.465,date,9,ink)
txt(.06,.411,'Gold marks show predictions from later years. Each square spans about 12 arcseconds.',10,light)
ax=fig.add_axes([.075,.162,.85,.152],facecolor=bg)
for k,y,col in [('W84',1,teal),('X05',0,gold)]:
 x=Time(d.loc[d.site==k,'mjd'].to_numpy(),format='mjd').decimalyear
 ax.hlines(y,2014,2027,color='#29425f',lw=.8)
 ax.scatter(x,x*0+y,s=40,c=col,edgecolors=bg,lw=.5,zorder=3)
ax.set_xlim(2013.93,2027);ax.set_ylim(-.55,1.55)
ax.set_yticks([]);ax.set_xticks(np.arange(2014,2027,2));ax.tick_params(colors=light,labelsize=10,length=0)
for spine in ax.spines.values():spine.set_visible(False)
txt(.06,.343,'●  17 earlier DECam positions',11,teal,'bold')
txt(.94,.343,'●  18 Rubin positions',11,gold,'bold',ha='right')
txt(.06,.047,'NOIRLab, MPC and Gaia DR3',9,light)
txt(.94,.047,'Wentao Li    /    22 Dec 2026',9,light,ha='right')
p=Path('../../assets/2025-vn47-decam-precovery/evidence.png');p.parent.mkdir(exist_ok=True,parents=True)
fig.savefig(p,dpi=130)
