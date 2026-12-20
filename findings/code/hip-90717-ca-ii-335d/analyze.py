"""Reproduce the 335 d Ca II candidate in HIP 90717. NumPy and SciPy required.
Use python analyze.py to fit the distributed derived shifts. Optionally add
the path to the single-source Gaia DR4 EPOCH_SPECTRUM_RVS CSV or CSV.GZ
to rebuild all six spectral templates and verify every tabulated shift.
For the direct moment test, run python hip90717_moment.py epochs.csv.gz
with Astropy installed. Both methods use the SAME spectra.

Input columns: transit_id as text, t in days from JD 2455197.5, group ID after
a gap > 2 days, along-scan PA in degrees, and two fixed nuisance predictors.
proj_scale is 0.1451 times the projected pair separation in mas. wide is
relative line-of-sight velocity (km/s). Both enter with free coefficients.
Geometry uses Tokovinin (IAU Circular 209, p. 11), P=55 yr, T=2024.105,
e=.65, a=183 mas, i=81.7 deg, node=19.6 deg, omega=175.8 deg, parallax
8.30225585 mas. Core shifts in km/s are relative to the overall mean template
or to the template omitting block j (core_fold_j). Do not combine zero points.
First-moment and full-template checks do not constitute independent observations.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import csv
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline

TWOPI=2*np.pi
TREF=1720.
LO,HI=1/1000,2.

def profile(w,F,ca,a,b,sigma,ref=None):
    """Velocity proxy against a stack, no absolute zero point, no catalogue RV input."""
    grid=np.arange(-40,40.5,.25)
    use=(ca>a)&(ca<b)
    y=F[:,use]
    template=gaussian_filter1d((F if ref is None else F[ref]).mean(axis=0),sigma)
    shifted=CubicSpline(w,template)(w[None,use]/(1+grid[:,None]/299792.458))
    diff=y[:,None,:]-shifted[None,:,:]
    chisq=np.sum((diff-np.mean(diff,axis=2,keepdims=True))**2,axis=2)
    return grid[np.argmin(chisq,axis=1)]

def weight(g):
    _,index,count=np.unique(g,return_inverse=True,return_counts=True)
    return 1/np.sqrt(count[index])

def rms(z,g):
    w=weight(g)
    return np.linalg.norm(z*w)/np.linalg.norm(w)

def basis(t,p):
    """cos(nu)+e and sin(nu), with phase measured from TREF."""
    f,e,ph=p
    M=TWOPI*f*(t-TREF)+ph
    E=M+.85*e*np.sign(np.sin(M))
    for _ in range(8): E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return np.c_[(np.cos(E)-e)/(1-e*np.cos(E))+e,np.sqrt(1-e*e)*np.sin(E)/(1-e*np.cos(E))]

def epoch(p):
    return TREF-((p[2]/TWOPI+.5)%1-.5)/p[0]

def linear(X,y,w):
    return np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0]

def periodogram(t,X,y,g,boot=0,seed=90717):
    # Residualize both the responses and regressors against the same nuisance terms.
    # A null trial flips each entire visit's residual vector and reprojects it.
    wg=weight(g)
    q=np.linalg.qr(X*wg[:,None],mode='reduced')[0]
    z=y*wg
    z=z-q@(q.T@z)
    if boot:
        rng=np.random.default_rng(seed)
        _,ix=np.unique(g,return_inverse=True)
        trials=z[:,None]*rng.choice([-1.,1.],size=(max(ix)+1,boot))[ix]
        trials-=q@(q.T@trials)
        trials/=np.maximum(np.linalg.norm(trials,axis=0),1e-14)
        mx=np.zeros(boot)
    freq=np.arange(LO,HI,1/(10*np.ptp(t)))
    power=[]
    for i in range(0,len(freq),1024):
        phase=TWOPI*freq[i:i+1024,None]*(t-TREF)
        u,v=np.cos(phase)*wg,np.sin(phase)*wg
        u-=(u@q)@q.T
        v-=(v@q)@q.T
        u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-14)
        v-=np.sum(u*v,axis=1,keepdims=True)*u
        v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-14)
        power.extend(((u@z)**2+(v@z)**2)/(z@z))
        if boot:
            mx=np.maximum(mx,np.max((u@trials)**2+(v@trials)**2,axis=0))
    power=np.array(power)
    order=[]
    for j in np.argsort(-power):
        if all(abs(freq[j]-freq[k])>.65/np.ptp(t) for k in order):
            order.append(j)
        if len(order)==8:break
    return freq[order],power[order],int(np.sum(mx>=power.max())) if boot else None

def refine(t,y,X,g,frequencies,lock=False,emax=.82,thorough=False):
    """Variable projection. Local eccentric refinements from independent circular peaks."""
    w=weight(g)
    def pred(p):
        A=np.c_[basis(t,p),X]
        b=linear(A,y,w)
        return w*(y-A@b),b
    best=np.inf
    for f in frequencies:
        hw=.75/np.ptp(t)
        z=linear(np.c_[basis(t,[f,0,0]),X],y,w)
        phase=np.arctan2(-z[1],z[0])
        for a in range(8 if thorough else 4):
            phi=phase+TWOPI*a/(8 if thorough else 4)
            low=max(f-hw,LO)
            high=min(f+hw,HI)
            p0=np.array([f,min(.32,emax/2),phi])
            sl=slice(1 if lock else 0,None)
            def full(p): return np.r_[f,p] if lock else p
            r=least_squares(lambda p:pred(full(p))[0],p0[sl],
                 bounds=(np.array([low,0.,phi-6.3])[sl],np.array([high,emax,phi+6.3])[sl]),
                 max_nfev=70,x_scale='jac',ftol=1.e-7)
            if r.cost<best: best=r.cost;pars=full(r.x)
    return pars,pred(pars)[1]


def run():
    with Path(__file__).with_name("measurements.csv").open(newline="") as stream:
        rows=list(csv.DictReader(stream))
    def col(k):
        return np.array([float(r[k]) for r in rows])
    t,g=col('t'),col('visit').astype(int)
    X=np.c_[np.ones(len(t)),col('proj_scale'),col('wide')]
    splits=np.array_split(np.unique(g),5)
    y=col('core')
    if len(sys.argv)>1:
        from hip90717_moment import read_spectra
        specs,ts,flux=read_spectra(Path(sys.argv[1]))
        assert specs[0]['source_id']=='4154933568122610944'
        assert [r['transit_id'] for r in specs]==[r['transit_id'] for r in rows]
        np.testing.assert_allclose(t,ts,rtol=0,atol=1.e-7)
        w=(846+np.arange(961)*.025)[75:-75]
        ca=(np.abs(w[:,None]-np.array([850.035,854.444,866.452]))/w[:,None]*299792.458).min(axis=1)
        for i,b in enumerate([None]+splits):
            train=None if b is None else ~np.isin(g,b)
            values=profile(w,flux[:,75:-75],ca,0,45,.65,train)
            np.testing.assert_array_equal(values,y if i==0 else col('core_fold_'+str(i-1)))
        print('Reproduced 45 shifts for each of 6 templates.')
    f,power,exceed=periodogram(t,X,y,g,999)
    p,b=refine(t,y,X,g,f[:3],thorough=True)
    print('Period (d), sinusoidal power, conditional exceedances / 999:',1/p[0],power[0],exceed)
    errors=np.zeros((len(t),3))
    for j,groups in enumerate(splits):
        z=col('core_fold_'+str(j))
        test=np.isin(g,groups)
        train=~test
        tt,xx,yy,gg=t[train],X[train],z[train],g[train]
        fs,_,_=periodogram(tt,xx,yy,gg)
        errors[test,0]=z[test]-X[test]@linear(xx,yy,weight(gg))
        for k,freq in enumerate(([1/365.25],fs[:4]),1):
            pp,bb=refine(tt,yy,xx,gg,freq,lock=k==1)
            errors[test,k]=z[test]-np.c_[basis(t[test],pp),X[test]]@bb
            if k==2: print('Block',j,'training period in days',1/pp[0])
    print('Held-out RMSE (km/s), baseline / fixed year / free:',*[rms(v,g) for v in errors.T])

if __name__=='__main__':
    run()
