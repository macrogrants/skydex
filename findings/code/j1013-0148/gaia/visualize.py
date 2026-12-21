"""Visualize profile sensitivity and compute two-source compatibility."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
t=pd.read_csv('profiles.csv')
z=t.z.values
f1=t.B1.values-t.B1.min()
f2=t.C10.values-t.C10.min()
def report():
    v=299792.458*abs(z[:,None]-z[None,:])/(1+(z[:,None]+z[None,:])/2)
    f=f1[:,None]+f2[None,:]
    for desc,mask in [('same redshift',v==0),('pass',v<=1500),('fail',v>1500),('above 3000',v>3000)]:
        i,j=np.unravel_index(np.argmin(np.where(mask,f,np.inf)),v.shape)
        print(desc, round(z[i],5),round(z[j],5),round(v[i,j],1),round(f[i,j],4))
report()
fig,axs=plt.subplots(2,1,figsize=(9.8,6.35),sharex=True)
fig.subplots_adjust(left=.096,right=.965,top=.8,bottom=.172,hspace=.26)
bg='#0d1a2a';txt='#f3f6fb';muted='#b5c6d8';gold='#ffcb7b'
fig.patch.set_facecolor(bg)
fig.text(.065,.914,'How well does Gaia pin down each redshift?',color=txt,fontsize=19,weight='bold')
fig.text(.066,.857,'Lower curves indicate a closer match to the spectrum.  The shaded band marks Δχ² ≤ 4.',color=muted,fontsize=11)
for ax,m,j,c,d,g in zip(axs,'BC',[1,10],['#68e1cd','#d5a1ff'],[1.510345,1.514910],[1.496576,1.526917]):
    a=t[m+str(j)].values
    a=a-a.min()
    ax.set_facecolor(bg)
    ax.set_xlim(1.425,1.59)
    ax.set_ylim(-.55,13)
    ax.set_yticks([0,4,8,12])
    ax.axhspan(0,4,color=c,alpha=.07)
    ax.grid(axis='y',lw=.55,color='#425267')
    ax.axvline(d,color=gold,ls='--',lw=1.6)
    ax.axvline(g,color=muted,ls=':',lw=1.7)
    ax.plot(z,a,c=c,lw=2.5)
    ax.plot(z[a.argmin()],0,'o',color=c,ms=6)
    ax.text(.025,.12,m+'   /   fit minimum  '+format(z[a.argmin()],'.3f'),transform=ax.transAxes,color=c,fontsize=12,weight='bold')
    ax.set_ylabel('Δχ²',color=muted,fontsize=11)
    for s in ax.spines.values():s.set_visible(False)
    ax.tick_params(colors=muted,length=0,pad=6)
axs[1].set_xticks([1.44,1.46,1.48,1.50,1.52,1.54,1.56,1.58])
axs[1].set_xlabel('Trial redshift',color=txt,labelpad=6,fontsize=11)
fig.text(.066,.041,'– –  DESI redshift',color=gold,fontsize=10)
fig.text(.27,.041,'···  Gaia catalog redshift',color=muted,fontsize=10)
fig.text(.585,.041,'Gaia DR4 XP  /  exploratory three-line fit',color=muted,fontsize=10)
fig.savefig('gaia.png',dpi=150)
