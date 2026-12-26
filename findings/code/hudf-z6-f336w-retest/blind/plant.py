# plant.py: places for 28.52 mag planted sources: random empty places of the new stack, at least 2.4 arcsec from each other and 2 from the ten galaxies
from phot import *
q=np.load(B+'out/new.npz'); names,gx,gy=gal(); X,Y=q['X']+G['x0'],q['Y']+G['y0']; px,py=[],[]; rng=np.random.default_rng(2852)
for i in rng.permutation(len(X)):
    if len(px)>=700: break
    if np.hypot(gx-X[i],gy-Y[i]).min()<2/.03: continue
    if px and np.hypot(np.array(px)-X[i],np.array(py)-Y[i]).min()<2.4/.03: continue
    px.append(X[i]); py.append(Y[i])
np.savez(B+'work/plant.npz',x=px,y=py,mag=np.full(len(px),28.52)); print('planted places',len(px))
