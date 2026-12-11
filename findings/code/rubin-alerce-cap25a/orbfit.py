"""Orbit fitting for distant objects: barycentric Kepler model, topocentric observers, light-time."""
import numpy as np, erfa, re
from scipy.optimize import least_squares
K=0.01720209895
MU=K*K*(1+1/1047.3486+1/3497.898+1/22902.98+1/19412.24+1/328900.56+1/408523.71+1/6023600.+1/3098708.)
CLIGHT=173.144632674  # AU/day
ASEC=206264.806
_obs=None
def load_obs(path='data/mpc/ObsCodes.html'):
    global _obs
    if _obs is None:
        _obs={}
        for line in open(path,encoding='latin-1'):
            if len(line)<30 or line.startswith('<') or line.startswith('Code'): continue
            try:
                _obs[line[0:3]]=(float(line[4:13]),float(line[13:21]),float(line[21:30]))
            except ValueError: pass
    return _obs
RE_AU=6378.137/149597870.7
def observer_bary(mjd,stn):
    """Barycentric equatorial position (AU) of observatories at UTC mjd (arrays)."""
    mjd=np.atleast_1d(np.asarray(mjd,float)); stn=np.atleast_1d(stn)
    tt=mjd+69.184/86400.
    pvh,pvb=erfa.epv00(2400000.5,tt)
    E=pvb['p'].copy()
    obs=load_obs()
    lon=np.array([obs.get(s,(0,0,0))[0] for s in stn]); rc=np.array([obs.get(s,(0,0,0))[1] for s in stn]); rs=np.array([obs.get(s,(0,0,0))[2] for s in stn])
    gmst=erfa.gmst06(2400000.5,mjd,2400000.5,tt)
    lst=gmst+np.radians(lon)
    g=np.stack([rc*np.cos(lst),rc*np.sin(lst),rs],-1)*RE_AU
    # precess of-date -> J2000 (approx; precession matrix)
    rbp=erfa.pmat06(2400000.5,tt)        # GCRS->mean of date
    g2=np.einsum('nji,nj->ni',rbp,g)     # transpose applies of-date -> GCRS
    return E+g2
def kepler(x0,v0,dt,mu=MU):
    """Universal-variable Kepler propagation of a single state to many dt. returns (n,3) pos, vel."""
    dt=np.atleast_1d(np.asarray(dt,float))
    r0=np.linalg.norm(x0); v2=v0@v0; rv=x0@v0
    alpha=2/r0-v2/mu            # 1/a
    s=dt/r0                      # initial guess for universal anomaly-like var (chi)
    sq=np.sqrt(mu)
    chi=sq*dt*abs(alpha) if alpha>0 else sq*dt/r0
    chi=sq*dt/r0
    for _ in range(60):
        psi=chi*chi*alpha
        c2,c3=stumpff(psi)
        r=chi*chi*c2+rv/sq*chi*(1-psi*c3)+r0*(1-psi*c2)
        F=chi**3*c3+rv/sq*chi*chi*c2+r0*chi*(1-psi*c3)-sq*dt
        dchi=F/r
        chi=chi-dchi
        if np.max(np.abs(dchi))<1e-13: break
    psi=chi*chi*alpha; c2,c3=stumpff(psi)
    f=1-chi*chi/r0*c2; g=dt-chi**3/sq*c3
    x=f[:,None]*x0+g[:,None]*v0
    r=np.linalg.norm(x,axis=1)
    gd=1-chi*chi/r*c2; fd=sq/(r*r0)*chi*(psi*c3-1)
    v=fd[:,None]*x0+gd[:,None]*v0
    return x,v
def stumpff(psi):
    psi=np.asarray(psi,float)
    c2=np.empty_like(psi);c3=np.empty_like(psi)
    p=psi>1e-6; n=psi<-1e-6; z=~(p|n)
    sp=np.sqrt(psi[p]); c2[p]=(1-np.cos(sp))/psi[p]; c3[p]=(sp-np.sin(sp))/sp**3
    sn=np.sqrt(-psi[n]); c2[n]=(1-np.cosh(sn))/psi[n]; c3[n]=(np.sinh(sn)-sn)/sn**3
    c2[z]=0.5-psi[z]/24; c3[z]=1/6-psi[z]/120
    return c2,c3
def frame(ra0,dec0):
    ra=np.radians(ra0);dec=np.radians(dec0)
    z=np.array([np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)])
    x=np.array([-np.sin(ra),np.cos(ra),0.0])
    y=np.cross(z,x)
    return np.stack([x,y,z])      # rows: basis vectors
def state_from_p(p,R):
    a,b,g,ad,bd,gd=p
    X=np.array([a/g,b/g,1/g])@R
    V=np.array([ad/g,bd/g,gd/g])@R
    return X,V
def predict(X,V,tref,mjd,O):
    dt=mjd-tref
    lt=np.zeros_like(dt)
    for _ in range(2):
        x,_v=kepler(X,V,dt-lt)
        d=x-O; rho=np.linalg.norm(d,axis=1); lt=rho/CLIGHT
    u=d/rho[:,None]
    ra=np.degrees(np.arctan2(u[:,1],u[:,0]))%360; dec=np.degrees(np.arcsin(u[:,2]))
    return ra,dec,rho,x
def resid(p,R,tref,mjd,O,ra,dec,sig):
    X,V=state_from_p(p,R)
    pra,pdec,_,_=predict(X,V,tref,mjd,O)
    dra=((ra-pra+180)%360-180)*np.cos(np.radians(dec))*3600
    dde=(dec-pdec)*3600
    return np.concatenate([dra/sig,dde/sig])
def elements(X,V,mu=MU):
    """Barycentric a,e,i(deg, ecliptic),q,r,rdot."""
    eps=np.radians(23.4392911);c,s=np.cos(eps),np.sin(eps)
    rot=lambda v:np.array([v[0],c*v[1]+s*v[2],-s*v[1]+c*v[2]])
    x=rot(X);v=rot(V)
    r=np.linalg.norm(x);h=np.cross(x,v)
    en=v@v/2-mu/r; a=-mu/(2*en) if en!=0 else np.inf
    ev=np.cross(v,h)/mu-x/r; e=np.linalg.norm(ev)
    inc=np.degrees(np.arccos(h[2]/np.linalg.norm(h)))
    node=np.degrees(np.arctan2(h[0],-h[1]))%360
    return dict(a=a,e=e,i=inc,q=a*(1-e) if a>0 else np.linalg.norm(h)**2/mu/(1+e),r=r,rdot=x@v/r,node=node)
def fit(mjd,ra,dec,stn,sig=0.2,dgrid=None,bound_prior=True,verbose=False):
    """Fit orbit. returns dict with best p, chi2, rms, state, elements."""
    mjd=np.asarray(mjd,float);ra=np.asarray(ra,float);dec=np.asarray(dec,float)
    sig=np.broadcast_to(np.asarray(sig,float),mjd.shape)
    O=observer_bary(mjd,stn)
    tref=0.5*(mjd.min()+mjd.max())
    i0=np.argmin(np.abs(mjd-tref))
    R=frame(ra[i0],dec[i0])
    if dgrid is None: dgrid=np.array([5,10,20,30,38,45,55,70,90,130,200,400,800])
    best=None
    def fun(p):
        r=resid(p,R,tref,mjd,O,ra,dec,sig)
        if bound_prior:
            X,V=state_from_p(p,R)
            rr=np.linalg.norm(X); ratio=(V@V)*rr/(2*MU)     # KE/|PE|; >1 unbound
            r=np.append(r,10*max(0.0,ratio-1.0)+ (0 if p[2]>0 else 1e3))
        return r
    for d in dgrid:
        g=1/d
        # crude init: position along line of sight of mid obs from observer
        u=np.array([0,0,1.0])@R
        Oi=O[i0]; b=Oi@u; disc=b*b-(Oi@Oi-d*d)
        if disc<0: continue
        X=Oi+(-b+np.sqrt(disc))*u
        Xl=R@X
        p0=np.array([Xl[0]/Xl[2],Xl[1]/Xl[2],1/Xl[2],0,0,0])
        try:
            # stage 1: fix gamma,gdot; fit a,b,adot,bdot
            f1=lambda q:fun(np.array([q[0],q[1],p0[2],q[2],q[3],0.0]))
            s1=least_squares(f1,[p0[0],p0[1],0,0],x_scale=[1e-5,1e-5,1e-7,1e-7])
            p1=np.array([s1.x[0],s1.x[1],p0[2],s1.x[2],s1.x[3],0.0])
            s=least_squares(fun,p1,x_scale=[1e-5,1e-5,1e-4*g*10,1e-7,1e-7,1e-6],max_nfev=200)
        except Exception as ex:
            if verbose: print('fail',d,ex)
            continue
        chi2=float(np.sum(s.fun**2))
        if verbose: print(d,chi2,1/s.x[2])
        if best is None or chi2<best['chi2']:
            best=dict(p=s.x,chi2=chi2,sol=s)
    if best is None: return None
    p=best['p'];X,V=state_from_p(p,R)
    r=resid(p,R,tref,mjd,O,ra,dec,np.ones_like(mjd))
    n=len(mjd)
    best.update(X=X,V=V,tref=tref,R=R,rms=float(np.sqrt(np.mean(r**2))),res=r.reshape(2,n),el=elements(X,V),ndof=2*n-6)
    try:
        J=best['sol'].jac; cov=np.linalg.inv(J.T@J); best['cov']=cov
        best['sig_d']=float(np.sqrt(cov[2,2])/p[2]**2)
    except Exception: best['cov']=None;best['sig_d']=np.nan
    return best
def ephem(fitres,mjd,stn):
    mjd=np.atleast_1d(np.asarray(mjd,float))
    O=observer_bary(mjd,np.broadcast_to(np.atleast_1d(stn),mjd.shape))
    return predict(fitres['X'],fitres['V'],fitres['tref'],mjd,O)
