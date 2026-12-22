"""Show matched changes, fit sensitivity and field comparisons."""
import numpy as np,pandas as pd,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FixedFormatter,NullFormatter
from matplotlib.lines import Line2D
from pathlib import Path
from PIL import Image
from io import BytesIO
mpl.rcParams.update({'font.size':11,'text.color':'#192e41','axes.labelcolor':'#192e41','ytick.color':'#3f5261','xtick.color':'#3f5261','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bac7ca'})
s=pd.read_csv('summary.csv')
t=pd.read_csv('changes.csv')
fig=plt.figure(figsize=(11.9,7.6),facecolor='white')
fig.text(.067,.942,'The M33 source recovered most at shorter wavelengths',size=20,weight='bold')
fig.text(.067,.901,'LGGS J013310.71+302714.9    /    SPHEREx DR1 and QR3    /    Both comparisons use July–August 2025 as baseline',size=11.5,color='#536878')
colors={1:'#087e7e',2:'#b35521'}
labs={1:'Dec 2025–Jan 2026',2:'Jul–Aug 2026'}
a=fig.add_axes([.095,.53,.873,.285])
b=fig.add_axes([.095,.123,.48,.25])
c=fig.add_axes([.666,.123,.302,.25])
def styl(ax):
 ax.axhline(0,color='#697f89',lw=1.2,zorder=1,ls='--')
 ax.grid(axis='y',color='#e5eaeb',lw=.8,zorder=0)
 ax.set_axisbelow(True);ax.tick_params(length=3)
styl(a);styl(b);styl(c)
a.set_title('A     Median change within each detector',loc='left',fontweight='bold',size=12,pad=11)
b.set_title('B     Individual pairs near 1 μm',loc='left',fontweight='bold',size=12,pad=11)
c.set_title('C     Target and local controls',loc='left',fontweight='bold',size=12,pad=11)
for j in (1,2):
 q=s[(s.i==0)&(s.j==j)]
 x=np.arange(1,6)+(j-1.5)*.22
 a.scatter(x,-q.change,s=73,color=colors[j],zorder=4,label=labs[j])
 a.scatter(x,-q.alt,s=54,marker='x',lw=1.75,color=colors[j],zorder=4)
 for xx,yy in zip(x,-q.change):a.text(xx,yy+(.108 if j==1 and xx<1 else .048),f'{yy:.2f}',ha='center',fontsize=10,weight='bold',color=colors[j])
 p=t[(t.i==0)&(t.j==j)&(t.d==1)]
 u=p[p.star==0]
 b.scatter(u.wave,-u['diff'],s=28,alpha=.85,color=colors[j],edgecolor='white',lw=.5,zorder=3)
 v=p[p.ctrl & p.pair.isin(u.pair)].groupby('star')['diff'].agg(['median','size'])
 v=-v[v['size']>=len(u)/2]['median'].values
 c.scatter(j+np.random.default_rng(j).uniform(-.13,.13,len(v)),v,color='#96a7b2',s=22,zorder=2,alpha=.85)
 c.scatter(j,-u['diff'].median(),color=colors[j],s=72,zorder=4)
 c.text(j,-u['diff'].median()+.045,f"{-u['diff'].median():.3f}",color=colors[j],ha='center',weight='bold',size=10)
a.set_xticks(range(1,6),['0.75–1.10 μm','1.10–1.64 μm','1.64–2.39 μm','2.45–3.78 μm','3.82–4.42 μm'])
a.set(xlim=(.5,5.5),ylim=(-.09,.51),ylabel='Brightening (mag)')
handles,labels=a.get_legend_handles_labels()
a.legend(handles+[Line2D([0],[0],color='#516674',marker='x',ls='none',ms=8,mew=1.5)],labels+['Alternate fit'],ncol=3,loc='upper right',frameon=False,handletextpad=.25,columnspacing=1.3,fontsize=10.5)
b.set(xlim=(.71,1.14),ylim=(-.16,.66),ylabel='Brightening (mag)',xlabel='Mean paired wavelength (μm)')
c.set(ylim=(-.215,.47),xlim=(.52,2.48),ylabel='Brightening (mag)')
c.set_xticks([1,2],['Winter','Summer 2026'])
fig.text(.067,.017,'Positive values mean brighter. Gray dots represent 19 field controls per comparison. The 6.15″ detector pixels include unresolved neighbors.',fontsize=10,color='#526674')
buf=BytesIO();fig.savefig(buf,dpi=145);buf.seek(0);Image.open(buf).convert('RGB').quantize(colors=160,method=0,dither=0).save('recovery.png',optimize=True)
