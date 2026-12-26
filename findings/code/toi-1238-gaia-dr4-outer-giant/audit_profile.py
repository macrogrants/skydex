"""AI-assisted independent variable-projection orbit fit and long-period counterexamples.
Only uses the observation CSVs. Derives a new 8.3 yr solution using randomized
global optimization, then tracks the period branch in small steps preserving
periastron time. Does not claim a global confidence interval. Requirements:
NumPy, pandas, SciPy. No network or saved optimizer seeds.
"""
import numpy as np, pandas as pd, scipy
from scipy.optimize import least_squares, differential_evolution, brentq
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
import argparse, json
p=argparse.ArgumentParser()
p.add_argument('--scenario',default='nominal',choices=['nominal','all','step','double','official'])
p.add_argument('--seed',type=int,default=927)
p.add_argument('--periods',default='')
p.add_argument('--quick',action='store_true')
p.add_argument('--source',choices=['bundle'],default='bundle')
a=p.parse_args()
dr=pd.read_csv('toi1238_dr4_transits.csv' if a.source=='bundle' else 'gaia_rebuilt.csv')
rv=pd.read_csv('toi1238_carmenes_rvs.csv' if a.source=='bundle' else 'rv_from_paper.csv')
if a.scenario!='all': dr=dr[dr.is_outlier_clip==0]
t=dr.t_yr_rel_j2017_5.to_numpy()
u=(rv.bjd.to_numpy() - (2451545.0+17.5*365.25))/365.25
s,c=np.sin(dr.psi_rad),np.cos(dr.psi_rad)
sig=np.hypot(dr.err_mas,0.05 if a.scenario=='double' else (0.03451895 if a.scenario=='official' else 0.0258))
sig_r=np.hypot(rv.rv_err_ms,6.)
X=np.column_stack((s,c,t*s,t*c,dr.plx_fac))
if a.scenario=='step':
    h=t>= (2018+336/365-2017.5)
    X=np.column_stack((X,h*s,h*c))
Y=np.column_stack([np.ones(len(u))]+[f(2*np.pi*u*365.25/P) for P in (0.764597,3.294736) for f in (np.sin,np.cos)])
Q=np.linalg.qr(X/sig.to_numpy()[:,None])[0]
R=np.linalg.qr(Y/sig_r.to_numpy()[:,None])[0]
def project(x,q): return x-q@(q.T@x)
ya=project(dr.al_mas.to_numpy()/sig,Q)
yr=project(rv.rv_ms.to_numpy()/sig_r,R)
raw=np.concatenate((ya,yr))
null_a=ya@ya; null_r=yr@yr
def kepler(M,e):
    M=(M+np.pi)%(2*np.pi)-np.pi
    E=M+np.sign(M)*e*.85
    for i in range(35):
        dx=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
        dx=np.clip(dx,-1,1)
        E-=dx
        if np.max(abs(dx))<1e-11: break
    return E
times=np.r_[t,u]; n=len(t)
def orbit(x,P,full=False):
    e,phase,w,ci,O=x
    E=kepler(2*np.pi*times/P+phase,e)
    xx=np.cos(E)-e; yy=np.sqrt(1-e*e)*np.sin(E)
    cw,sw=np.cos(w),np.sin(w); cO,sO=np.cos(O),np.sin(O)
    # Orbit position in the sky plane and line-of-sight velocity per AU of primary orbit.
    xp=cw*xx-sw*yy; yp=sw*xx+cw*yy
    east=sO*xp+cO*ci*yp; north=cO*xp-sO*ci*yp
    ast=(east[:n]*s+north[:n]*c)*(1000/70.71)
    vel=2*np.pi/P*4740.47046*np.sqrt(max(0,1-ci*ci))*(-sw*np.sin(E[n:])+cw*np.sqrt(1-e*e)*np.cos(E[n:]))/(1-e*np.cos(E[n:]))
    v=np.r_[project(ast/sig,Q),project(vel/sig_r,R)]
    amp=(raw@v)/(v@v+1e-300)
    residual=raw-amp*v
    if not full: return residual
    M=brentq(lambda M: M*(P*P)**(1/3)/(0.59+M)**(2/3)-abs(amp),0,1e6) if abs(amp)>0 else 0
    return dict(P_yr=P,chi2=float(residual@residual),chi2_ast=float(residual[:n]@residual[:n]),chi2_rv=float(residual[n:]@residual[n:]),mass_MJ=M*1047.3486,inc_deg=np.degrees(np.arccos(ci)),e=e,phase=phase,omega=w,node=O,a1_AU=amp)
rng=np.random.default_rng(a.seed)
bounds=np.array([[0,.985],[-np.pi,np.pi],[-np.pi,np.pi],[-.99999,.99999],[-np.pi,np.pi]])

def solve_at(x0,P):
    lo=np.array([0,-10*np.pi,-10*np.pi,-.99999,-10*np.pi])
    hi=np.array([.9999,10*np.pi,10*np.pi,.99999,10*np.pi])
    return least_squares(orbit,x0,args=(P,),bounds=(lo,hi),ftol=1e-12,xtol=1e-11,gtol=1e-9,max_nfev=2000)
def cost(x,P):
    r=orbit(x,P);return r@r
p0=8.3
de=differential_evolution(cost,bounds,args=(p0,),seed=a.seed,popsize=15,maxiter=240,tol=1e-7,polish=False)
starts=[de.x]+[rng.uniform(bounds[:,0],bounds[:,1]) for _ in range(8)]
best=min((solve_at(x,p0) for x in starts),key=lambda z:z.fun@z.fun)
best0=orbit(best.x,p0,True)
print("new independent reference:",best0)
records=[]
for periods in [np.unique(np.r_[np.geomspace(8.3,200,90),[38.3,50,100,200]]),np.linspace(8.3,5,67)]:
    x=best.x.copy()
    oldP=p0
    for period in periods:
        x[1]*=oldP/period
        z=solve_at(x,period)
        x=z.x;oldP=period
        rec=orbit(x,period,True); records.append(rec)
d=pd.DataFrame(records).drop_duplicates("P_yr").sort_values("P_yr")
d["delta_chi2_vs_8p3"]=d.chi2-best0["chi2"]
print(d.loc[d.P_yr.isin([8.3,38.3,50.,100.,200.]),["P_yr","mass_MJ","e","chi2","delta_chi2_vs_8p3"]].to_string(index=False))
if a.scenario=="nominal":
    assert abs(best0["chi2"]-97.19)<.1, "Failed to recover independently refitted reference"
    for P in (38.3,100.,200.):
        row=d.loc[d.P_yr==P].iloc[0]
        assert row.delta_chi2_vs_8p3<2, f"Failed to recover explicit long-period branch at {P}"
    assert d.loc[d.P_yr==100.,"mass_MJ"].iloc[0]>13
    print("PASS: the finite published upper-period and mass exclusion is not supported by this fit")
