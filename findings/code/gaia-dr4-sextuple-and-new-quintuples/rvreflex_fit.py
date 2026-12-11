"""Fit inner SB1 (fixed P) + outer Keplerian at the Gaia DR4 astrometric P, e, T_peri (OrbitalAlternativeMultiple) to
per-transit RVs, and compare the outer amplitude with the minimum implied by the photocentre orbit (dark companion).
BD-17 5510 A, values from gaiadr4 nss_multiple_orbits. Usage: python rvreflex_fit.py rv.txt"""
import numpy as np,sys
t,v=np.loadtxt(sys.argv[1]).T
P1=6.6702226815; P2,e2,Tp,wA,i2,a0,plx=1252.534,0.2697,-258.813+2191.5,191.58,36.34,1.9651,7.3393
def nu(t):
    M=2*np.pi*(t-Tp)/P2; E=M.copy()
    for _ in range(50): E=E-(E-e2*np.sin(E)-M)/(1-e2*np.cos(E))
    return 2*np.arctan2(np.sqrt(1+e2)*np.sin(E/2),np.sqrt(1-e2)*np.cos(E/2))
n=nu(t)
ph=2*np.pi*t/P1
base=[np.ones_like(t),np.cos(ph),np.sin(ph)]
def lsq(cols):
    X=np.array(cols).T; b,res,_,_=np.linalg.lstsq(X,v,rcond=None); r=v-X@b; return b,r
b0,r0=lsq(base); s0=r0.std(ddof=3)
print("inner only: K1=%.2f  rms=%.2f km/s  N=%d"%(np.hypot(b0[1],b0[2]),s0,len(t)))
# outer free omega: K cos(nu+w) + K e cos w = K cosw (cos nu + e) - K sinw sin nu
b,r=lsq(base+[np.cos(n)+e2,-np.sin(n)]); s=r.std(ddof=5)
X=np.array(base+[np.cos(n)+e2,-np.sin(n)]).T; C=np.linalg.inv(X.T@X)*s**2
K=np.hypot(b[3],b[4]); w=np.degrees(np.arctan2(b[4],b[3]))%360
# K error by MC
rng=np.random.default_rng(1); Ks=[np.hypot(*rng.multivariate_normal(b[3:],C[3:,3:])) for _ in range(20000)]
print("outer free w: K2=%.2f (+-%.2f)  w=%.0f  rms=%.2f"%(K,np.std(Ks),w,s))
a1=a0/plx; Kexp=2*np.pi*a1*1.495978707e8*np.sin(np.radians(i2))/(P2*86400*np.sqrt(1-e2**2))
print("expected K2 if dark companion (photocentre=primary): %.2f km/s"%Kexp)
for wf in (wA,wA+180):
    wr=np.radians(wf); col=np.cos(n+wr)+e2*np.cos(wr)
    bb,rr=lsq(base+[col]); ss=rr.std(ddof=4); Xf=np.array(base+[col]).T; Cf=np.linalg.inv(Xf.T@Xf)*ss**2
    print("w fixed %.0f: K2=%.2f +- %.2f   chi2 improvement vs Kexp: dchi2(K=Kexp)=%.1f"%(wf%360,bb[3],np.sqrt(Cf[3,3]),((Kexp-bb[3])/np.sqrt(Cf[3,3]))**2))
