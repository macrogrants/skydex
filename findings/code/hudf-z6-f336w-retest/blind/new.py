# new.py: circles on the new F336W stack at the ten places, at random empty places, and at the planted sources (if final_inj exists)
from phot import *
from scipy.spatial import cKDTree
tag=sys.argv[1] if len(sys.argv)>1 else ''
names,gx,gy=gal(); C=cat(); rng=np.random.default_rng(336); px=0.03; X0,Y0,NX,NY=G['x0'],G['y0'],G['nx'],G['ny']
T=json.load(open(B+'work/ifnx01mgq.json')); Z=zp(T['PHOTFLAM'],T['PHOTPLAM'])
im=np.load(B+f'work/final{tag}.npy',mmap_mode='r'); w=np.load(B+f'work/final{tag}_wht.npy',mmap_mode='r'); wm=np.median(w[::7,::7][w[::7,::7]>.5*np.percentile(w[::7,::7],99)]); print('zero point',round(Z,3),'median deep weight',wm,'= seconds',wm/RATIO**2)
im=np.array(im); ok=np.array(w>0.02*wm); deep=np.array(w>0.5*wm); mask=np.load(B+'work/newmask.npy') if tag else detmask(im,1/np.sqrt(np.maximum(np.array(w),1e-6*wm)),ok&(np.array(w)>.2*wm),px)|srcmask((NY,NX),1,X0,Y0,C); (np.save(B+'work/newmask.npy',mask) if not tag else None); print('masked share',mask[deep].mean()); x,y=gx-X0,gy-Y0
dep=[float(np.median(w[int(b)-10:int(b)+11,int(a)-10:int(a)+11])/wm) if 11<a<NX-11 and 11<b<NY-11 else 0. for a,b in zip(x,y)]
print('relative depth',dict(zip(names,np.round(dep,2))))
s=(C['MAG_F336W']<25.5)&(C['MAG_F336W']>20); xs,ys=C['X'][s]-1-X0,C['Y'][s]-1-Y0; k=(xs>99)&(ys>99)&(xs<NX-99)&(ys<NY-99); xs,ys=xs[k],ys[k]; f,a=circ(im,ok&deep,xs,ys,.6/px); sk,_=ring(im,ok&~mask,xs,ys,1.2/px,2.4/px); f-=sk*np.pi*(.6/px)**2; dm=Z-2.5*np.log10(np.maximum(f,1e-9))-C['MAG_F336W'][s][k]; g=a/np.pi/(.6/px)**2>.98
print('zero point check n',g.sum(),'median (new - UVUDF catalogue)',np.round(np.nanmedian(dm[g]),3),np.round(np.nanpercentile(dm[g],[16,84]),3))
o,sk=measure(im,ok,mask,x,y,px); cov=(np.array(dep)>.5)&(o[.3][1]>.98)
tree=cKDTree(np.c_[C['X']-1-X0,C['Y']-1-Y0]); X=rng.uniform(5,NX-6,900000); Y=rng.uniform(5,NY-6,900000); k=deep[(Y+.5).astype(int),(X+.5).astype(int)]; X,Y=X[k],Y[k]; d,_=tree.query(np.c_[X,Y]); k=d*.03>.6; X,Y=X[k],Y[k]; k=circ(im,mask,X,Y,.3/px)[1]==0; X,Y=X[k][:60000],Y[k][:60000]
r_,rs=measure(im,ok,mask,X,Y,px); g=np.isfinite(rs)&(r_[.3][1]>.98); n=int(cov.sum()); print('share of each circle under the mask',dict(zip(names,np.round(circ(im,mask,x,y,.3/px)[1]/(np.pi*(.3/px)**2),2).tolist()))); print('covered',n,[a for a,b in zip(names,cov) if b],'empty places',g.sum())
for r in (.3,.15):
    v=njy(r_[r][0][g],Z); F=njy(o[r][0],Z); st=v[rng.integers(0,len(v),(20000,n))].mean(1)
    print(f' r={r}: empty mean {v.mean():.2f} median {np.median(v):.2f} sd {v.std():.2f} robust {1.4826*np.median(abs(v-np.median(v))):.2f}; galaxies',dict(zip(names,np.round(F,1))),f'| mean {F[cov].mean():.2f} +- {st.std():.2f} (stack centre {st.mean():.2f})')
np.savez(B+f'out/new{tag}.npz',gal=np.array([o[.3][0],o[.15][0]]),cov=cov,dep=dep,Z=Z,X=X[g],Y=Y[g],e30=r_[.3][0][g],e15=r_[.15][0][g],sky=rs[g])
