from analysis import *
from scipy.ndimage import shift
from scipy.stats import chi2
def bootstrap(arr,rep=2000):
 mid=np.median(arr,axis=0)
 x,y,s,a,b=center(mid)
 Gx=GX-x;Gy=GY-y;g=np.exp(-(Gx**2+Gy**2)/(2*s*s))
 J=np.stack([g*Gx*a/s**2,g*Gy*a/s**2,g,np.ones_like(g)],axis=-1)[2:-2,2:-2].reshape(-1,4)
 rng=np.random.default_rng(5389)
 inv=np.linalg.pinv(J)
 pulls=[]
 for ids in rng.integers(0,len(arr),size=(rep,len(arr))):
  resid=(np.median(arr[ids],axis=0)-mid)[2:-2,2:-2]
  pulls.append((inv@resid.ravel())[[1,0]]*.396)
 return np.array([y,x])*.396,np.cov(np.array(pulls).T)
def reduce():
 reg=pd.read_csv('registration.csv')
 stars=pd.read_csv('stars.csv')
 d=pd.read_csv('combined.csv')
 valid=d.held.values
 reg=reg.iloc[:len(d)].copy()
 print('all reference counts',len(stars),'used',stars.ok.sum(),'unique Gaia IDs',stars[stars.ok].Source.nunique(),'range',reg.n.min(),reg.n.max())
 check=stars[(stars.run.isin(d.run[valid]))]
 print('validation MAD',check[['cv_y','cv_x']].abs().median().values*.396,'stars',len(check),'used',check.ok.sum(),'ids',check[check.ok].Source.nunique())
 d=d[valid];reg=reg[valid]
 I=np.loadtxt('stamps.csv',delimiter=',').reshape(-1,19,19)[valid]
 def adjust(k):
  return np.array([shift(im,[-y,-x],order=3,mode='nearest') for im,(x,y) in zip(I,reg[k].values)])
 stack=adjust(['dx','dy']);trans=adjust(['med_x','med_y'])
 rows=[];covs=[];observed=[]
 for y in [2005,2006,2007]:
  ok=d.year.values==y
  ni=stack[ok].reshape(-1,2,19,19).mean(axis=1)
  peak,cov=bootstrap(ni)
  observed.extend(peak);covs.append(cov)
  def centerof(img):return center(np.median(img,0))[[1,0]]*.396
  vals=[y,len(ni),*peak,*np.sqrt(cov.diagonal()),*centerof(trans[ok].reshape(-1,2,19,19).mean(axis=1)),*centerof(stack[ok][::2]),*centerof(stack[ok][1::2])]
  rows.append(vals)
  print(y,'n phi formal SE median-only r i',np.round(vals[1:],4))
 out=pd.DataFrame(rows,columns='year n east north bootE bootN medE medN rE rN iE iN'.split())
 o=np.array(observed)
 S=np.zeros((6,6))
 for n,c in enumerate(covs):S[2*n:2*n+2,2*n:2*n+2]=c
 for label in ['published','night','cfht']:
  name=label if label!='cfht' else 'cfht10'
  A=np.array([d[d.year==y][[label+k+str(j) for j in range(6)]].mean(axis=0) for y in [2005,2006,2007] for k in 'EN'])
  p=d.groupby('year')[[name+'E',name+'N']].mean().to_numpy().ravel()
  C=A@A.T+S;v=o-p
  print(label,'residuals',v.round(3),'orbit sigma',np.sqrt(np.diag(C-S)).round(3),'approximate squared distance',np.round(v@np.linalg.solve(C,v),3))
  for n,k in enumerate('EN'):
   out[label+k]=p[n::2];out[label+'sig'+k]=np.sqrt(np.diag(C-S))[n::2]
  if label=='published':
   for i in range(3):
    a=np.arange(i*2,i*2+2);b=np.setdiff1d(np.arange(6),a)
    predicted=C[np.ix_(a,b)]@np.linalg.solve(C[np.ix_(b,b)],v[b])
    print('omit',2005+i,'prediction',predicted.round(3),'observed minus prediction',np.round(v[a]-predicted,3))
 out.to_csv('calibrated.csv',index=False,float_format='%.7f')
if __name__=='__main__':reduce()
