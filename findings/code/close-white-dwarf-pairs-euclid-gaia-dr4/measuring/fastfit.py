"""Same model, same starts, same bounds as epsf.fit1/fit2, but with exact derivatives (the pilot let scipy estimate them), about ten times faster. `python fastfit.py` compares it with the pilot's results."""
import numpy as np,epsf as E; from scipy.optimize import least_squares
def dbs(t): return np.stack([-3*(1-t)**2,9*t**2-12*t,-9*t**2+6*t+3,3*t**2],-1)/6
OF=np.arange(-1,3); 
def evd(C,x0,y0,ca,sa):
    dx,dy=E.PX-x0,E.PY-y0; u=(ca*dx+sa*dy)*E.OS+E.RG; v=(ca*dy-sa*dx)*E.OS+E.RG; iu=np.clip(np.floor(u).astype(int),1,E.G-3); iv=np.clip(np.floor(v).astype(int),1,E.G-3); tu=np.clip(u-iu,0,1); tv=np.clip(v-iv,0,1); wu,wv,du,dv=E.bspl(tu),E.bspl(tv),dbs(tu),dbs(tv)
    P=C[:,(iv[:,None,None]+OF[None,:,None])*E.G+(iu[:,None,None]+OF[None,None,:])]   # (K+1,npix,4,4)
    A=np.einsum('kpvu,pu->kpv',P,wu); B=np.einsum('kpvu,pu->kpv',P,du); e=np.einsum('kpv,pv->pk',A,wv); gu=np.einsum('kpv,pv->pk',B,wv)*E.OS; gv=np.einsum('kpv,pv->pk',A,dv)*E.OS
    return e,-ca*gu+sa*gv,-sa*gu-ca*gv   # value, d/dx0, d/dy0
def fit1(s,C,Sw,it=3):
    K=len(C)-1; ca,sa=np.cos(np.radians(s['pa'])),np.sin(np.radians(s['pa'])); m=np.clip(s['z'],0,None); p=np.r_[s.get('p1',np.r_[0,0,s['z'].sum(),np.zeros(K)])[:3],np.zeros(K)]; I=np.diag(1/Sw)
    for _ in range(it):
        e=E.err(s,m); mem={}
        def g(p):
            k=p.tobytes()
            if mem.get('k')!=k: mem.update(k=k,v=evd(C,p[0],p[1],ca,sa))
            return mem['v']
        f=lambda p:np.r_[(p[2]*(g(p)[0]@np.r_[1,p[3:]])-s['z'])/e,p[3:]/Sw]
        def J(p): a,b,c=g(p); q=np.r_[1,p[3:]]; return np.vstack([np.c_[p[2]*(b@q),p[2]*(c@q),a@q,p[2]*a[:,1:]]/e[:,None],np.c_[np.zeros((K,3)),I]])
        r=least_squares(f,p,jac=J,x_scale=np.r_[.1,.1,abs(p[2])*.1+1e-9,Sw],method='trf',max_nfev=40); p=r.x; m=p[2]*(E.ev(C,p[0],p[1],s['pa'])@np.r_[1,p[3:]])
    return p,2*r.cost,m
def fit2(s,C,Sw,starts=8):
    K=len(C)-1; ca,sa=np.cos(np.radians(s['pa'])),np.sin(np.radians(s['pa'])); p1,c1,m1=fit1(s,C,Sw); e=E.err(s,m1); best=None; F=p1[2]; I=np.c_[np.zeros((K,6)),np.diag(1/Sw)]; mem={}
    def g(p):
        k=p.tobytes()
        if mem.get('k')!=k: mem.update(k=k,v=(evd(C,p[0],p[1],ca,sa),evd(C,p[3],p[4],ca,sa)))
        return mem['v']
    def f(p): a,b=g(p); k=np.r_[1,p[6:]]; return np.r_[(p[2]*(a[0]@k)+p[5]*(b[0]@k)-s['z'])/e,p[6:]/Sw]
    def J(p): a,b=g(p); k=np.r_[1,p[6:]]; return np.vstack([np.c_[p[2]*(a[1]@k),p[2]*(a[2]@k),a[0]@k,p[5]*(b[1]@k),p[5]*(b[2]@k),b[0]@k,p[2]*a[0][:,1:]+p[5]*b[0][:,1:]]/e[:,None],I])
    lo=np.r_[-4,-4,0,-7,-7,0,-8*Sw]; hi=np.r_[4,4,3*F,7,7,3*F,8*Sw]; xs=np.r_[.1,.1,.1*F,.1,.1,.1*F,Sw]
    for r0,fr in ((1.5,.4),(3.5,.15)):
        for t in np.arange(starts)*2*np.pi/starts:
            q=np.r_[p1[0]-fr*r0*np.cos(t),p1[1]-fr*r0*np.sin(t),F*(1-fr),p1[0]+(1-fr)*r0*np.cos(t),p1[1]+(1-fr)*r0*np.sin(t),F*fr,p1[3:]]
            try: r=least_squares(f,np.clip(q,lo+1e-6,hi-1e-6),jac=J,bounds=(lo,hi),x_scale=xs,max_nfev=25)
            except Exception: continue
            if best is None or r.cost<best.cost: best=r
    r=least_squares(f,best.x,jac=J,bounds=(lo,hi),x_scale=xs,max_nfev=80); p=r.x
    if p[5]>p[2]: p=np.r_[p[3:6],p[:3],p[6:]]
    dx,dy=p[3]-p[0],p[4]-p[1]; return dict(c1=c1,c2=2*r.cost,sep=.1*np.hypot(dx,dy),pa=np.degrees(np.arctan2(-dx,dy))%360,ratio=p[5]/p[2],p=p,p1=p1)
if __name__=='__main__':
    import pandas as pd,pickle,time
    M=pickle.load(open('pilot/psf_K3.pkl','rb')); PA=pd.read_csv('pilot/pa.csv').set_index('name'); D=pd.read_parquet('pilot/fits_K3.parquet'); n=len(E.PX); D=D[(D.kind=='real')&(D.k==0)]; D['s']=(D.c1-D.c2)/D.c2*n
    a=D[(D.s>300)&(D.c2/n<12)&D.sep.between(.13,.6)]; b=D[D.grp=='good'].sample(25,random_state=1); t=time.time(); R=[]
    for x in pd.concat([a,b]).itertuples(): s=E.load(f'pilot/fits/{x.name}.fits'); s['pa']=PA.pa[x.name]; o=fit2(s,*M[0]); R.append((x.name,x.grp,x.s,(o['c1']-o['c2'])/o['c2']*n,x.sep,o['sep'],x.pa,o['pa'],x.ratio,o['ratio'],x.c2/n,o['c2']/n))
    R=pd.DataFrame(R,columns='name grp s0 s1 sep0 sep1 pa0 pa1 q0 q1 c0 c1'.split()); print('%.2f s a star'%((time.time()-t)/len(R))); print(R.round(3).to_string())
