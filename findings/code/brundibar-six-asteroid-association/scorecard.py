"""Create a five-versus-six comparison chart from the archived model tables. Python + Matplotlib."""
from pathlib import Path
import csv,sys
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
def draw(dest):
 rows=list(csv.DictReader(open(Path(__file__).parent/'omissions.csv')))
 cases=[('base12','7 planets · 12 d'),('step10','7 planets · 10 d'),('cv12','+ C, V · 12 d'),('cv10','+ C, V · 10 d'),('cv8','+ C, V · 8 d'),('rev12','Hybrid · 12 d')]
 if (Path(__file__).parent/'combined.csv').exists():
  extras=list(csv.DictReader(open(Path(__file__).parent/'combined.csv')))
  for k,l in [('combined12','Refresh · 12 d'),('combined10','Refresh · 10 d'),('draw12','Shifted · 12 d')]:
   r,=[q for q in extras if q['model']==k and q['pattern']=='zero' and q['metric']=='angle_deg' and q['window_kyr']=='20']
   for u in ['79354','194579','533837','541175','642334','824553']:
    rows.append(dict(model=k,omitted=u,R6=r['R6'],R5=r['R5_'+u],rank='1' if r['best_omission']==u else '2',metric='angle_deg',window_kyr='20'))
   cases.append((k,l))
 valid=[(k,l) for k,l in cases if any(r['model']==k for r in rows)]
 ids=['79354','194579','533837','541175','642334','824553']
 ink='#112f45';sub='#425b6c';teal='#086761';rule='#d0dfe6'
 fig=plt.figure(figsize=(11.2,9.47),facecolor='white');ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,1120);ax.set_ylim(947,0);ax.axis('off')
 def text(x,y,s,z=12,c=ink,b=False,h='left'):
  ax.text(x,y,s,ha=h,va='center',fontsize=z,color=c,weight='bold' if b else 'normal')
 text(38,34,'BRUNDIBAR     /     SIX KNOWN ASTEROIDS',11,teal,True)
 text(38,87,'Which five align most closely?',24,ink,True)
 text(38,137,'Zero thermal drift  /  Minimum angular spread in degrees  /  Lower is closer.',13,sub)
 text(38,190,'Gravity model',11,sub,True)
 text(295,190,'All six',11,ink,True,'center')
 text(726,171,'Asteroid left out',10.4,sub,True,'center')
 for i,u in enumerate(ids):text(419+i*120,203,u,10.7,ink,True,'center')
 ax.plot([38,1082],[221,221],lw=1,c=rule)
 for i,(k,l) in enumerate(valid):
  y=253+49*i
  a=[r for r in rows if r['model']==k and r['metric']=='angle_deg' and r['window_kyr']=='20']
  assert [r['omitted'] for r in a]==ids
  text(38,y,l,11.7,ink,True)
  text(295,y,'%.2f'%float(a[0]['R6']),12,ink,True,'center')
  for j,r in enumerate(a):
   x=419+j*120;v=float(r['R5']);win=r['rank']=='1'
   ax.add_patch(Rectangle((x-58,y-22),116,44,facecolor=teal if win else '#edf3f5',edgecolor='none'))
   text(x,y,'%.2f'%v,12,'#FFFFFF' if win else ink,win,'center')
 ax.plot([38,1082],[685,685],lw=1,c=rule)
 text(38,716,'Teal marks the lowest spread in each row. Each group picks its own best date.',11.25,teal,True)
 text(38,759,'C and V are Ceres and Vesta. The last four runs include both and use a hybrid',11.5,sub)
 text(38,788,'method for close passes. Days indicate the step size.',11.5,sub)
 text(38,831,'The last three runs include extra test particles and refresh coordinates every',11.5,sub)
 text(38,860,'1,000 years. The last row also shifts the starting orbits using their uncertainties.',11.5,sub)
 text(38,909,'Five-million-year search  /  20,000-year running median  /  Exploratory comparison',10,sub)
 fig.savefig(dest,dpi=98,metadata={'Software':'Matplotlib'});plt.close(fig)
if __name__=='__main__':draw(sys.argv[1])
