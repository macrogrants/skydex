"""Run with Python 3, standard library only. Checks archived subsets and stored rank tables."""
import csv,math,itertools
from pathlib import Path
base=Path(__file__).resolve().parent
def read(f):
 with open(base/f,encoding='utf8') as a:return list(csv.DictReader(a))
def distance(u,v):
 a,b,c=map(float,[u[k] for k in ('a_au','e','sin_i')])
 x,y,z=map(float,[v[k] for k in ('a_au','e','sin_i')])
 m=(a+x)/2
 return 29784.69183*math.sqrt((1.25*((a-x)/m)**2+2*((b-y)**2+(c-z)**2))/m)
for name in ['AstDyS','PDS']:
 rows=read(name+'.csv')
 six=rows[:6];outsider=rows[-1];assert [int(x['number']) for x in six]==[79354,194579,533837,541175,642334,824553]
 links=sorted((distance(x,y),x['number'],y['number']) for x,y in itertools.combinations(six,2))
 clusters=[{x['number']} for x in six];mst=[]
 for d,x,y in links:
  a,b=[next(c for c in clusters if t in c) for t in [x,y]]
  if a==b:continue
  clusters.remove(b);a.update(b)
  mst.append((round(d,5),x,y))
  if len(clusters)==2:
   print(name,'final two pieces',sorted(sorted(c) for c in clusters))
   assert sorted(map(len,clusters))==[2,4]
  if len(clusters)==1:break
 assert len(mst)==5
 gap=min(distance(x,outsider) for x in six)
 samples=read(name+'_comparison.csv')
 assert all(float(r['link'])<=12 and float(r['gap'])>float(r['link']) for r in samples)
 r,=[r for r in samples if set(r['members'].split(','))==set(x['alias'] for x in six)]
 assert abs(float(r['link'])-d)<1.e-7 and abs(float(r['gap'])-gap)<1.e-7
 print('edges',mst)
 print('join %.5f   outsider %s at %.5f   isolation %.4f'%(d,outsider['number'],gap,gap/d))
 for limit in (6,8,10,12):
  t=[x for x in samples if float(x['link'])<=limit]
  rank=1+sum(float(x['gap'])/float(x['link'])>gap/d+1.e-8 for x in t)
  print('up to',limit,'m/s    rank',rank,'of',len(t))
m=read('six.csv')
print('JPL minimum arc in days',min(int(x['arc_days']) for x in m))
h=sorted(float(x['H_JPL']) for x in m)
print('mass ratio of two brightest, equal density and albedo',10**(-.6*(h[1]-h[0])))

from statistics import median
def threshold(rows):
 # Independent exhaustive bipartition check. A graph is connected iff every cut has a crossing edge.
 return max(min(distance(u,v) for u in side for v in rows if v not in side)
            for n in range(1,len(rows)) for side in itertools.combinations(rows,n))
names=[r['number'] for r in m]
for cat in ['AstDyS','PDS']:
 six=read(cat+'.csv')[:6];L=threshold(six)
 nearest=[min(distance(u,v) for v in six if v!=u) for u in six]
 print(cat,'largest nearest-member distance %.5f'%max(nearest),'final link %.5f'%L)
 for j,u in enumerate(six):
  rem=six[:j]+six[j+1:]
  t=threshold(rem)
  assert nearest[j]<t and t>=L-1.e-8
  print(' adding',names[j],'closest %.5f'%nearest[j],'remaining five %.5f'%t)
priors=read('prior_pairs.csv')
assert {frozenset([r['id1'],r['id2']]) for r in priors}=={frozenset(q) for q in itertools.combinations(names[:5],2)}
print('AstDyS numbered-pair overlap',len(priors),'of 10 for the first five')
def angle(a,b):return (a-b+180)%360-180
def spread(row,group):
 return math.sqrt(sum(angle(float(row[col+u]),float(row[col+v]))**2 for u,v in itertools.combinations(group,2) for col in ['node_','peri_'])/(len(group)*(len(group)-1)))
def verify():
 blocks=read('blocks.csv')
 for key in dict.fromkeys(r['model'] for r in blocks):
  b=[r for r in blocks if r['model']==key]
  x={int(r['index']):r for r in read('angles_'+key+'.csv')}
  assert [int(r['first_index']) for r in b]==[20]+[int(r['last_index'])+1 for r in b[:-1]]
  assert int(b[-1]['last_index'])==9980
  scores={}
  for q in ['all']+names:
   s=min(b,key=lambda r:float(r['r_'+q]));k=int(s['k_'+q]);r=float(s['r_'+q])
   assert int(s['first_index'])<=k<=int(s['last_index'])
   group=[i for i in names if i!=q]
   z=median(spread(x[n],group) for n in range(k-20,k+21))
   assert abs(r-z)<1.e-8,(key,q,k,r,z)
   scores[q]=z
  winner=min(names,key=lambda i:scores[i])
  print(key,'six %.3f'%scores['all'],'best omission',winner,' '.join(i+' %.3f'%scores[i] for i in names))
 for suffix in ['', '10']:
  if not (base/f'fixed_window{suffix}.csv').is_file():continue
  print('Thermal check, step',suffix or '12','days')
  fixed=read(f'fixed_window{suffix}.csv')
  for who in ['533837','824553']:
   batch=[r for r in fixed if r['focus']==who]
   core=[i for i in names if i!=who];controls=[]
   for test in ['zero','predicted','reverse']:
    cut=[r for r in batch if r['pattern']==test];assert len(cut)==41
    train=median(spread(r,core) for r in cut)
    ev=median(math.sqrt(sum(angle(float(r[a+who]),float(r[a+j]))**2 for a in ['node_','peri_'] for j in core)/10.) for r in cut)
    controls.append((train,cut[20]['index']))
    print('held out',who,test,'t',cut[20]['time_Myr'],'deg %.5f'%ev)
    chosen,=[r for r in read(f'targeted{suffix}.csv') if r['member']==who and r['pattern']==test and r['metric']=='angle_deg' and r['window_kyr']=='20']
    assert abs(ev-float(chosen['holdout_at_T5']))<1.e-8 and abs(train-float(chosen['R5']))<1.e-8
   assert len(set(controls))==1
if (base/'blocks.csv').exists():verify()
if (base/'combined.csv').exists():
 data=read('combined_windows.csv')
 for model in ('combined12','combined10','draw12'):
  training=set()
  for p in ('zero','inward','outward'):
   row,=[s for s in read('combined.csv') if s['metric']=='angle_deg' and s['window_kyr']=='20' and s['model']==model and s['pattern']==p]
   cut=[r for r in data if r['model']==model and r['pattern']==p]
   assert len(cut)==41 and abs(float(cut[20]['time_Myr'])-float(row['T5']))<1.e-9
   core=[i for i in names if i!='533837']
   a=median(spread(r,core) for r in cut)
   b=median(math.sqrt(sum(angle(float(r[c+'533837']),float(r[c+u]))**2 for u in core for c in ['node_','peri_'])/10.) for r in cut)
   d=median(spread(r,names) for r in cut)
   training.add((a,cut[20]['index']))
   assert all(abs(float(row[k])-v)<1.e-8 for k,v in [('R5',a),('holdout_at_T5',b),('six_at_T5',d)])
   print(model,p,'training %.4f withheld %.4f all %.4f'%(a,b,d))
  assert len(training)==1
