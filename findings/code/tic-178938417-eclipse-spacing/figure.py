from pathlib import Path
import numpy as np,pandas as pd,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
R=Path('results');dest=Path('../../assets/tic-178938417-eclipse-spacing');dest.mkdir(parents=True,exist_ok=True)
navy='#153348';red='#B73F2B';teal='#007D79';blue='#235796';grey='#536D7C'
mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':navy,'axes.labelcolor':navy,'xtick.color':grey,'ytick.color':grey,'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
fig,(a,b)=plt.subplots(2,1,figsize=(10,6.8),gridspec_kw={'height_ratios':[1.55,1]})
fig.subplots_adjust(left=.12,right=.96,top=.790,bottom=.145,hspace=.48)
fig.text(.06,.922,'The gap between eclipses changed',weight='bold',size=20)
fig.text(.06,.872,'TIC 178938417    /    Time from the broad, shallow eclipse to the next narrow, deep eclipse',size=12,color=grey)
q=pd.read_csv(R/'pairs.csv');c=pd.read_csv(R/'coverage.csv')
for ax in (a,b):
    ax.set_axisbelow(True);ax.tick_params(length=0,pad=6)
a.grid(axis='y',lw=.7,color='#DCE5E8');a.axhline(0,color=grey,lw=.9)
a.set_title('Observed spacing relative to 2.53 days',loc='left',weight='bold',fontsize=13,pad=8)
a.set_ylabel('Difference (min)')
a.axvspan(.55,1.45,color='#EAF2F3');a.axvspan(2.55,6.45,color='#FFF3DF')
for j,(s,g) in enumerate(q.groupby('sector')):
    y=(g.free-2.53)*1440
    x=j+np.linspace(-.16,.16,len(g)) if len(g)>1 else [j]
    a.scatter(x,y,s=43,fc=blue,ec='white',lw=.7,zorder=3)
    a.plot([j-.25,j+.25],[y.median()]*2,color=navy,lw=2.1)
    v=c[c.sector==s]
    a.scatter(j+.31,v.offset_min.median(),marker='D',fc='white',ec=teal,lw=1.6,s=40,zorder=4)
a.set_xlim(-.53,6.55);a.set_ylim(-18,19)
a.set_xticks(range(7),['S5\n2018','S32\n2020','S98\n2025–26','S106\n2026','S107\n2026','S108\n2026','S109\n2026'])
a.text(.012,.91,'●  Matched pairs     ━  Sector median',transform=a.transAxes,color=blue,fontsize=10)
a.text(.012,.807,'◇  Median from coverage alone',transform=a.transAxes,color=teal,fontsize=10)
b.set_title('Change from S32 to S106–109',loc='left',weight='bold',fontsize=13,pad=7)
b.grid(axis='x',color='#DCE5E8',lw=.7)
u=pd.read_csv(R/'injections.csv');d=u.groupby(['shift',np.where(u.sector==32,'early',np.where(u.sector>=106,'late','other'))]).error_min.agg(['size','median']).unstack()
h=d[(d['size'].early>=3)&(d['size'].late>=3)]
err=h['median'].late-h['median'].early
observed=1440*(q[q.sector>=106].iloc[:,4:].median()-q[q.sector==32].iloc[:,4:].median())
b.axvline(0,color=grey,lw=1,ymax=.66)
b.scatter(err,np.random.default_rng(18).uniform(.68,1.33,len(err)),ec='white',lw=.5,s=40,color=grey)
b.scatter(observed,[.75,.875,1,1.125,1.25],fc=red,ec='white',lw=.8,s=56)
b.text(0,1.59,'32 fixed-gap controls',ha='center',color=grey,fontsize=10.5)
b.text(24.3,1.59,'5 timing methods',ha='center',color=red,fontsize=10.5)
b.text(11.5,1.0,f'{observed.iloc[0]:.1f} min',ha='center',weight='bold',fontsize=17)
b.text(11.5,.65,'free-shape estimate',ha='center',color=grey,fontsize=10)
b.set_xlim(-6,30);b.set_ylim(.35,1.93);b.set_yticks([]);b.set_xlabel('Change in spacing (minutes)',labelpad=6)
fig.text(.06,.025,'Sectors are equally spaced for clarity. Each control uses the same artificial eclipse gap at both epochs.',size=10,color=grey)
fig.savefig(dest/'figure.png',dpi=124,metadata={'Software':'Matplotlib'})
