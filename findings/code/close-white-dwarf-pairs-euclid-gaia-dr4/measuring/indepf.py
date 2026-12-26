"""A5. Second, independent measurement from the same single exposures, written from scratch: no spline star image, nothing from epsf.py/raw.py.
Star image = nine elliptical Gaussians (positions, widths, weights free) fixed in the telescope frame, integrated over the pixel by 3 x 3 sub-points, learned from good single white dwarfs;
every exposure may blur it by its own small extra 2 x 2 covariance. Pair = same image twice. usage: indep.py train | indep.py fit OUT.csv NPROC [names file] [EXPODIR]"""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,glob,numpy as np,pandas as pd,pickle; from scipy.optimize import least_squares; from multiprocessing import Pool
HW=7; J,I=np.mgrid[-HW:HW+1,-HW:HW+1]; SUB=np.array([(a,b) for a in (-1/3,0,1/3) for b in (-1/3,0,1/3)]); PIX=np.stack([I.ravel(),J.ravel()],1).astype(float); NG=9
def read(f):
    d=np.load(f); z=d['z'].astype(float); Y,X=np.indices(z.shape); r=np.hypot(Y-20,X-20); b=np.median(z[r>13]); s=1.4826*np.median(abs(z[r>13]-b)); q=np.where(r<6,z,-1e9); iy,ix=np.unravel_index(q.argmax(),z.shape)
    if z[iy,ix]>.6*float(d['sat']) or min(ix,iy)<HW or max(ix,iy)>40-HW: return None
    st=(z[iy-HW:iy+HW+1,ix-HW:ix+HW+1]-b).ravel(); cd=d['cd']*3600; pa=np.radians(float(d['pa'])); Rm=np.array([[np.cos(pa),-np.sin(pa)],[np.sin(pa),np.cos(pa)]])   # sky (east, north) -> telescope frame
    A=Rm@cd; keep=np.hypot(PIX[:,0],PIX[:,1])<6.6; return dict(f=os.path.basename(f),z=st[keep],p=PIX[keep],A=A,R=Rm,sky=s,gain=float(d['gain']),pa=float(d['pa']))
def comps(t):   # NG components: x,y (arcsec), log s1, log s2, angle, log weight
    t=t.reshape(NG,6); w=np.exp(t[:,5]-t[:,5].max()); w/=w.sum(); c,s=np.cos(t[:,4]),np.sin(t[:,4]); a,b=np.exp(2*t[:,2]),np.exp(2*t[:,3]); return t[:,:2],np.stack([np.stack([c*c*a+s*s*b,c*s*(a-b)],-1),np.stack([c*s*(a-b),s*s*a+c*c*b],-1)],-2),w
def image(s,C,off,ex):   # unit star at telescope offset off (arcsec) from the brightest pixel, extra covariance ex (xx,yy,xy in 1e-3 arcsec^2)
    m,S,w=C; E=np.array([[ex[0],ex[2]],[ex[2],ex[1]]])*1e-3; S=S+E; det=S[:,0,0]*S[:,1,1]-S[:,0,1]**2; o=0.
    if (det<=1e-9).any(): det=np.clip(det,1e-9,None)
    g=s.get('grid')
    if g is None: g=s['grid']=((s['p'][:,None,:]+SUB[None])@s['A'].T)   # (npix,9,2)
    for k in range(NG):
        d=g-off-m[k]; q=(S[k,1,1]*d[...,0]**2+S[k,0,0]*d[...,1]**2-2*S[k,0,1]*d[...,0]*d[...,1])/det[k]; o=o+w[k]*np.exp(-.5*np.clip(q,0,200)).mean(1)/(2*np.pi*np.sqrt(det[k]))
    return o*.01
def sig(s,m): m=np.clip(m,0,None); return np.sqrt(s['sky']**2+m/s['gain']+(.025*m)**2+(.0015*m.max())**2)
def start(s): z=np.clip(s['z'],0,None)*(np.hypot(*s['p'].T)<2.6); return np.r_[s['A']@((z[:,None]*s['p']).sum(0)/z.sum()),s['z'].sum()]
def train():
    G=pd.concat([pd.read_csv('pilot/sample.csv'),pd.read_csv('pilot/sample2.csv')]).drop_duplicates('name').set_index('name').grp; T=[]
    for f in sorted(glob.glob('pilot/expo/*.npz')):
        n=os.path.basename(f).rsplit('_',1)[0]
        if str(G.get(n,'')).startswith('good'): s=read(f); T+= [s] if s else []
    print(len(T),'training exposures',flush=True); th=np.array([[0,0,np.log(.055),np.log(.06),0,0],[0,0,np.log(.09),np.log(.1),0,-.7],[.02,.02,np.log(.18),np.log(.2),0,-2.3],[-.02,0,np.log(.3),np.log(.32),0,-3],[0,.05,np.log(.12),np.log(.1),0,-2.5],[.15,0,np.log(.05),np.log(.05),0,-3.5],[-.08,.13,np.log(.05),np.log(.05),0,-3.5],[-.08,-.13,np.log(.05),np.log(.05),0,-3.5],[0,0,np.log(.045),np.log(.05),0,-.5]]).ravel(); P=np.array([np.r_[start(s),0,0,0] for s in T])
    for it in range(14):
        C=comps(th)
        for i,s in enumerate(T):   # each star: place, light, own blur
            e=sig(s,s['z'] if it==0 else P[i,2]*image(s,C,P[i,:2],P[i,3:])); f=lambda p:np.r_[(p[2]*image(s,C,p[:2],p[3:])-s['z'])/e,p[3:]/.6]; r=least_squares(f,P[i],x_scale=np.r_[.01,.01,.1*abs(P[i,2]),.3,.3,.3],loss='soft_l1',f_scale=4,max_nfev=15); P[i]=r.x; s['e']=e; s['c']=np.mean(np.clip(r.fun[:len(e)],-20,20)**2)
        c=np.array([s['c'] for s in T]); use=[i for i in range(len(T)) if c[i]<3*np.median(c)]; print(it,'chi2 per pixel median %.2f 90%% %.2f'%(np.median(c),np.quantile(c,.9)),flush=True)
        def F(t): C=comps(t); return np.concatenate([np.clip((P[i,2]*image(T[i],C,P[i,:2],P[i,3:])-T[i]['z'])/T[i]['e'],-15,15) for i in use])
        r=least_squares(F,th,x_scale=np.tile([.01,.01,.1,.1,.3,.3],NG),max_nfev=6); th=r.x
    pickle.dump(th,open('data/indep_psf.pkl','wb')); print(th.reshape(NG,6).round(3)); print('own blur scatter',P[:,3:].std(0).round(3))
def solve(a):
    n,S,th=a; C=comps(th); k=len(S)
    for s in S: s['e']=sig(s,s['z'])
    def model(p,i,two):
        s=S[i]; q=p[6*i:6*i+6]; m=image(s,C,q[:2],q[3:])
        if two: d=s['R']@p[-3:-1]; m=m+p[-1]*image(s,C,q[:2]+d,q[3:])
        return q[2]*m
    def f(p,two): return np.concatenate([(model(p,i,two)-S[i]['z'])/S[i]['e'] for i in range(k)]+[p[6*i+3:6*i+6]/.6 for i in range(k)])
    nz=[len(s['z']) for s in S]; oo=np.r_[0,np.cumsum(nz)]; F0=np.array([s['z'].sum() for s in S])
    def jac(p,two):   # finite differences, one step for the same parameter of all exposures at once
        n=len(p); J=np.zeros((oo[-1]+3*k,n)); b=f(p,two)
        for j in range(6):
            h=np.zeros(n); st=1e-4*F0 if j==2 else np.full(k,1e-5); h[6*np.arange(k)+j]=st; d=f(p+h,two)-b
            for i in range(k): J[oo[i]:oo[i+1],6*i+j]=d[oo[i]:oo[i+1]]/st[i]; J[oo[-1]+3*i:oo[-1]+3*i+3,6*i+j]=d[oo[-1]+3*i:oo[-1]+3*i+3]/st[i]
        if two:
            for j in (n-3,n-2,n-1): h=np.zeros(n); h[j]=-1e-5 if p[j]>1.04 else 1e-5; J[:,j]=(f(p+h,two)-b)/h[j]
        return J
    sc=np.concatenate([np.r_[.01,.01,.1*s['z'].sum(),.3,.3,.3] for s in S]); p0=np.concatenate([np.r_[start(s),0,0,0] for s in S]); r1=least_squares(f,p0,args=(False,),jac=jac,x_scale=sc,loss='soft_l1',f_scale=4,max_nfev=30); best=None; sc2=np.r_[sc,.02,.02,.1]
    for r0 in (.17,.32,.5):
        for t in np.arange(8)*np.pi/4:   # (the first version ran six of the eight angles twice)
            p=np.r_[r1.x,r0*np.sin(t),r0*np.cos(t),.3]
            for i in range(k): p[6*i:6*i+2]-=.23*(S[i]['R']@p[-3:-1]); p[6*i+2]/=1.3
            lo=np.full(len(p),-np.inf); hi=np.full(len(p),np.inf); lo[-3:]=[-.8,-.8,0]; hi[-3:]=[.8,.8,1.05]
            r=least_squares(f,p,args=(True,),jac=jac,bounds=(lo,hi),x_scale=sc2,loss='soft_l1',f_scale=4,max_nfev=12)
            if best is None or r.cost<best.cost: best=r
    r=least_squares(f,best.x,args=(True,),jac=jac,bounds=(lo,hi),x_scale=sc2,loss='soft_l1',f_scale=4,max_nfev=40); dx,dy,q=r.x[-3:]; npx=sum(len(s['z']) for s in S)
    try: cov=np.linalg.inv(r.jac.T@r.jac)*max(1,2*r.cost/npx); es=np.sqrt(np.diag(cov))[-3:]
    except Exception: es=[np.nan]*3
    return dict(name=n,nexp=k,i_sep=np.hypot(dx,dy),i_pa=np.degrees(np.arctan2(dx,dy))%360,i_ratio=q,i_gain=2*(r1.cost-r.cost)/npx,i_c2=2*r.cost/npx,i_ex=es[0],i_ey=es[1],i_eq=es[2])
if __name__=='__main__':
    if sys.argv[1]=='train': train(); sys.exit()
    th=pickle.load(open('data/indep_psf.pkl','rb')); A={}; only=set(open(sys.argv[4]).read().split()) if len(sys.argv)>4 else None; D=sys.argv[5] if len(sys.argv)>5 else 'expo'
    for f in sorted(glob.glob(D+'/*.npz')):
        n=os.path.basename(f).rsplit('_',1)[0]
        if only and n not in only: continue
        s=read(f)
        if s: A.setdefault(n,[]).append(s)
    J2=[(n,v[:4],th) for n,v in A.items() if len(v)>=2]; print(len(J2),flush=True)
    with Pool(int(sys.argv[3])) as p: R=pd.DataFrame([x for x in p.imap_unordered(solve,J2)])
    R.to_csv(sys.argv[2],index=False); print(R.sort_values('i_gain',ascending=False).round(3).to_string())
