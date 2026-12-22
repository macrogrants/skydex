from extrapolate import *
def check():
 d=obs(Path('official.txt').read_text());b=obs(Path('isolated.txt').read_text(),True)
 y=init(pd.read_csv('elements.csv').iloc[0])
 m=pd.read_csv('measure.csv');f=m.assign(site='705',mjd=m.t)
 cf=pd.read_csv('megacam.csv').query("year==2010 and nref>=10 and 0.7 < ratio < 1.5 and peak>3 and z>5").copy()
 c=pd.DataFrame(dict(site="568",mjd=cf.t,ra=cf.ra_obs,dec=cf.dec_obs))
 x,r,e,s,chi,cov=fit(y,d)
 print('published predictions minus measurements for 2010',calc(x,c)(x)[0])
 n=len(c)
 base=pd.read_csv('prediction.csv')
 for sig in [.1,.05,.20]:
  allrows=pd.concat([d,c],ignore_index=True);wt=np.r_[np.full(len(d),.16),np.full(n,np.sqrt(n)*sig)]
  x,r,e,s,chi,cov=fit(y,allrows,wt)
  err,J=calc(x,f)(x);B=J@np.linalg.cholesky(cov)
  print('MPC+CFHT night sigma',sig,'a,q',e[:2],s[:2], 'ITF pred-obs',calc(x,b)(x)[0])
  for yr in [2005,2006,2007]:
   ok=(f.year==yr)&f.held; A=B[ok].mean(axis=0)
   print(yr,'pred shift',err[ok].mean(axis=0),'sigma',np.sqrt((A*A).sum(1)))
  for i,o in enumerate('EN'):
   base['cfht'+str(round(sig*100))+o]=err[:,i]
   if sig==.1:
    for j in range(6):base['cfht'+o+str(j)]=B[:,i,j]
  if sig==.1:np.save('cfstate.npy',x)
 base.to_csv('combined.csv',index=False,float_format='%.9f')
if __name__=='__main__':check()
