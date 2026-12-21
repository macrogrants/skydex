"""Conditional resampling of observed DESI sightlines. Seed and donor rules are explicit."""
from survey import *
from scipy.stats import binomtest
d=np.load('sky.npz')
ra,dec,z,tid,mag,main,t,ang=[d[k] for k in ['ra','dec','z','tid','mag','main','t','ang']]
u,ix=np.unique(t,return_inverse=True);ix=ix.reshape(t.shape)
a,b,c=[np.flatnonzero(tid==39627745021400000+n).item() for n in (761,804,959)]
w=np.flatnonzero(np.all(t==[a,b,c],axis=1)).item()
assert 25.94<max(ang[w])<25.95
test=['220kpc_940','220kpc_1500','30arcsec_1500']
eligible=(np.arange(len(z))>=0);eligible[u]=False
# Only identified quasars with successful spectroscopy can be donors.
# Fixed positions include spatially varying coverage, incomplete tiling and collisions.
sky=cKDTree(np.array([np.cos(np.deg2rad(ra))*np.cos(np.deg2rad(dec)),np.sin(np.deg2rad(ra))*np.cos(np.deg2rad(dec)),np.sin(np.deg2rad(dec))]).T)
def pool(k,sl):
 for radius in [5,10,20,180]:
  l=np.array(sky.query_ball_point(sky.data[k],2*np.sin(np.deg2rad(radius/2))))
  sub=eligible[l]&(main[l]==main[k])&(np.abs(mag[l]-mag[k])<=.5)
  if sl:sub&=(np.floor(z[l]*5)==np.floor(z[k]*5))
  if sub.sum()>=100:break
 return z[l[sub]],radius
def ci(k):
 x=binomtest(int(k),N).proportion_ci()
 return [float(v) for v in x]
trials=[];anchors=[];donors=[];catalog=[];pertrial={}
for i in np.flatnonzero(score(z[t],ang)[1]):
 catalog.append(dict(ids=' '.join(map(str,tid[t[i]])),max_kpc=dist(z[t[i]],ang[i]),max_kms=dv(min(z[t[i]]),max(z[t[i]])),max_arcsec=ang[i].max()))
save('compact',catalog)
for mode,sl in [('field',False),('same_bin',True)]:
 rng=np.random.default_rng(883109+int(sl))
 pools=[]
 for k in u:
  v,r=pool(k,sl);pools.append(v)
  donors.append(dict(mode=mode,tid=tid[k],n=len(v),radius_deg=r,rmag=mag[k],z=z[k]))
 assert min(map(len,pools))>0
 observed=score(z[t],ang)
 for j in range(3):
  v=pools[ix[w,j]]
  left,right=np.delete(z[t[w]],j)
  def hits(y):
   return (dv(left,y)<=940)&(dv(right,y)<=940)&(dv(left,right)<=940)
  good=hits(v);k=hits(rng.choice(v,N)).sum()
  # independent analytic endpoints for the redshift interval given the two fixed z
  f=(2*C+940)/(2*C-940)
  lo=(1+max(left,right))/f-1;hi=(1+min(left,right))*f-1
  assert good.sum()==np.sum((v>=lo)&(v<=hi))
  anchors.append(dict(model=mode,fixed='ABC'.replace('ABC'[j],''),redrawn='ABC'[j],z_low=lo,z_high=hi,donors=len(v),compatible=good.sum(),exact_fraction=good.mean(),mc_hits=k,mc_trials=N))
 # Count each possible observed pair, treating the remaining vertex as a possible unrelated neighbor.
 # A triangle passing more than one orientation is counted once per orientation in opportunity sums.
 accum=np.zeros((2,3,N),dtype=np.int16)
 for start in range(0,N,2000):
  ns=min(N-start,2000);part=slice(start,start+ns)
  fake=np.stack([rng.choice(v,ns) for v in pools],axis=1)[:,ix]
  for q,hit in enumerate(score(fake,ang)):accum[0,q,part]=hit.sum(axis=1)
  for j in range(3):
   rem=np.delete(t,j,axis=1)
   sel=dv(z[rem[:,0]],z[rem[:,1]])<=1500
   mixed=np.broadcast_to(z[t[sel]],(ns,sel.sum(),3)).copy()
   mixed[:,:,j]=fake[:,sel,j]
   for q,hit in enumerate(score(mixed,ang[sel])):accum[1,q,part]+=hit.sum(axis=1)
 pertrial[mode]=accum
 for idx,setting in enumerate(['all_random','pair_opportunities']):
  for q,label in enumerate(test):
   n=accum[idx,q];k=(n>0).sum();observed_n=observed[q].sum()
   low,high=ci(k)
   # Anchor sums count opportunities, so do not compare to observed unique counts.
   trials.append(dict(model=mode,simulation=setting,window=label,observed_unique=observed_n,draws=N,mean_events=n.mean(),at_least_one=k,frequency=k/N,mc_low=low,mc_high=high,max_events=n.max(),at_least_observed=(n>=observed_n).sum() if not idx else 'NA'))
 print(mode,anchors[-1],trials[-6],trials[-3],flush=True)
save('donors',donors);save('anchored',anchors);save('trials',trials)
np.savez_compressed('counts.npz',**pertrial)
