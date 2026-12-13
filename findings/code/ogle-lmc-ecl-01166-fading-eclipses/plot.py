import numpy as np
import matplotlib.pyplot as pl
from pathlib import Path
fig,ax=pl.subplots(2,1,figsize=(10,6),layout='constrained')
for key,path,color in [('III','IIIOGLE-LMC-ECL-01166.dat','#77748d'),('I','OGLE-LMC-ECL-01166I.dat','#006b78'),('V','OGLE-LMC-ECL-01166V.dat','#c45129')]:
 t,m,e=np.loadtxt(path).T
 if key=='III':t+=2450000
 q=(e>0)&(e<=.1);t,m,e=t[q],m[q],e[q]
 x=((t-2460001.5025)/3.2485053+.2)%1-.2
 print(key,len(m),len(q)-len(m))
 for label,q in [('old',t<2455287),('early',(t>2455287)&(t<2456839)),('late',t>=2456839)]:
    if not q.any():continue
    b=np.median(m[q&(abs(x)>.14)&(x<.32)]) if q.sum()>5 else np.median(m[q])
    y=m-b
    print(label,t[q].min(),t[q].max(),b,y[q].max(),sum(y[q]>.07),q.sum())
    for c in [0,.525]:
        z=q&(abs(x-c)<.018)
        if z.any(): print(c,z.sum(),np.median(y[z]),len(np.unique(np.floor(t[z]))))
    if key=='I':
        ax[1].scatter(x[q],y[q],s=11,color=color if label=='early' else '#e48b25',label='2010–14' if label=='early' else 'Mid-2014 onward',alpha=.75)
 ax[0].scatter(2000+(t-2451545)/365.25,m-np.median(m),s=10,color=color,label='OGLE-III I' if key=='III' else 'OGLE-IV '+key,alpha=.75)
for a in ax:
 a.invert_yaxis();a.set_ylabel('Dimming (mag)');a.grid(alpha=.15);a.legend(frameon=False,ncol=3,loc='lower left');a.set_ylim(a.get_ylim()[0]+.1,a.get_ylim()[1])
ax[0].set_title('OGLE-LMC-ECL-01166   /   Brightness relative to each series median',loc='left',weight='bold')
ax[0].set_xlabel('Year')
ax[1].set_xlabel('Orbital phase at 3.2485053 days')
ax[1].set_title('OGLE-IV I band   /   Relative to out-of-eclipse brightness',loc='left',weight='bold')
fig.savefig('01166.png',dpi=135)
