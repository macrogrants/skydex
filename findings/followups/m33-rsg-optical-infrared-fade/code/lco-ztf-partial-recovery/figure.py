"""Plot relative photometry and image residuals. Run after replay.py."""
import numpy as np,pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as md
from pathlib import Path
navy='#132c44';teal='#008275';orange='#ba4d2d';slate='#50667c';grid='#dfe7ec'
mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':navy,'axes.labelcolor':slate,'xtick.color':slate,'ytick.color':slate,'axes.edgecolor':grid,'axes.spines.right':False,'axes.spines.top':False,'font.size':9.6})
fig=plt.figure(figsize=(10,7.5))
g=fig.add_gridspec(2,4,height_ratios=[1.24,1],left=.08,right=.965,top=.833,bottom=.116,wspace=.36,hspace=.53)
fig.text(.04,.939,'A partial recovery at the M33 red supergiant',weight='bold',fontsize=19)
fig.text(.04,.892,'LGGS J013310.71+302714.9   /   Red-band aperture brightness relative to each survey’s 2018–22 median',color=slate,fontsize=10.6)
t=pd.read_csv('results/nights.csv',parse_dates=['day'])
ax=fig.add_subplot(g[0,:]);ax.grid(axis='y',color=grid,linewidth=.8);ax.set_axisbelow(True)
ax.axhline(0,color=slate,lw=.7,ls='--')
for series,col,label,m in [('ztf_r',teal,'ZTF r','o'),('lco_r',orange,'Las Cumbres r′','D')]:
    h=t[t.series==series];base=h[h.window=='early'].main.median()
    ax.scatter(h.day,h.main-base,c=col,s=22,marker=m,alpha=.9,lw=.35,edgecolors='white',label=label)
    for w in ['summer','winter','autumn']:
        k=h[h.window==w]
        if len(k):ax.plot([k.day.min(),k.day.max()],[k.main.median()-base]*2,lw=1.5,color=col,alpha=.9)
ax.set_ylabel('Fainter than baseline (mag)')
ax.set_ylim(.893,-.125);ax.set_xlim(pd.Timestamp('2024-08-15'),pd.Timestamp('2026-12-31'))
ax.xaxis.set_major_locator(md.MonthLocator(bymonth=[1,5,9]));ax.xaxis.set_major_formatter(md.DateFormatter('%b %Y'))
ax.legend(loc='upper left',ncols=2,frameon=False,handletextpad=.3,columnspacing=1.25,fontsize=10)
fig.text(.08,.405,'Where did the light increase?',fontsize=12,weight='bold')
z=pd.read_csv('results/difference.csv').set_index('test')
res=pd.read_csv('results/changes.csv').set_index('test')
for j,(test,name) in enumerate([(0,'ZTF r'),(1,'Las Cumbres r′'),(3,'Las Cumbres i′')]):
    a=fig.add_subplot(g[1,j]);v=z.loc[test].values.reshape(13,13)
    a.imshow(v/v.max(),origin='lower',extent=[6.5,-6.5,-6.5,6.5],vmin=-.22,vmax=1.04,cmap='inferno',interpolation='nearest')
    a.plot(0,0,'+',color='white',markeredgewidth=1.5,ms=14)
    a.scatter([res.loc[test,'east']],[res.loc[test,'north']],s=54,facecolors='none',edgecolors='#33c6c0',lw=1.7)
    a.plot([5.7,3.7],[-5.45,-5.45],color='white',lw=2);a.text(3.25,-5.4,'2″',color='white',fontsize=9,va='center')
    a.set_title(name+'   ·   %.2f″'%res.loc[test,'offset'],fontsize=10.2,weight='bold',pad=6)
    a.set_xticks([]);a.set_yticks([])
    for s in a.spines.values():s.set_visible(False)
a=fig.add_subplot(g[1,3]);c=pd.read_csv('results/controls.csv')
for j,k in enumerate([0,1,3]):
    v=-c.loc[(c.test==k)&c.used,'change'].values
    a.scatter(j+.25*np.sin(np.arange(len(v))*2.1),v,s=12,c='#94a5b4',alpha=.78,lw=0)
    a.scatter(j,-res.loc[k,'change'],s=38,c=[teal,orange,navy][j],lw=0)
a.set_xticks([0,1,2],['ZTF r','LCO r′','LCO i′'],fontsize=8.5);a.axhline(0,c=grid,zorder=0)
a.set_title('Brightening (mag)',weight='bold',pad=6,fontsize=10.2);a.set_ylim(-.39,.72);a.set_yticks([-.2,0,.2,.4,.6])
fig.text(.08,.060,'Crosses mark the star. Rings locate the fitted change. Gray dots show nearby stars. Each image spans 13″, north up and east left.',fontsize=8.8,color=slate)
fig.text(.08,.027,'r and r′ compare Jul–Oct 2025 to Dec 2025–Jul 2026. i′ compares Sep–Dec 2024 to Sep–Nov 2026. Each image uses its own scale.',fontsize=8.8,color=slate)
fig.savefig('recovery.png',dpi=133)
