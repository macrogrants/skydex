"""Why the lean has a second peak near two years. A small calculation made after the DR3 directions were known; it shows the cause, not the size (see README.md).
Only the DR3 parallax cut (parallax/error > 20,000/period) and Gaia's visit times and scan angles; no orbit sizes. Random orientations, both turning directions.
The parallax error comes from a linear fit of position, motion, parallax and orbit, once with eccentricity and time of periastron held fixed, once with both free.
A free eccentricity adds a loop of half the period. Number of stars above a parallax/error s taken as s^-2 or s^-3. obs = the DR3 lean in the same period steps.
usage: python two_year_peak.py 1   (or 3: other stars; three minutes)   Needs numpy, astropy and data/visits_random.npz, which is not attached: for random Gaia DR4 orbits
(ra, dec) the times t (days since 2010-01-01) and scan angles psi (degrees) of their visits, from ESA's DR4 scan pattern; idx = star of each visit."""
import sys, numpy as np
from astropy.coordinates import get_body_barycentric, SkyCoord
from astropy.time import Time
import astropy.units as u
V=np.load('data/visits_random.npz'); idx=V['idx']; t=V['t']; psi=np.radians(V['psi'].astype(float))
seed=int(sys.argv[1]); s0=1000*seed; n=500; nd=8
g=(idx>=s0)&(idx<s0+n)&(t>1694.9)&(t<2704.5); idx=idx[g]-s0; t=t[g]; psi=psi[g]; first=np.searchsorted(idx,np.arange(n+1))
ra,dec=V['ra'][s0:s0+n],V['dec'][s0:s0+n]
day=np.arange(1690,2710,1.); E=get_body_barycentric('earth',Time(2455197.5+day,format='jd',scale='tcb')).xyz.to_value(u.au)
N=SkyCoord(ra*u.deg,dec*u.deg).barycentricmeanecliptic.lat.deg>0
rng=np.random.default_rng(seed)
steps=[(147,200),(200,310),(310,345),(345,385),(385,420),(420,490),(490,540),(540,600),(600,660),(660,700),(700,760),(760,860),(860,1000)]
obs=[-8.2,-0.4,20.3,34.0,14.1,9.8,6.3,5.7,10.3,14.3,16.3,11.3,9.3]
def XY(P,e,ph,T):
    m=2*np.pi*(T-2200)/P+ph; k=m+e*np.sin(m)
    for _ in range(12): k=k-(k-e*np.sin(k)-m)/(1-e*np.cos(k))
    return np.cos(k)-e,np.sqrt(1-e*e)*np.sin(k)
def run(ecc):
    R=np.full((2,len(steps),n,nd,2),np.nan)
    for s in range(n):
        q=slice(first[s],first[s+1]); T=t[q]
        if len(T)<15: continue
        a,d=np.radians(ra[s]),np.radians(dec[s]); S,C=np.sin(psi[q]),np.cos(psi[q]); x,y,z=(np.interp(T,day,v) for v in E)
        F=(x*np.sin(a)-y*np.cos(a))*S+(x*np.cos(a)*np.sin(d)+y*np.sin(a)*np.sin(d)-z*np.cos(d))*C; yr=(T-2200)/365.25
        for b,(lo,hi) in enumerate(steps):
            for j in range(nd):
                P=rng.uniform(lo,hi); ci=rng.uniform(0,1); node,ph,w=rng.uniform(0,2*np.pi,3); cw,sw,cn,sn=np.cos(w),np.sin(w),np.cos(node),np.sin(node); h=1e-4
                p0,pP,pe,pf=XY(P,ecc,ph,T),XY(P*(1+h),ecc,ph,T),XY(P,ecc+h,ph,T),XY(P,ecc,ph+h,T)
                for m,c in enumerate((ci,-ci)):
                    A,B,Fo,G=cw*cn-sw*sn*c,cw*sn+sw*cn*c,-sw*cn-cw*sn*c,-sw*sn+cw*cn*c
                    al=lambda p:p[0]*(A*C+B*S)+p[1]*(Fo*C+G*S)
                    base=[S,C,F,S*yr,C*yr,p0[0]*C,p0[0]*S,p0[1]*C,p0[1]*S,(al(pP)-al(p0))/h]
                    for v,J in enumerate((base,base+[(al(pe)-al(p0))/h,(al(pf)-al(p0))/h])):
                        J=np.column_stack(J); nn=np.sqrt((J**2).sum(0)); J=J/nn
                        try: R[v,b,s,j,m]=np.sqrt(np.linalg.inv(J.T@J)[2,2])/nn[2]*P
                        except np.linalg.LinAlgError: pass
    return R
print('seed',seed)
for ecc in (.05,.3):
    R=run(ecc)
    print('eccentricity',ecc,'   columns: period, observed, then lean with eccentricity fixed (k=2,3) and free (k=2,3)')
    for b,st in enumerate(steps):
        o=[]
        for v in (0,1):
            for kk in (2,3):
                W=np.where(np.isfinite(R[v,b]),R[v,b],np.inf)**-float(kk); f=[W[q][:,:,0].sum()/W[q].sum() for q in (N,~N)]; o.append(100*(f[0]-f[1]))
        print('%4d-%-4d %6.1f   %6.1f %6.1f   %6.1f %6.1f'%(*st,obs[b],*o),flush=True)
