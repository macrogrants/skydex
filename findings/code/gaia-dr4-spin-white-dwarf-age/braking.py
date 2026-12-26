"""Spin-down of a main-sequence star by its magnetic wind: Matt et al. 2015 (ApJL 799 L23), the star turning as one solid body.
Table(start) gives the rotation period (days) for host mass (Suns) and time since the start (million years); `start` is the period (days) at time zero, which the law does not predict.
T0=6.3e30 erg goes with true moments of inertia (erratum of 2019, ApJL 870 L27; value as used by Breimann et al. 2021, arXiv:2103.13410). The 9.5e30 of the 2015 paper
goes with moments of inertia 1.5 times too large; with ours it would give the Sun 36 days instead of 28. chi (where the magnetic activity stops growing with spin) is 10 in the paper, which
quotes 10 to 15 from other work. `python braking.py` tests the law on the Sun."""
import numpy as np
SUN_SPIN=2.6e-6; MR2=1.989e33*(6.957e10)**2; YEAR=3.156e7
MASS=np.array([.2,.3,.4,.5,.6,.7,.8,.9,1.0,1.1,1.2])
RADIUS=np.array([.21,.31,.40,.49,.58,.67,.75,.84,.93,1.05,1.17])            # rounded values typed in by us, as are the next two rows
INERTIA=np.array([.205,.205,.205,.19,.165,.13,.10,.082,.070,.060,.05])      # moment of inertia / (M R^2)
TEFF=np.array([3270,3430,3560,3730,4020,4430,4930,5380,5720,5980,6200.])
turnover=lambda T:314.24*np.exp(-T/1952.5-(T/6250)**18)+.002                  # Cranmer & Saar 2011
def track(M,start,T0=6.3e30,chi=10.,p=2.,n=600,tmax=2000):
    """time steps (million years) and period (days) at each step for an array of masses"""
    M=np.clip(np.atleast_1d(M).astype(float),.2,1.2); R=np.interp(M,MASS,RADIUS); I=np.interp(M,MASS,INERTIA)*M*R*R*MR2
    torque=T0*R**3.1*M**.5; x=turnover(np.interp(M,MASS,TEFF))/turnover(5780.); w=np.full(len(M),2*np.pi/(start*86400))
    f=lambda w:-np.where(x*w/SUN_SPIN>=chi,torque*chi**p*(w/SUN_SPIN),torque*x**p*(w/SUN_SPIN)**(p+1))/I
    g=np.r_[0,np.geomspace(1,tmax,n)]; out=[w]
    for a,b in zip(g[:-1],g[1:]):
        h=(b-a)*1e6*YEAR/4
        for _ in range(4): w=w+h*f(w+h*f(w)/2)
        out.append(w)
    return g,2*np.pi/np.array(out)/86400
def spin(M,t,start,**k): g,P=track(M,start,**k); return np.interp(t,g,P[:,0])
class Table:
    def __init__(s,start,**k): s.t,s.P=track(np.arange(.2,1.201,.02),start,**k)
    def __call__(s,M,t):
        i=np.clip((np.asarray(M)-.2)/.02,0,s.P.shape[1]-1.001); a=i.astype(int); w=i-a
        f=lambda q:np.array([np.interp(x,s.t,s.P[:,j]) for x,j in zip(t,q)]); return 10**((1-w)*np.log10(f(a))+w*np.log10(f(a+1)))
if __name__=='__main__':
    for T0,chi in ((6.3e30,10.),(6.3e30,14.),(9.5e30,10.)): print(f'T0={T0:.1e}, chi={chi:.0f}: the Sun at 4,550 Myr turns in {spin(1.,np.array([4550.]),1.,T0=T0,chi=chi,n=3000,tmax=4600)[0]:.1f} d (true value about 28)')
