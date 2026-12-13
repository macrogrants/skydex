import numpy as np,matplotlib.pyplot as plt
from pathlib import Path
fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
ax=axes[0]
t,m,n,z=np.loadtxt('pairedI.csv',delimiter=',').T
phase=((t+2450000-2460001.5025)/3.2485053+.2)%1-.2
for y,label,c in [(m,'01166','#096778'),(n,'Neighbor 03766','#dc7c22')]:
 ax.scatter(phase,y-np.median(y),s=10,color=c,alpha=.72,label=label)
ax.invert_yaxis();ax.legend(frameon=False);ax.set(xlabel='Orbital phase',ylabel='Dimming relative to median (mag)',title='OGLE-III  /  444 paired exposures')
ax=axes[1]
for j,(name,group) in enumerate([('2020-21',range(27,40)),('2023',[61,63,64,65,66,67,68,69]),('2024-26',[87,88,89,90,93,94,95,96,97,98])]):
 for k,(src,ph,label,c) in enumerate([('match','P','00921 primary','#94b6bd'),('match','S','00921 secondary','#c6d7da'),('target','P','01166 primary','#096778'),('target','S','01166 secondary','#dc7c22')]):
    arr=[np.atleast_1d(np.loadtxt(f'events/{src}_{s}_{ph}_0.txt')) for s in group if Path(f'events/{src}_{s}_{ph}_0.txt').exists()]
    v=np.concatenate(arr);b=np.median(v);e=1.86*np.median(abs(v-b))/np.sqrt(len(v))
    print(name,label,len(arr),sum(np.median(a)>0 for a in arr),len(v),round(b,3),round(e,3))
    ax.errorbar(j+(k-1.5)*.155,b,yerr=e,fmt='o',capsize=4,color=c,label=label if not j else None)
ax.set_xticks([0,1,2],['27–39','61, 63–69','87–90, 93–98'])
ax.set(title='TESS  /  Eclipse contrasts by sector group',ylabel='Flux deficit (electrons per second)',xlabel='Sector numbers',ylim=(-1,9))
ax.axhline(0,color='gray',lw=.8);ax.legend(ncol=2,fontsize=9,frameon=False,loc='upper center')
for a in axes:a.grid(axis='y',alpha=.2)
fig.savefig('comparison.png',dpi=125)
