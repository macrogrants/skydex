"""Five vs six. Run from this script's directory. Inputs REBOUND osculating elements in radians. No orbital priors applied."""
import csv, sys, math
from pathlib import Path
from itertools import combinations,product
import numpy as np
from scipy.ndimage import median_filter
root=Path(__file__).resolve().parent;rd=root/'runs';out=root/'analysis'
names=['79354','194579','533837','541175','642334','824553']
C=['cv12','cv10','cv8','rev12','hyb12']
ii,jj=np.triu_indices(6,1)
omit=np.array([(ii!=k)&(jj!=k) for k in range(6)])
def write(fn,rows):
 if not rows:return
 with (out/fn).open('w') as a:
  w=csv.DictWriter(a,fieldnames=rows[0].keys(),lineterminator='\n')
  w.writeheader();w.writerows(rows)
def load(k):
 z=np.load(rd/(k+'.npz'));x=z['data']
 if 'years' in z.files:t=z['years']/1e6
 else:t=np.arange(len(x))*.0005
 assert np.all(np.isfinite(x)) and np.allclose(np.diff(t),.0005,atol=1e-6)
 return x,t
def dist(x):
 # squared pairwise RMS in two circular osculating angles, then independent-of-coordinate representation
 # via Euclidean differences of pole and eccentricity vectors in radians-equivalent units.
 n,p,a,e,i=x[:,:,:5].transpose(2,0,1);w=p-n
 h=np.stack((np.sin(n)*np.sin(i),-np.cos(n)*np.sin(i),np.cos(i)),axis=2)
 v=e[:,:,None]*np.stack((np.cos(n)*np.cos(w)-np.sin(n)*np.sin(w)*np.cos(i),
    np.sin(n)*np.cos(w)+np.cos(n)*np.sin(w)*np.cos(i),np.sin(w)*np.sin(i)),axis=2)
 dif=x[:,ii,:2]-x[:,jj,:2]
 angle=np.mean(np.rad2deg(np.arctan2(np.sin(dif),np.cos(dif)))**2,axis=2)
 vector=np.sum((h[:,ii]-h[:,jj])**2+(v[:,ii]-v[:,jj])**2,axis=2)*1e6
 return angle,vector
def minloc(m,w=20):
 return w+int(m[w:-w].argmin())
def sm(a,w=20):
 return median_filter(a,size=(w*2+1,)+(1,)*(a.ndim-1),mode='nearest')
def evaluate(t,D,w=20):
 six=sm(D.mean(1)**.5,w)
 five=sm((D@omit.T/10)**.5,w)
 missing=sm((D@(~omit).T/5)**.5,w)
 k=minloc(six,w);ks=np.argmin(five[w:-w],axis=0)+w
 return six,five,missing,k,ks
def record(key,x,t):
 ids=names
 if key.startswith('ref'):
  anchor=np.load(rd/'anchors.npz')['tags'].tolist();j=anchor.index(key[3:]);ids=anchor[j:j+6]
 d,vd=dist(x)
 for w in [10,20,50,100]:
  for metric,D in [('angle_deg',d),('vector_x1000',vd)]:
   all6,five,missing,k,ks=evaluate(t,D,w)
   rv=five[ks,np.arange(6)]
   best=np.argmin(rv)
   if metric=='angle_deg' and w==20:
    print(key,'six',round(t[k],4),round(all6[k],3),'favored removal',ids[best],round(t[ks[best]],4),round(rv[best],3),'all omissions',np.round(rv,3))
    if key in C or key in ('base12','step10'):
     export_windows(key,x,t,all6,five,k,ks)
   for j in range(6):
    s=ks[j];a=slice(k-w,k+w+1)
    share=np.median(D[a][:,~omit[j]].sum(1)/D[a].sum(1))
    results.append(dict(model=key,metric=metric,window_kyr=w,omitted=ids[j],
        start=D[0].mean()**.5,T6=t[k],R6=all6[k],T5=t[s],R5=rv[j],R5_at_T6=five[k,j],
        R6_at_T5=all6[s],holdout_at_T5=missing[s,j],holdout_at_T6=missing[k,j],
        median_fraction_at_T6=share,best_omission=ids[best],rank=int(1+sum(rv<rv[j]-1.e-10)),
        boundary_5=bool(s==w or s==len(t)-1-w),boundary_6=bool(k==w or k==len(t)-1-w)))
def export_windows(key,x,t,all6,five,k,ks):
 # Block minima allow an offline scan. Supply 41-sample cutouts of actual angles for all seven winners.
 scores=np.column_stack((all6,five));group=['all']+names
 for n in range(0,len(x),100):
  l=max(20,n);r=min(n+100,len(x)-20)
  if r<=l:continue
  j=np.argmin(scores[l:r],axis=0)+l
  b=dict(model=key,first_index=l,last_index=r-1)
  for p,m in enumerate(group):
   b['k_'+m]=j[p];b['r_'+m]='%.10f'%scores[j[p],p]
  blocks.append(b)
 cuts=[]
 for s in np.unique(np.concatenate([np.arange(q-20,q+21) for q in [k]+list(ks)])):
  row=dict(index=s,time_Myr='%.11f'%t[s])
  for j,u in enumerate(names):
   row['node_'+u]='%.11f'%(np.rad2deg(x[s,j,0])%360)
   row['peri_'+u]='%.11f'%(np.rad2deg(x[s,j,1])%360)
  cuts.append(row)
 write('angles_'+key+'.csv',cuts)
def cases(key,x,t):
 # All particles in each block are massless. Recombination holds the massive trajectories fixed.
 # For leave-one-out aggregation the two choices of the held-out body do not change the training fit.
 stats=[];sub=[]
 for q in product([0,1],repeat=6):
  y=x[:,np.arange(6)+np.array(q)*6]
  D=dist(y)[0];a,b,c,k,j=evaluate(t,D);m=b[j,np.arange(6)];win=m.argmin()
  r=dict(model=key,bits=''.join(map(str,q)),T6=t[k],R6=a[k],excluded=names[win],T5_best=t[j[win]],R5_best=m[win])
  for i,u in enumerate(names):
   r['fit_'+u]=m[i];r['time_'+u]=t[j[i]];r['miss_'+u]=c[j[i],i]
  stats.append(r)
 from collections import Counter
 print(key,'mixes',Counter(s['excluded'] for s in stats))
 write('mix_'+key+'.csv',stats)
def target(x,t,key='target12'):
 # Thermal prediction was set before starting this run, based on local precession slopes.
 # For each test use the other five without drift to choose a date and do not change it.
 for metric,D in zip(['angle_deg','vector_x1000'],dist(x[:,:6])):
  for w in [10,20,50,100]:
   _,_,_,_,j=evaluate(t,D,w)
   for focus,ix in [(2,[2,6,7]),(5,[5,8,9])]:
    for name,h in zip(['zero','predicted','reverse'],ix):
     y=x[:,:6].copy();y[:,focus]=x[:,h]
     a,b,c,k,q=evaluate(t,dist(y)[int(metric!='angle_deg')],w)
     assert q[focus]==j[focus]
     l=j[focus]
     trials.append(dict(member=names[focus],pattern=name,metric=metric,window_kyr=w,rate=float(np.load(rd/(key+'.npz'))['rates'][h]),T5=t[l],R5=b[l,focus],holdout_at_T5=c[l,focus],six_at_T5=a[l],T6=t[k],R6=a[k]))
 for g,h in product([2,6,7],[5,8,9]):
  y=x[:,[0,1,g,3,4,h]]
  a,b,c,k,j=evaluate(t,dist(y)[0])
  joint.append(dict(track_533837=g,track_824553=h,T6=t[k],R6=a[k]))
def passes(key):
 z=np.load(rd/(key+'.npz'))
 with (rd/(key+'_pass.csv')).open() as f:
  rows=list(csv.DictReader(f))
 for j,u in enumerate(z['tags']):
  for code in ['1','4']:
   m=[r for r in rows if int(r['track'])==j and r['body']==code]
   if not m:continue
   hit=min(m,key=lambda r:float(r['chord_au']))
   distances=np.array([float(r['chord_au']) for r in m])
   encounters.append(dict(model=key,track=u,perturber=code,chords_under_015=len(m),under_001=sum(distances<.001),nearest_chord_au=hit['chord_au'],time_yr=hit['lookback_yr'],length_at_closest_step_au=abs(z['dt'])*float(hit['speed_au_day'])))
if __name__=='__main__':
 out.mkdir(exist_ok=True)
 results=[];blocks=[];trials=[];joint=[];encounters=[]
 keys=['base12','step10']+C+['spin12','target12','anchors']
 for key in keys:
  f=rd/(key+'.npz')
  if '--partial' in sys.argv and (not f.exists() or len(np.load(f)['data'])!=(2001 if key=='anchors' else 10001)):continue
  x,t=load(key);assert len(t)==(2001 if key=='anchors' else 10001)
  if key=='anchors':
   for j in [0,6,12]:record('ref'+str(np.load(f)['tags'][j]),x[:,j:j+6],t)
  elif key=='spin12':
   record('spinA',x[:,:6],t);record('spinB',x[:,6:12],t)
  elif key=='target12':target(x,t)
  else:record(key,x[:,:6],t)
  if key in ['cv10','spin12']:
   if key=='cv10':record('cov10',x[:,6:],t)
   cases(key,x,t)
  if key in ('cv8','cv10','rev12','hyb12','spin12','target12'):passes(key)
 write('omissions.csv',results);write('blocks.csv',blocks);write('targeted.csv',trials);write('joint.csv',joint);write('encounters.csv',encounters)
