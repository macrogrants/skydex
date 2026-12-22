from measure import *
def readbase():
 return mpc(open('2025VN47.mpc'))
def latercut(p):
 return (p.dist<2.5)&(p.rel>.7)&(p.rel<1.30)&(p.sn>=6)&(p.scatter<1.6)
def revise(p):
 m=readbase()
 df=pd.concat([m,p[['site','mjd','ra','dec']]],ignore_index=True)
 sig=np.r_[np.repeat(.08,len(m)),np.repeat(.2,len(p))]
 state,cov=fit(df,np.load('2025VN47.npz')['s'],sig=sig)
 print(elements(state),np.round(residuals(df,state)[-len(p):],3),flush=True)
 return state,cov
if __name__=='__main__':
 p=pd.read_csv('p0.csv')
 s,c=revise(p[latercut(p)])
 np.savez('prediction.npz',s=s,cov=c)
 d,ws=frames(True)
 pp=positions(d,ws,s)
 printpos(pp);pp.to_csv('p1.csv',index=False)
