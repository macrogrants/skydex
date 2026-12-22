"""Plot the actual TESS pixels as binned matched-profile photometry. Run from package root."""
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from astropy.time import Time
from pathlib import Path
import pandas as pd
from PIL import Image
import io
data = pd.read_csv(Path(__file__).with_name('lp')/'profiles.csv')
P = 34.42291
ink='#102c40';gray='#425e70';teal='#006f67';rust='#b14319';line='#cddee4'
plt.rcParams.update({'font.size':11,'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':gray,'xtick.color':gray,'ytick.color':gray,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':line,'xtick.major.size':0,'ytick.major.size':0})
fig=plt.figure(figsize=(13.5,8.8))
def note(x,y,s,size=12,weight='normal',c=gray,ha='left'):fig.text(x,y,s,color=c,weight=weight,size=size,ha=ha)
note(.045,.943,'LP 588-14    /    TIC 35665763',12,'bold',teal)
note(.955,.943,'PAN ARABICA SYSTEMS     •     20 DEC 2026',10,'bold',gray,'right')
note(.045,.878,'Two kinds of dips repeat every 34.423 days',24,'bold',ink)
note(.045,.829,'The shallow windows fall 16.09 days after the deep ones. Each row shows a different TESS observing window.',13)
for i,(lst,ep,color,title,scale,dur) in enumerate([
 ([(3,-53),(70,0),(97,21),(97,22)],3230.53658,teal,'Four deep dips',20,2.5),
 ([(3,-53),(42,-22),(43,-21),(70,0),(97,22),(108,32)],3212.20344784,rust,'Six shallow dips',2,3.25)]):
 left=.045+i*.475
 note(left,.754,title,16,'bold',color)
 note(left+.425,.754,'Bar shows '+str(scale)+'% loss',11,'bold',ink,'right')
 ax=fig.add_axes([left,.213,.435,.50])
 ax.axvspan(-dur/2,dur/2,color=color,alpha=.052,lw=0)
 ax.axvline(0,color=color,lw=.85,ls='--',alpha=.48)
 for j,(s,k) in enumerate(lst):
  mid=ep+P*k
  u=data[(data.series==['deep','shallow'][i])&(data.sector==s)&(data.cycle==k)]
  x=u.hours.to_numpy()+24*((3212.21230 if i else 3230.53624)-ep)
  lost=u.loss_percent.to_numpy()
  b=np.arange(-4.16666667,4.18,1/3)
  B=np.array([(x[q].mean(),lost[q].mean()) for a,c in zip(b[:-1],b[1:]) if (q:=(x>=a)&(x<c)).any()])
  dy=1/len(lst); yy=1-dy*(j+.30)
  size=.48*dy
  ax.hlines(yy,-4.25,4.25,color=line,lw=1.1)
  ax.scatter(B[:,0],yy-B[:,1]/scale*size,s=19 if i else 24,c=color,lw=0,zorder=4)
  label=Time(2457000,mid,format='jd',scale='tdb').strftime('%b %Y')
  ax.text(-4.52,yy-.14*dy,label+'\n'+'Sector '+str(s),ha='right',va='center',color=ink,fontsize=10.2,linespacing=1.32)
  ax.vlines(4.45,yy-size,yy,lw=1.6,color=ink)
  print(s,mid,round(min(B[:,1]),2),round(max(B[:,1]),2))
 ax.set_xlim(-7.25,4.75);ax.set_xticks([-4,-2,0,2,4]);ax.set_ylim(-.015,1.01);ax.set_yticks([])
 ax.set_xlabel('Hours from reference time',color=ink,labelpad=7)
note(.045,.105,'Each panel uses its own brightness scale. Shading guides the eye. Points are averages in 20-minute bins.',11,'normal',ink)
note(.045,.069,'Sector 3 is sparsely sampled. In Sector 70 the position of the shallow dip is uncertain. Each row uses a local baseline.',10.6)
note(.045,.029,'NASA TESS via MAST TESScut   /   2023 dip reported by Yuvraj Fowdar   /   Timing clue from TESS-SPOC   /   New analysis by Pan Arabica Systems',9.4)
out = io.BytesIO()
fig.savefig(out,format='png',dpi=120)
Image.open(out).convert('RGB').save('lp.webp',method=6,quality=89)
