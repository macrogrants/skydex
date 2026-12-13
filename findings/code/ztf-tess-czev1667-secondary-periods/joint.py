from modes import *
rng=np.random.default_rng(1928)
for folder,idpart,f,g in [('ds','040137',10.235967370625051,10.182142407476512),('fifth','054829',10.395207776641382,12.925144925411754)]:
 z=pd.read_csv(next(Path('ds').glob('*'+idpart+'*csv')))
 for band in ('zg','zr'):
  t,y=data(z,band);X=design(t+1000.0008,f,g);b=np.linalg.lstsq(X,-y,rcond=None)[0];phi=np.angle(b[5]+1j*b[10])
  print(folder,band,'phase',phi/(2*np.pi))
 for L in (1,3):
  scores=[]
  for path in sorted(Path(folder).glob('00*.zip.npz')):
   a=np.load(path);t=a['t'];B=a['B'];Y=a['partial']-np.sin(2*np.pi*t*g)*B[4,-1].real-np.cos(2*np.pi*t*g)*B[4,-1].imag
   H=np.floor(2*t).astype(int);H-=H.min()
   X=design(t,f)[:,1:]
   def residual(q):
    return q-np.bincount(H,weights=q)[H]/np.bincount(H)[H]
   X=np.stack([residual(c) for c in X.T],axis=1)
   v=residual(np.sin(2*np.pi*t*g+phi))
   v-=X@np.linalg.lstsq(X,v,rcond=None)[0]
   Y+=abs(B[4,-1])*residual(np.sin(2*np.pi*t*g+np.angle(B[4,-1])))
   d=(t//L).astype(int)
   vals=np.bincount(d-d.min(),weights=v*Y)/(v@v)/abs(B[0,-1]);scores.extend(vals[vals!=0])
   print(path,L,'projected fraction',sum(vals))
  scores=np.array(scores);n=sum(np.count_nonzero((rng.choice([-1.,1.],(1000,len(scores)))@scores)>=sum(scores)) for _ in range(100))
  print(folder,L,'blocks',len(scores),'at least observed',n)
