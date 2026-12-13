"""Independent dynamics cross-check. Run with a local JPL de440s.bsp path.
Dependencies: numpy scipy jplephem astropy pyerfa. No network calls.
Approximation: no massive asteroids, UT1=UTC, no polar motion.
"""
import sys, csv, json, hashlib
from pathlib import Path
from astropy.time import Time
import numpy as np
import erfa
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
here=Path(__file__).resolve().parent
kernel=Path(sys.argv[1])
assert hashlib.sha256(kernel.read_bytes()).hexdigest()=='c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2'
spk=SPK.open(str(kernel))
fit=json.loads((here/'orbit.json').read_text())
epoch=fit['epochJD_TDB']
au=149597870.7
# Earth-fixed station vectors from MPC longitude and parallax constants, AU.
site={'691': [-1.3332728879661285e-05, -3.367397667960715e-05, 2.2446671923345764e-05], 'G96': [-1.2788339825050949e-05, -3.368551814409012e-05, 2.275061835293221e-05], 'W84': [1.2132538974408324e-05, -3.4852479912832074e-05, -2.1308780738153916e-05], 'F51': [-3.653799438523035e-05, -1.6072603969775588e-05, 1.4988110491809293e-05], 'F52': [-3.653791633268964e-05, -1.6072569635445067e-05, 1.49881957622342e-05]}
rows=list(csv.DictReader((here/'positions.csv').open()))
def col(k):return np.array([float(r[k]) for r in rows])
itf=np.array([r['code']!='W84' for r in rows])
utc=Time(col('jd_utc'),format='jd',scale='utc')
t=utc.tdb.jd-epoch
R=erfa.c2t06a(utc.tt.jd1,utc.tt.jd2,utc.jd1,utc.jd2,0.,0.)
grid=np.arange(-4650,1890,.5)
def vec(j,i=0):return spk[i,j].compute(epoch,grid).T/au
b=CubicSpline(grid,np.stack([vec(10),vec(1),vec(2),vec(3)+vec(399,3),vec(3)+vec(301,3),*[vec(i) for i in range(4,10)]],1))
obs=b(t)[:,3]+np.einsum('nji,nj->ni',R,[site[r['code']] for r in rows])
sun=np.concatenate(spk[0,10].compute_and_differentiate(epoch))/au
gm=np.array([132712440041.27942,22031.868551,324858.592,398600.435507,4902.800118,42828.375816,126712764.1,37940584.8418,5794556.4,6836527.10058,975.5])*86400**2/au**3
c=173.144632674
def dot(x,y):return (x*y).sum(-1,keepdims=True)
def rhs(time,y):
    y=y.reshape(-1,6)
    v=y[:,3:]
    d=b(time)[None,:,:]-y[:,None,:3]
    a=(gm[None,:,None]*d/dot(d,d)**1.5).sum(1)
    r=-d[:,0]
    s=dot(r,r)**.5
    u=v-b(time,1)[0]
    a+=gm[0]/(c*c*s**3)*((4*gm[0]/s-dot(u,u))*r+4*dot(r,u)*u)
    return np.hstack([v,a]).ravel()
ra,dc=np.radians([col('ra'),col('dec')])
east=np.array([-np.sin(ra),np.cos(ra),ra*0]).T
basis=np.stack([east,np.cross(erfa.s2c(ra,dc),east)],1)
def residuals(states):
    out=np.empty((len(rows),2,len(states)))
    for side,limit in [(t<0,t.min()-1),(t>=0,t.max()+1)]:
        z=solve_ivp(rhs,(0,limit),(states+sun).ravel(),rtol=2e-13,atol=2e-15,method='DOP853',dense_output=True)
        assert z.success
        for j in range(len(states)):
            tau=t[side]
            for _ in range(4):
                q=z.sol(tau).T[:,6*j:6*j+3]-obs[side]
                dist=dot(q,q)**.5
                tau=t[side]-dist[:,0]/c
            out[side,:,j]=-np.einsum('ijk,ik->ij',basis[side],q/dist)*206264.806247
    return out
x=np.array(fit['heliocentricICRF'])
h=np.array([1.e-7]*3+[3.e-10]*3)
w=1/np.repeat(col('sigma_eff')[itf],2)
for _ in range(3):
    r=residuals(x+np.vstack([np.zeros(6),np.diag(h),-np.diag(h)]))[itf].reshape(-1,13)
    J=(r[:,1:7]-r[:,7:])/2/h
    x+=np.linalg.lstsq(J*w[:,None],-r[:,0]*w,rcond=None)[0]
e=residuals(x[None,:])[:,:,0]
print('Heliocentric ICRF, au and au/day',x)
for label,keep in [('ITF',itf),('W84',~itf)]:
    print(label,'RMS2D arcsec',np.mean(dot(e[keep],e[keep]))**.5)

