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
import sys
sys.path.insert(0,str(root/'tic10747609'))
from replay import fit_series,solve,phase
d=fit_series().query('ok').copy()
p=solve(d)
g=pd.read_csv(root/'tic10747609/gaia.csv')
note(.05,.94,'TIC 10747609     /     TESS + GAIA DR4',12,teal,'bold')
note(.05,.87,'Refining the period by 34 seconds shifts predictions by hours',20,ink,'bold')
note(.05,.812,'Fitting 42 eclipses across three TESS seasons changes the predicted times of Gaia’s earlier visits.',13)
a=fig.add_axes([.116,.551,.824,.204])
for j,marker,color,label in [(0,'o',teal,'Primary'),(1,'^',rust,'Secondary')]:
    z=d[d.j==j]
    a.scatter(z.k,z.offset_h,color=color,marker=marker,s=29,label=label,zorder=3)
xx=np.linspace(-252,6)
a.plot(xx,24*((p[0]-3385.8993)+xx*(p[1]-5.98383)),color='#688291',lw=1.3)
a.set(xlim=(-258,13),ylim=(-2.7,.36),yticks=[-2,-1,0],ylabel='Hours from original timing',xlabel='Cycle number relative to the published epoch')
a.legend(loc='upper left',ncol=2,frameon=False,fontsize=10)
frame(a)
note(.05,.415,'The brighter southern star fades at all five sampled eclipses',16,ink,'bold')
a=fig.add_axes([.116,.169,.824,.185])
for i,(star,color,lab) in enumerate([(1511212525458984320,teal,'Southern neighbor'),(1511212525458984448,rust,'Northern target')]):
    q=g[g.source_id==star].sort_values('btjd')
    j,h=phase(q.btjd.to_numpy(),p)
    k=abs(h)<.88
    loss=100*(1-q.g_flux[k]/q.g_flux.median())
    a.bar(np.arange(len(loss))+(i-.5)*.27,loss,width=.25,label=lab,color=color,zorder=3)
    if i==0: a.set_xticks(np.arange(len(loss)),[('Primary' if x==0 else 'Secondary')+'  /  '+f'{t:.1f}' for x,t in zip(j[k],q.btjd[k])])
a.axhline(0,color=ink,lw=.9)
a.set(ylim=(-3,12.7),yticks=[0,5,10],ylabel='G light lost (%)')
a.legend(loc='upper right',frameon=False,fontsize=10,ncol=2)
frame(a)
note(.05,.078,'Visit times in BTJD. Negative values mean brighter than the star’s median. Four southern visits carry source-mean rejection flags.',10.5)
note(.05,.032,'Original timing by Yuvraj Fowdar    /    NASA TESS, MAST, ESA Gaia and DPAC    /    Pan Arabica Systems',10)
save()
