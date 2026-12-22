"""Score both drift signs for 533837 on the time-reversed hybrid backgrounds."""
import measure as m
import numpy as np
import csv,sys
models=['combined12','combined10','draw12']
rates=[0.,-.0001,.0001]
names=['zero','inward','outward']
def analyze(model):
 x,t=m.load(model)
 z=np.load(m.rd/(model+'.npz'))
 assert (len(t)==10001 and t[0]==0 and abs(t[-1]-5)<1.e-6 and
         np.array_equal(z['rates'],[0,0,0,0,0,0,-.0001,.0001]) and
         np.array_equal(x[0,2],x[0,6]) and np.array_equal(x[0,6],x[0,7]))
 origin=m.load('cv10')[0][0,6:12,:5] if model=='draw12' else m.load('cv12')[0][0,:6,:5]
 assert np.max(abs(origin-x[0,:6,:5]))<1.e-10
 # Each six has one of three tracks. Body 2 is absent in the same five used to train each fold.
 history={}
 for p,ix in enumerate([2,6,7]):
  y=x[:,:6].copy();y[:,2]=x[:,ix]
  for metric,D in zip(('angle_deg','vector_x1000'),m.dist(y)):
   for win in (10,20,50,100):
    all6,five,miss,k,j=m.evaluate(t,D,win)
    q=j[2];idx=(metric,win)
    if p==0:history[idx]=(q,five[q,2])
    assert history[idx]==(q,five[q,2])
    f=five[j,np.arange(6)];h=f.argmin()
    r=dict(model=model,pattern=names[p],rate=rates[p],metric=metric,window_kyr=win,T5=t[q],R5=f[2],holdout_at_T5=miss[q,2],six_at_T5=all6[q],T6=t[k],R6=all6[k],best_omission=m.names[h],best_R5=f[h],best_T5=t[j[h]])
    for n,b in zip(m.names,f):r['R5_'+n]=b
    results.append(r)
    if metric=='angle_deg' and win==20:
     print(model,names[p], 't5 %.4f r5 %.4f holdout %.4f six_at_T5 %.4f R6 %.4f best omission %s for R5 %.4f'%(t[q],f[2],miss[q,2],all6[q],all6[k],m.names[h],f[h]))
     for s in range(q-20,q+21):
      node=dict(model=model,pattern=names[p],index=s,time_Myr='%.11f'%t[s])
      for a,u in enumerate(m.names):
       node['node_'+u]='%.11f'%(np.rad2deg(y[s,a,0])%360)
       node['peri_'+u]='%.11f'%(np.rad2deg(y[s,a,1])%360)
      windows.append(node)
 m.passes(model)
if __name__=='__main__':
 results=[];windows=[];m.encounters=[]
 for model in models:analyze(model)
 m.write('combined.csv',results);m.write('combined_windows.csv',windows);m.write('combined_encounters.csv',m.encounters)
