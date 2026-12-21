import os,numpy as np,pandas as pd
from astropy.time import Time
from scipy.optimize import least_squares
from scipy.integrate import solve_ivp
d=pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)),'detections.csv'));d=d.reset_index(drop=True)
obs=np.array([[0.8627735549921,0.4694423117308,0.2028829933830],[0.8626205970422,0.4696696654034,0.2029823442937],[0.8624692323930,0.4698945058624,0.2030805972958],[0.8623161287310,0.4701217829986,0.2031799154414],[0.8620107104192,0.4705747267459,0.2033778489668],[0.7846960408500,0.5698466531359,0.2467915735876],[0.7845999269982,0.5699542537945,0.2468386644549],[0.7845033955864,0.5700622887130,0.2468859454487],[0.7837804445113,0.5708703368507,0.2472395864445],[0.7836366140693,0.5710308754762,0.2473098464211]])
t=Time(list(d.mid_UTC)).tdb.jd; t0=t[0]
ra=np.radians(d.ra_deg.values);de=np.radians(d.dec_deg.values)
GM=2.959122082855911e-4; c=173.1446326846693  # AU/day
def u(a,b): return np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)])
def prop(x0,v0,ts):
    f=lambda tt,y:np.r_[y[3:],-GM*y[:3]/np.linalg.norm(y[:3])**3]
    s=solve_ivp(f,(0,max(ts.max(),1e-9)),np.r_[x0,v0],t_eval=None,dense_output=True,rtol=1e-11,atol=1e-14)
    out=[];
    for tt in ts:
        out.append(s.sol(tt)[:3] if tt>0 else (s.sol(0)[:3] if tt==0 else None))
    return out
def model(p,rho):
    da,dd,vx,vy,vz=p
    a0=ra[0]+da*1e-6;d0=de[0]+dd*1e-6
    x0=obs[0]+rho*u(a0,d0); v0=np.array([vx,vy,vz])*1e-3
    res=[]
    # light time: object position at emission time te = t - dist/c ; x0 refers to emission time of first obs
    te0=t0-rho/c
    for i in range(len(t)):
        dist=rho
        for _ in range(2):
            te=t[i]-dist/c
            f=lambda tt,y:np.r_[y[3:],-GM*y[:3]/np.linalg.norm(y[:3])**3]
            res.append(None)
            res.pop()
            dt=te-te0
            s=solve_ivp(f,(0,dt) if dt!=0 else (0,1e-9),np.r_[x0,v0],rtol=1e-11,atol=1e-14)
            X=s.y[:3,-1] if dt!=0 else x0
            dist=np.linalg.norm(X-obs[i])
        r=X-obs[i];r/=np.linalg.norm(r)
        a=np.arctan2(r[1],r[0]);b=np.arcsin(r[2])
        res+=[((a-ra[i]+np.pi)%(2*np.pi)-np.pi)*np.cos(de[i])*206264.806/0.03,(b-de[i])*206264.806/0.03]
    return np.array(res)
out=[]
for rho in np.arange(25,70,1.0):
    # initial velocity: circular-ish heliocentric speed guess along apparent motion
    best=None
    for g in ([0,0,0,0,0],):
        # guess: object at rest relative to sun roughly with circular speed perpendicular
        x0=obs[0]+rho*u(ra[0],de[0]);r=np.linalg.norm(x0);vc=np.sqrt(GM/r)
        z=np.array([0,0,1.]);tdir=np.cross(z,x0);tdir/=np.linalg.norm(tdir)
        for sgn in (1,-1):
            p0=[0,0,*(sgn*vc*tdir*1e3)]
            s=least_squares(model,p0,args=(rho,),x_scale=[1,1,1,1,1],max_nfev=200)
            x0=obs[0]+rho*u(ra[0]+s.x[0]*1e-6,de[0]+s.x[1]*1e-6);v=s.x[2:]*1e-3
            E=0.5*v@v-GM/np.linalg.norm(x0)
            if best is None or s.cost<best[0]: best=(s.cost,s.x,E,np.linalg.norm(x0))
    chi2=2*best[0];rms=np.sqrt(chi2/20)*0.03
    out.append((rho,best[3],chi2,rms,best[2]<0))
    print('rho %.0f  r_sun %.1f  chi2 %.1f  rms %.3f"  bound %s'%(rho,best[3],chi2,rms,best[2]<0),flush=True)
