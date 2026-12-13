from pathlib import Path
import csv,statistics as s
from matplotlib import pyplot as plt
from matplotlib.ticker import MultipleLocator
rows=list(csv.DictReader(open('scans.csv')))
fig,axes=plt.subplots(1,2,figsize=(10,4.6),sharey=True)
for ax,b,col in zip(axes,['1','2'],['#006e70','#99441f']):
 for ix,name in enumerate(['ASASSN-14dx','field_1','field_2']):
  visits=[[float(r['mag']) for r in rows if r['source']==name and r['band']==b and int(r['visit'])==j] for j in range(4)]
  baseline=s.median(visits[1])
  if not ix:
   for j,v in enumerate(visits):
    ax.scatter([j+(k-(len(v)-1)/2)*.019 for k in range(len(v))],[baseline-y for y in v],s=14,color=col,alpha=.52)
  ax.plot(range(4),[baseline-s.median(v) for v in visits],color=[col,'#626a70','#a3a8ab'][ix],marker=['o','s','^'][ix],ls=['-','--',':'][ix],lw=[2,1,1][ix],ms=4,label=['ASASSN-14dx','Star A','Star B'][ix])
 ax.set_xticks(range(4),['Jan 2014','Jul 2014','Jan 2015','Jul 2015']);ax.set_xlim(-.32,3.32);ax.set_ylim(-2.5,.94)
 ax.set_title(('W1   /   3.4 μm      +38% flux' if b=='1' else 'W2   /   4.6 μm      +54% flux'),loc='left',color=col,weight='bold')
 ax.spines[['top','right','left']].set_visible(False);ax.grid(axis='y',alpha=.24);ax.tick_params(length=0,pad=6,labelsize=9)
 ax.legend(loc='lower right',frameon=False,fontsize=9)
axes[0].set_ylabel('Brightening relative to July 2014 (mag)')
fig.suptitle('ASASSN-14dx   /   Infrared change after the 2014 outburst',x=.08,ha='left',fontsize=16,weight='bold')
fig.text(.08,.035,'NEOWISE scan medians  •  Percentages compare January 2015 with July 2014. Lines join visits across gaps.',fontsize=10)
fig.tight_layout(rect=[0,.08,1,.96]);fig.savefig('infrared.png',dpi=132)
