import numpy as np, pandas as pd, matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.ticker import MultipleLocator
R=Path('results');dest=Path('../../assets/m33-rsg-optical-infrared-fade');dest.mkdir(parents=True,exist_ok=True)
navy='#153348';red='#AB372D';teal='#007A76';blue='#28599A';gold='#A76206';grey='#55707C'
mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':navy,'axes.labelcolor':navy,'xtick.color':grey,'ytick.color':grey,'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
fig,axs=plt.subplots(2,1,figsize=(10,6.8),sharex=True,gridspec_kw={'height_ratios':[1.3,1]})
fig.subplots_adjust(left=.115,right=.97,top=.790,bottom=.132,hspace=.32)
fig.text(.06,.922,'A low state in a red supergiant in M33',weight='bold',size=20)
fig.text(.06,.872,'LGGS J013310.71+302714.9    /    Changes from each band’s 2018–20 baseline',color=grey,size=12)
a,b=axs
for ax in axs:
    ax.set_xlim(2013.8,2026.0);ax.set_axisbelow(True)
    ax.axhline(0,color='#8196A1',lw=1)
    ax.grid(axis='y',lw=.7,color='#DCE5E8')
    ax.axvspan(2018,2021,color='#EAF2F3',zorder=-1)
    ax.axvspan(2023,2025,color='#FFF3DF',zorder=-1)
    ax.tick_params(length=0,pad=6)
    ax.set_ylabel('Change (mag)',labelpad=10)
    ax.set_xticks(np.arange(2014,2026))
def yr(mjd):
    x=pd.to_datetime(mjd,origin='1858-11-17',unit='D')
    return x.dt.year+(x.dt.dayofyear-1)/365.25
a.set_title('ZTF   /   Optical',loc='left',weight='bold',fontsize=13,pad=8)
t=pd.read_csv(R/'M33-1675.csv')
for oid,col,name in [(1648211400076161,red,'r'),(651303400015892,teal,'i')]:
    d=t[t.oid==oid].copy();d['t']=yr(d.night)
    g=d.groupby(d.t.astype(int)).agg(y=('mag','median'),t=('t','median'),n=('t','size'))
    g=g[g.n>=5];base=g.y.loc[:2020].median()
    a.scatter(d.t,d.mag-base,s=9,alpha=.33,color=col,lw=0)
    a.plot(g.t,g.y-base,'o',markersize=7,mec='white',mew=.8,color=col,label=name+'   annual median')
    for j in range(2018,2025):
        if j in g.index and j+1 in g.index:a.plot(g.t.loc[j:j+1],g.y.loc[j:j+1]-base,color=col,lw=1.55,zorder=1.8)
a.set_ylim(-.56,1.3); a.yaxis.set_major_locator(MultipleLocator(.4))
a.legend(loc='upper left',frameon=True,framealpha=1,edgecolor='white',fontsize=10.5,numpoints=1,borderpad=.15,handletextpad=.35)
a.text(2014.06,.45,'Higher values\nmean fainter light',color=grey,size=10.5)
b.set_title('NEOWISE   /   Mid-infrared',loc='left',weight='bold',fontsize=13,pad=8)
d=pd.read_csv(R/'infrared.csv').query('id==0')
for v,col,name in [('W1',blue,'W1   3.4 μm'),('W2',gold,'W2   4.6 μm')]:
    b.plot(yr(d.mjd),d[v]-d[v].iloc[8:14].median(),'o-',color=col,ms=5.9,lw=1.6,mew=.6,mec='white',label=name)
b.set_ylim(-.29,.5); b.yaxis.set_major_locator(MultipleLocator(.2))
b.legend(loc='upper left',frameon=True,framealpha=1,edgecolor='white',ncol=2,fontsize=10.5,borderpad=.15)
fig.text(.06,.028,'Small dots show nightly photometry. Shading marks the baseline and the later infrared comparison period.',color=grey,size=10)
fig.savefig(dest/'figure.png',dpi=124,metadata={'Software':'Matplotlib'})
