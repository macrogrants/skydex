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
d=pd.read_csv(root/'timing/program1018.csv')
t=d.mjd_utc.to_numpy()
E=np.median(t[(t>61362)&(d.f146_mag>22.65)])
note(.055,.94,'ROMAN    /    LARGE MAGELLANIC CLOUD      •      J052043.53−691331.8',12,teal,'bold')
note(.055,.873,'Two fades line up. Only one has a measured minimum.',22,ink,'bold')
note(.055,.818,'The earlier descent fits the later one after a shift of 12.4226 days. The gap may span several orbits.',13)
ax=fig.add_axes([.115,.54,.814,.233])
for j,mask in enumerate([t>61362,t<61362]):
    ax.scatter((t[mask]+j*12.4226-E)*24,100*10**(-.4*(d.f146_mag.to_numpy()[mask]-21.61)),s=10,alpha=.9 if j else .63,c=[teal,rust][j],lw=0,label=['Complete fade','Earlier partial fade, shifted'][j])
ax.set(xlim=(-9.7,10.9),ylim=(29,109),xticks=np.arange(-8,11,2),yticks=[40,60,80,100])
ax.set_xlabel('Hours from the later minimum (approximate UTC display)',labelpad=6)
ax.set_ylabel('Reference light (%)',labelpad=8)
ax.legend(loc='lower right',frameon=False,fontsize=10,markerscale=2)
frame(ax)
note(.055,.397,'Which repeat intervals conflict with the earlier observations?',15,ink,'bold')
note(.055,.348,'Each point minimizes the predicted range across 8,181 timing choices. Values near the gray band fit the flat data better.',11)
ax=fig.add_axes([.115,.155,.814,.156])
s=pd.read_csv(root/'timing/tests.csv')
s=s[s['filter']==5]
xx=np.arange(6)
ax.axhspan(0,.066797089,color='#dee8ee',alpha=.7)
ax.axhline(.066797089,ls='--',lw=1,color=muted)
for i in xx:
    ax.plot([i,i],[s.visit.iloc[i],s.visit_detector.iloc[i]],color='#9fb3bf',lw=2)
ax.scatter(xx,s.visit,color=teal,s=68,zorder=3,label='Offset per visit')
ax.scatter(xx,s.visit_detector,color=rust,s=55,marker='D',zorder=4,label='Per detector and visit')
ax.set_xticks(xx,[f'{n} cycles\n{p:.4f} d' for n,p in zip(s.n,s.nominal_d)])
ax.set(yticks=[0,.2,.4],xlim=(-.4,6.6),ylim=(-.015,.52))
ax.set_ylabel('Range (mag)',labelpad=8)
frame(ax)
ax.text(5.48,.078,'Observed\n0.067 mag',ha='left',color=muted,fontsize=9.7)
ax.legend(frameon=False,loc='upper left',fontsize=9.6,handletextpad=.35)
note(.055,.054,'The 18-cycle prediction comes close to the observed range when every detector gets its own offset. The other three large conflicts persist.',10,ink)
note(.055,.018,'Roman F146   •   Programs 1018 and 1006   •   SkyDex light curve by SinatrasC with Paradigma Discovery Well   •   Reference 21.61 AB',9.5)
save()
