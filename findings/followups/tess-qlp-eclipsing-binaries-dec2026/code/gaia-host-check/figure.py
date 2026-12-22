"""Run from the desired output directory. Generates comparison.webp."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
import io
root=Path(__file__).resolve().parent
ink='#142d43'
teal='#006d68'
muted='#476477'
rust='#b2441c'
grid='#d9e6eb'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':grid,'text.color':ink,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,'xtick.major.size':0,'ytick.major.size':0})
fig=plt.figure(figsize=(12.6,7.8))
def note(x,y,s,size=11,c=muted,b='normal',ha='left'):
    fig.text(x,y,s,size=size,color=c,weight=b,ha=ha)
def frame(ax):
    ax.set_axisbelow(True)
    ax.grid(axis='y',color=grid,lw=.8)
def save():
    out=io.BytesIO()
    fig.savefig(out,format='png',dpi=125)
    Image.open(out).convert('RGB').save('comparison.webp',method=6,quality=90)
from astropy.time import Time
q=pd.read_csv(root/'tic7485187/visits.csv')
q=q[(q.n>=5)&(q.good>=5)&(q.g>0)&(q.snr>0)&np.isfinite(q.tcb)].copy()
q['t']=Time(q.tcb.to_numpy(),2455197.5,format='jd',scale='tcb').tdb.jd
a,b=[q[q.star==s].sort_values('t') for s in 'AB']
d=pd.merge_asof(a,b,on='t',direction='nearest',tolerance=5/86400,suffixes=('A','B')).dropna(subset=['gB'])
phase=(d.t-2460815.0513)/4.967241
d['cycle']=phase.round()
d['offset']=abs(phase-d.cycle)*24*4.967241
out=(d.offset>2.04)&(abs(phase-.5814-(phase-.5814).round())*24*4.967241>2.04)
z=d[d.offset<=2.04].sort_values('offset').drop_duplicates('cycle').sort_values('cycle')
note(.055,.939,'GAIA DR4    /    TWO BLENDED TESS PAIRS',12,teal,'bold')
note(.055,.866,'Which star dims during the predicted eclipses?',22,ink,'bold')
note(.055,.794,'TIC 7485187     •     Four cycles favor the brighter component',15,ink,'bold')
a=fig.add_axes([.116,.535,.819,.209])
for j,(key,color,lab) in enumerate([('gA',teal,'Brighter star A'),('gB',rust,'Neighbor B')]):
    a.bar(np.arange(4)+(j-.5)*.29,100*(1-z[key]/d.loc[out,key].median()),.265,label=lab,color=color,zorder=3)
a.set_xticks(np.arange(4),[f'Cycle {i:.0f}' for i in z.cycle])
a.axhline(0,lw=.8,color=ink)
a.set(ylabel='G light lost (%)',ylim=(-1,3.65))
a.legend(frameon=False,loc='upper left',ncol=2,fontsize=10)
frame(a)
note(.055,.45,'TIC 146454180     •     Two scans tentatively favor the fainter component',15,ink,'bold')
u=pd.read_csv(root/'tic146454180/visits.csv')
a=fig.add_axes([.116,.185,.819,.205])
for j,(key,label) in enumerate([('rg','Gaussian'),('rm','Moffat')]):
    controls=u.loc[~u.primary,key].dropna().sort_values()
    a.scatter(j+.008*np.linspace(-15,15,len(controls)),controls,color='#849dac',s=19,label='Other visits' if not j else None,alpha=.85,lw=0)
    for i,(_,r) in enumerate(u[u.primary].sort_values('p').iterrows()):
        a.scatter(j,r[key],color=[teal,rust][i],marker=['D','o'][i],s=66,label=(f'+{r.p:.2f} h' if not j else None),zorder=3)
a.set_xlim(-.39,1.6)
a.set_xticks([0,1],['Gaussian profile','Moffat profile'])
a.set_ylabel('Fitted peak ratio B/A')
a.legend(loc='lower right',fontsize=9.8,frameon=False,borderaxespad=.15,labelspacing=.48)
frame(a)
note(.055,.101,'Top, the visit nearest each primary center. Bottom, a lower ratio means the faint peak contributes less relative to the bright peak.',10.4)
note(.055,.067,'These fitted ratios are sensitive to the chosen profile. A neighboring source also faded during the stronger of the two visits.',10.4)
note(.055,.025,'Eclipse timing by dhillonv10    /    ESA Gaia and DPAC    /    Pan Arabica Systems',9.6)
save()
