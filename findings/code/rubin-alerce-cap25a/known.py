"""Known distant objects: load MPC Distant.txt, propagate (barycentric Kepler) and match."""
import numpy as np, erfa, sys
sys.path.insert(0,'code')
from orbfit import MU, K, stumpff, observer_bary, CLIGHT
def unpack_epoch(s):
    c={'I':1800,'J':1900,'K':2000}[s[0]]; y=c+int(s[1:3])
    f=lambda ch: int(ch) if ch.isdigit() else ord(ch)-55
    m=f(s[3]); d=f(s[4])
    a=(14-m)//12; y2=y+4800-a; m2=m+12*a-3
    jdn=d+(153*m2+2)//5+365*y2+y2//4-y2//100+y2//400-32045
    return jdn-2400001.0+0.5-0.5   # 0h TT
def load(path='data/mpc/Distant.txt'):
    rows=[]
    for line in open(path,encoding='latin-1'):
        if len(line)<160: continue
        try:
            H=float(line[8:13]) if line[8:13].strip() else np.nan
            ep=unpack_epoch(line[20:25])
            M,w,Om,i,e,n,a=[float(line[a:b]) for a,b in [(26,35),(37,46),(48,57),(59,68),(70,79),(80,91),(92,103)]]
        except Exception: continue
        rows.append((line[0:7].strip(),line[166:194].strip(),H,ep,M,w,Om,i,e,a))
    return rows
def states(rows):
    """heliocentric elements -> barycentric equatorial state at each object's epoch"""
    n=len(rows)
    ep=np.array([r[3] for r in rows]);M=np.radians([r[4] for r in rows]);w=np.radians([r[5] for r in rows]);Om=np.radians([r[6] for r in rows])
    inc=np.radians([r[7] for r in rows]);e=np.array([r[8] for r in rows]);a=np.array([r[9] for r in rows])
    E=M.copy()
    for _ in range(100): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    mu=K*K
    xp=a*(np.cos(E)-e); yp=a*np.sqrt(1-e*e)*np.sin(E)
    rr=a*(1-e*np.cos(E)); nmo=np.sqrt(mu/a**3)
    vxp=-a*nmo*np.sin(E)*a/rr; vyp=a*nmo*np.sqrt(1-e*e)*np.cos(E)*a/rr
    cw,sw,cO,sO,ci,si=np.cos(w),np.sin(w),np.cos(Om),np.sin(Om),np.cos(inc),np.sin(inc)
    P=np.stack([cw*cO-sw*sO*ci,cw*sO+sw*cO*ci,sw*si],-1); Q=np.stack([-sw*cO-cw*sO*ci,-sw*sO+cw*cO*ci,cw*si],-1)
    x=xp[:,None]*P+yp[:,None]*Q; v=vxp[:,None]*P+vyp[:,None]*Q
    eps=np.radians(23.4392911);c,s=np.cos(eps),np.sin(eps)
    rot=lambda u:np.stack([u[:,0],c*u[:,1]-s*u[:,2],s*u[:,1]+c*u[:,2]],-1)
    x=rot(x);v=rot(v)
    pvh,pvb=erfa.epv00(2400000.5,ep)
    sunp=pvb['p']-pvh['p']; sunv=pvb['v']-pvh['v']
    return x+sunp,v+sunv,ep
def kepler_multi(x0,v0,dt,mu=MU):
    """many states, each with its own dt"""
    r0=np.linalg.norm(x0,axis=1); v2=(v0*v0).sum(1); rv=(x0*v0).sum(1)
    alpha=2/r0-v2/mu; sq=np.sqrt(mu)
    chi=sq*dt*np.where(alpha>0,alpha,1/r0)
    for _ in range(80):
        psi=chi*chi*alpha; c2,c3=stumpff(psi)
        r=chi*chi*c2+rv/sq*chi*(1-psi*c3)+r0*(1-psi*c2)
        F=chi**3*c3+rv/sq*chi*chi*c2+r0*chi*(1-psi*c3)-sq*dt
        dchi=F/r; chi=chi-dchi
        if np.nanmax(np.abs(dchi))<1e-12: break
    psi=chi*chi*alpha; c2,c3=stumpff(psi)
    f=1-chi*chi/r0*c2; g=dt-chi**3/sq*c3
    return f[:,None]*x0+g[:,None]*v0
class Known:
    def __init__(self):
        self.rows=load(); self.x,self.v,self.ep=states(self.rows)
        self.name=np.array([r[1] or r[0] for r in self.rows]); self.H=np.array([r[2] for r in self.rows])
        ok=np.array([(r[9]>0) and (r[8]<1) for r in self.rows]); self.ok=ok
    def radec(self,mjd,stn='500'):
        O=observer_bary([mjd],[stn])[0]
        lt=np.zeros(len(self.x))
        for _ in range(2):
            x=kepler_multi(self.x,self.v,mjd-self.ep-lt)
            d=x-O; rho=np.linalg.norm(d,axis=1); lt=rho/CLIGHT
        u=d/rho[:,None]
        return np.degrees(np.arctan2(u[:,1],u[:,0]))%360,np.degrees(np.arcsin(u[:,2])),rho
    def match(self,mjd,ra,dec,tol=0.1,stn='500'):
        kra,kde,rho=self.radec(mjd,stn)
        sep=np.hypot(((kra-ra+180)%360-180)*np.cos(np.radians(dec)),kde-dec)
        j=np.where(sep<tol)[0]
        return [(self.name[k],float(sep[k]*3600),float(rho[k]),float(self.H[k])) for k in j[np.argsort(sep[j])]]
if __name__=='__main__':
    k=Known(); print(len(k.rows))
    # test: ED138 at 2026-11-07.797869 => 18 11 55.750 -42 10 25.29 (M21)
    print(k.match(61351.797869,15*(18+11/60+55.75/3600),-(42+10/60+25.29/3600),tol=0.5,stn='M21'))
    print(k.match(58000.0,0,0,tol=3))
