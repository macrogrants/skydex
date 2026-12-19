# Independent refit of Gaia DR4 epoch astrometry + RVS for TYC 7401-2235-1
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import pathlib
import numpy as np, pandas as pd
HERE=pathlib.Path(__file__).resolve().parent
from scipy.optimize import least_squares
P0,T0,E0=62.924097655,-2.387952479,0.387989461
INC,OM,NODE,A0=89.61856873,149.35924110,31.71111516,0.291639246
def arr(s): return np.array([float(x) if x.strip().lower() not in('nan','null','') else np.nan for x in s.strip('()').split(',')])
def bl(s): return np.array([x.strip()=='true' for x in s.strip('()').split(',')])
def load(sel='nss'):
    d=pd.read_csv(HERE/'epoch_astrometry.csv',dtype={'transit_id':str}); f=pd.read_csv(HERE/'epoch_flags_nss.csv',dtype={'transit_id':str})
    f=f[f.solution_type=='Orbital'].set_index('transit_id'); R=[]
    for j,r in d.iterrows():
        if sel=='nss':
            if r.transit_id not in f.index or str(f.loc[r.transit_id,'al_used']).lower()!='true': continue
            ok=bl(f.loc[r.transit_id,'al_ccd_used'])
        else: ok=bl(r.used_by_agis_al)
        t,a,y,s=arr(r.obs_time_tcb)/8.64e13-2739.375,arr(r.scan_pos_angle),arr(r.centroid_pos_al),arr(r.centroid_pos_error_al)
        for l in np.flatnonzero(ok&np.isfinite(y)&np.isfinite(s)): R.append([t[l]+r.obs_time_bary_corr/8.64e13,a[l],r.parallax_factor_al,y[l],s[l],j])
    return np.array(sorted(R))
def transit_bin(D,extra=0.0):
    out=[]
    for j in np.unique(D[:,5]):
        q=D[D[:,5]==j]; w=1/q[:,4]**2; out.append(np.r_[(q[:,:4]*w[:,None]).sum(0)/w.sum(),np.hypot(w.sum()**-.5,extra),j])
    return np.array(sorted(out,key=lambda r:r[0]))
def kep(t,P,tp,e):
    M=np.mod(2*np.pi*(t-tp)/P+np.pi,2*np.pi)-np.pi; E=M+e*np.sin(M)
    for _ in range(12): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def single(D):
    t,psi,pf=D[:,0],np.radians(D[:,1]),D[:,2]; s,c=np.sin(psi),np.cos(psi)
    return np.c_[s,c,s*t/365.25,c*t/365.25,pf]
def orb(D,v):
    E=kep(D[:,0],*v); u=np.cos(E)-v[2]; z=np.sqrt(1-v[2]**2)*np.sin(E); s,c=np.sin(np.radians(D[:,1])),np.cos(np.radians(D[:,1]))
    return np.c_[c*u,s*u,c*z,s*z]
def harm(D,ks):
    p=np.radians(D[:,1]); return np.column_stack([g(k*p) for k in ks for g in(np.sin,np.cos)])
def lsq(X,D,w=1.0):
    W=w/D[:,4]; b=np.linalg.lstsq(X*W[:,None],D[:,3]*W,rcond=None)[0]; return b,(D[:,3]-X@b)*W
def fitorb(D,v0=(P0,T0,E0),w=1.0,X0=None,span=.15):
    X0=single(D) if X0 is None else X0
    f=lambda v: lsq(np.c_[X0,orb(D,v)],D,w)[1]
    P=v0[0]; q=least_squares(f,v0,x_scale=[.05,2,.1],bounds=([P*(1-span),v0[1]-P,0],[P*(1+span),v0[1]+P,.95]),max_nfev=60)
    b,r=lsq(np.c_[X0,orb(D,q.x)],D,w); return q.x,b,r
def elems(b,v,plx=None):
    B=b[-4:].reshape(2,2); S=np.linalg.svd(B,compute_uv=False); plx=b[4] if plx is None else plx
    return S[0],np.degrees(np.arccos(min(1,S[1]/S[0]))),(S[0]/plx)**3/(v[0]/365.25)**2
def m2(fm,m1=1.927):
    r=np.roots([1,-fm,-2*fm*m1,-fm*m1*m1]); return r[np.abs(r.imag)<1e-6].real.max()
def rvs():
    d=pd.read_csv(HERE/'epoch_rvs.csv',dtype={'transit_id':str}); return d
