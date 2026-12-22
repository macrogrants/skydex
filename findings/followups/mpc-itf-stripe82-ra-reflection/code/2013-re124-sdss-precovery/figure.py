from pathlib import Path
import os
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from scipy.ndimage import gaussian_filter,shift
os.chdir(Path(__file__).resolve().parent)
d=pd.read_csv('measure.csv')
pix=np.loadtxt('stamps.csv',delimiter=',').reshape(-1,19,19)
ref=pd.read_csv('registration.csv').iloc[:len(d)]
pix=np.asarray([shift(im,[-y,-x],order=3,mode='nearest') for im,(x,y) in zip(pix,ref[['dx','dy']].values)])
bg='#091a28';white='#f4fbff';teal='#78e7d6';muted='#b2c8d8';gold='#ffcb75'
fig=plt.figure(figsize=(11,8.2),dpi=130,facecolor=bg)
def text(x,y,s,size=11,color=white,weight='normal'):
 fig.text(x,y,s,color=color,fontsize=size,fontweight=weight)
text(.060,.924,'2013 RE124 before its discovery',23,weight='bold')
text(.061,.882,'SDSS Stripe 82    /    43 nights excluding both tracklets    /    Gaia DR3 registration',12,muted)
for j,year in enumerate([2005,2006,2007,0]):
 sel=(d.held&((d.year==year)|(year==0))).values
 ax=fig.add_axes([.058+.226*j,.524,.206,.276])
 im=np.median(pix[sel].reshape(-1,2,19,19).mean(1),axis=0)
 ax.imshow(gaussian_filter(im.T,.65),origin='lower',cmap='magma',vmin=-.25,vmax=1.12,interpolation='nearest')
 ax.add_patch(Circle((9,9),1/.396,fill=False,ec=teal,lw=1.2,ls='--'))
 ax.set_axis_off()
 ax.set_title(f'{year if year else "All"}    {sel.sum()//2} nights',fontsize=12,color=white)
text(.06,.48,'Each stack spans 7.5″. Dashed circles mark 1″ around the position predicted from 2013–21.',11,teal)
D=pd.read_csv('megacam.csv').query('year==2010 and nref>0').sort_values('t')
C=pd.read_csv('calibrated.csv')
def panel(b):
 ax=fig.add_axes(b,facecolor=bg)
 ax.tick_params(colors=muted,labelsize=10)
 for s in ['bottom','left']:ax.spines[s].set_color(muted)
 ax.spines[['top','right']].set_visible(False)
 ax.grid(True,ls=':',lw=.65,color=muted,alpha=.3)
 return ax
ax=panel([.09,.116,.34,.245])
a0,d0=D.ra.iloc[0],D.dec.iloc[0]
ax.plot((D.ra-a0)*3600,(D.dec-d0)*3600,color=white,lw=1.4,ls='--')
ax.scatter((D.ra_obs-a0)*3600,(D.dec_obs-d0)*3600,s=30,c=gold)
ax.set_aspect('equal',adjustable='datalim')
ax.set_xlabel('East  (arcsec)',color=muted);ax.set_ylabel('North  (arcsec)',color=muted)
text(.063,.418,'Seven CFHT positions in 2010',13,white,'bold')
text(.063,.384,'3.10″ in 74 min along the predicted track',10,gold)
ax=panel([.552,.116,.38,.245])
ax.axhline(0,color=muted,lw=1)
ax.errorbar(C.year-.08,C.east,yerr=C.bootE,fmt='o',color=teal,capsize=3)
ax.errorbar(C.year+.08,C.east-C.cfhtE,yerr=C.bootE,fmt='o',color=gold,capsize=3)
ax.set_xticks(C.year);ax.set_xlim(2004.72,2007.28);ax.set_ylim(-.8,.1)
ax.set_ylabel('East offset  (arcsec)',color=muted)
text(.518,.418,'SDSS offsets from the fitted orbit',13,white,'bold')
text(.518,.384,'Published positions only',10,teal);text(.739,.384,'After adding CFHT',10,gold)
text(.524,.046,'Bars show image sampling error only.',10,muted)
out=Path('../../assets/2013-re124-sdss-precovery/stacks.webp')
fig.savefig(out if out.parent.exists() else 'stacks.webp',pil_kwargs=dict(quality=90))
