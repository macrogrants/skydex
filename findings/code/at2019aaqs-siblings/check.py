"""Run with numpy, pandas and scipy. See finding for optional pixel replay."""
from pathlib import Path
import numpy as np, pandas as pd, itertools
from scipy.stats import fisher_exact
root=Path(__file__).resolve().parent
df=pd.read_csv(root/'pairs.csv')
sim=pd.read_csv(root/'sim.csv')

for name,tab in [('actual',df.query('event>0')),('fake',sim)]:
 w=tab[tab.stars>=4].groupby(['field','band','event','night','pid'])[['x','y','flux','rms']].median().reset_index()

 avg=w.groupby(['field','band','event','night'])[['x','y']].median().groupby(['field','band','event']).mean()
 print(name,len(w),avg.round(3))
 if name=='actual':
    change=avg.xs(2,level=2)-avg.xs(1,level=2)
    print('shift',change,change.mean(),np.linalg.norm(change.mean()))
 else:
    print('quiet scatter',w[['x','y']].std())
    dist=[]
    for _,part in w.groupby(['field','band']):
        for a,b in itertools.combinations(part[['x','y']].values,2):dist.append(np.linalg.norm(a-b))
    print('pair control',len(dist),np.quantile(dist,[.5,.9,1]))

allpairs=pd.concat([df,pd.read_csv(root/'otherpairs.csv')])
a=allpairs.query('event>0 and stars>=4').groupby(['event','night','pid']).advantage.median().groupby(['event','night']).median()
counts=[[int(sum(v>0)),int(sum(v<0))] for _,v in a.groupby(level=0)]
print('Nights favoring each site',counts,'descriptive only',fisher_exact(counts))
for center,g in pd.read_csv(root/'models.csv').query('split==False').groupby('center'):
 print(center,g.groupby(g.name=='hsiao').chi.min())
