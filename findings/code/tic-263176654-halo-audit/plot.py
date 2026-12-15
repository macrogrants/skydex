import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from velocities import read,fit,T,P
root=Path.cwd()
import os
os.chdir('tess' if Path('tess').is_dir() else 'eclipses')
sys.path.insert(0,str(Path.cwd()))
from timing import event_data
n,x,y,c,s=event_data(0)
os.chdir(root)
fig,(a,b)=plt.subplots(1,2,figsize=(10.8,4.55),gridspec_kw={'width_ratios':[1.16,1]})
fig.subplots_adjust(left=.082,right=.977,bottom=.21,top=.75,wspace=.29)
ink='#14283c';blue='#216899';red='#b34728'
for ax in (a,b):
 ax.spines[['top','right','left']].set_visible(False)
 ax.spines['bottom'].set_color('#aab5be')
 ax.tick_params(colors=ink,length=0,pad=7)
 ax.grid(axis='y',color='#dae1e6',lw=.7)
 ax.axvline(0,color='#656565',ls=':',lw=1.2)
 ax.set_axisbelow(True)
t,v,err=read('rv.csv');phase=((t-T)/P+.25)%1-.25
grid=np.linspace(-.25,.75,250)
for mask,color,label in [(np.arange(len(t))<25,blue,'First 25 visits'),(np.arange(len(t))>=25,red,'Last 18 visits')]:
 z=fit(t[mask],v[mask],err[mask])[0]
 a.plot(grid,z[0]+z[1]*np.sin(grid*2*np.pi)+z[2]*np.cos(grid*2*np.pi),color=color,lw=1.6)
 for lo in np.arange(-.25,.75,.125):
  i=mask&(phase>=lo)&(phase<lo+.125)
  if i.any():
   w=err[i]**-2
   a.errorbar(np.average(phase[i],weights=w),np.average(v[i],weights=w),yerr=1/np.sqrt(w.sum()),fmt='o',color=color,ms=5,ecolor=color,capsize=2)
 a.scatter([],[],color=color,s=20,label=label)
for mask,color,label in [(s<=55,blue,'Early sectors'),(s>55,red,'Later sectors')]:
 xx=np.arange(-1.375,1.4,.25)
 yy=np.array([np.median(y[mask&(abs(x-r)<.125)]) for r in xx])
 b.plot(xx,yy/1000,'o-',color=color,label=label,lw=1.6,ms=5)
a.set(xlabel='Orbital phase from the TESS dip',ylabel='Radial velocity (km/s)',xticks=[-.25,0,.25,.5,.75],ylim=(193,291))
b.set(xlabel='Hours from predicted eclipse',ylabel='Light lost (parts per thousand)',xticks=[-1.25,-.625,0,.625,1.25])
for ax,title in [(a,'Gaia   /   stellar motion'),(b,'TESS   /   eclipse profile')]:
 ax.set_title(title,loc='left',fontsize=12,color=ink,pad=10,fontweight='bold')
 ax.legend(frameon=False,loc='upper center',ncol=2,bbox_to_anchor=(.5,-.20),fontsize=9)
fig.text(.04,.91,'TIC 263176654    |    A 5.104-day stellar orbit',color=ink,fontsize=17,fontweight='bold')
fig.savefig('audit.png',dpi=135)
