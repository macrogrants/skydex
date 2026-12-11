#!/usr/bin/env python3
"""Statistical (systematic) ranging, Vaisanen/Virtanen/Muinonen style, over ALL detections of each object.
Parameterisation (Milani 'attributable + (rho, rhodot)'):
  - attributable A=(alpha0, delta0, alphadot*cos, deltadot) at reference time t0 (mean obs time), from a quadratic sky fit
  - grid of topocentric distance rho (log, RHO_MIN..RHO_MAX) and range-rate rhodot (uniform +-RDOT_MAX AU/d)
  - each node -> heliocentric state at emission time te0 = t0 - rho/c; keep only bound orbits (E<0)
  - propagate (Sun-only two-body, vectorised RK4 on a 0.01 d grid) to every emission time te_i = t_i - rho_i/c (light-time)
  - predicted direction from Roman's heliocentric position at reception (Horizons -211, CENTER 500@10, TDB)
  - linearised least-squares correction of the 4 attributable parameters per node (finite-difference Jacobian),
    chi2_node = min over A  -> profile likelihood over (rho, rhodot)
  - weight w = exp(-chi2/2) * prior; prior uniform in log(rho) and in rhodot (stated, matters when data are weak)
Per-detection sigma = SIGK * max(rms_fit, SIG_FLOOR). SIGK is calibrated on known asteroids against Horizons truth.
Outputs weighted 16/50/84 percentiles of r, Delta, a, e, i, and separated branches in log rho with probabilities."""
import sys, json, argparse, urllib.parse, urllib.request, numpy as np, pandas as pd
from astropy.time import Time
p=argparse.ArgumentParser()
p.add_argument('--objects',required=True); p.add_argument('--dets',required=True); p.add_argument('--out',required=True)
p.add_argument('--sigk',type=float,default=1.0); p.add_argument('--sig_floor',type=float,default=0.015)
p.add_argument('--rho_min',type=float,default=0.02); p.add_argument('--rho_max',type=float,default=200.)
p.add_argument('--nrho',type=int,default=400); p.add_argument('--rdot_max',type=float,default=0.05); p.add_argument('--nrdot',type=int,default=101)
p.add_argument('--prior',default='logrho',choices=['logrho','rho']); p.add_argument('--ids',nargs='*'); a=p.parse_args()
GM=2.9591220828559115e-4; C=173.1446326846693  # AU/day
EPS=np.deg2rad(23.4392911); POLE=np.array([0,-np.sin(EPS),np.cos(EPS)])
O=pd.read_csv(a.objects); D=pd.read_csv(a.dets)
if a.ids: O=O[O.obj_id.isin(a.ids)]
# observer table
cache='/workspace/roman-s3/products/roman_helio_tdb.csv'
try: OB=pd.read_csv(cache)
except FileNotFoundError:
    q={'format':'json','COMMAND':"'-211'",'EPHEM_TYPE':'VECTORS','CENTER':"'500@10'",'START_TIME':"'2026-09-30 15:00'",'STOP_TIME':"'2026-10-01 08:00'",'STEP_SIZE':"'2m'",
       'REF_PLANE':'FRAME','REF_SYSTEM':'ICRF','OUT_UNITS':'AU-D','VEC_TABLE':'2','CSV_FORMAT':'YES','TIME_TYPE':'TDB'}
    r=json.load(urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?'+urllib.parse.urlencode(q),timeout=300))['result']
    rows=[l.split(',') for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
    OB=pd.DataFrame([[float(x[0])-2400000.5]+[float(v) for v in x[2:8]] for x in rows],columns=['mjd_tdb','x','y','z','vx','vy','vz']); OB.to_csv(cache,index=False)
def obs_pos(mjd):
    return np.c_[[np.interp(mjd,OB.mjd_tdb,OB[c]) for c in ('x','y','z')]].T
def uvec(ra,de): return np.c_[np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)]
def acc(X):
    r=np.linalg.norm(X,axis=-1,keepdims=True); return -GM*X/r**3
def propagate(X0,V0,dts,h=0.01):
    """X0,V0 (N,3) at dt=0; dts (M,) offsets in days (may be negative). returns (N,M,3) positions"""
    out=np.empty((X0.shape[0],len(dts),3))
    for sgn in (1,-1):
        m=np.where(dts*sgn>=0)[0]
        if len(m)==0: continue
        T=np.max(np.abs(dts[m])); n=int(np.ceil(T/h))+1; hh=sgn*h
        X,V=X0.copy(),V0.copy(); grid=[X.copy()]
        for _ in range(n):
            k1v=acc(X); k1x=V
            k2v=acc(X+0.5*hh*k1x); k2x=V+0.5*hh*k1v
            k3v=acc(X+0.5*hh*k2x); k3x=V+0.5*hh*k2v
            k4v=acc(X+hh*k3x); k4x=V+hh*k3v
            X=X+hh/6*(k1x+2*k2x+2*k3x+k4x); V=V+hh/6*(k1v+2*k2v+2*k3v+k4v); grid.append(X.copy())
        G=np.stack(grid,1)  # (N,n+1,3)
        f=np.abs(dts[m])/h; i0=np.floor(f).astype(int); w=(f-i0)[None,:,None]
        out[:,m]=G[:,i0]*(1-w)+G[:,np.minimum(i0+1,n)]*w
    return out
def elements(X,V):
    r=np.linalg.norm(X,axis=1); v2=(V**2).sum(1); aa=1/(2/r-v2/GM)
    h=np.cross(X,V); ev=np.cross(V,h)/GM-X/r[:,None]; e=np.linalg.norm(ev,axis=1)
    i=np.degrees(np.arccos(np.clip((h@POLE)/np.linalg.norm(h,axis=1),-1,1))); return r,aa,e,i
def wpct(x,w,q):
    o=np.argsort(x); x,w=x[o],w[o]; c=np.cumsum(w); c/=c[-1]; return [float(np.interp(qq,c,x)) for qq in q]
res=[]
for _,o in O.iterrows():
    g=D[D.obj_id==o.obj_id].sort_values('mjd_utc_mid')
    t=Time(g.mjd_utc_mid.values,format='mjd',scale='utc').tdb.mjd
    ra=np.deg2rad(g.ra_psf.values); de=np.deg2rad(g.dec_psf.values)
    t0=t.mean(); dt=t-t0
    # tangent-plane quadratic fit -> attributable
    ra0,de0=ra.mean(),de.mean()
    def tp(ra_,de_):
        c=np.sin(de0)*np.sin(de_)+np.cos(de0)*np.cos(de_)*np.cos(ra_-ra0)
        return np.cos(de_)*np.sin(ra_-ra0)/c,(np.cos(de0)*np.sin(de_)-np.sin(de0)*np.cos(de_)*np.cos(ra_-ra0))/c
    xi,eta=tp(ra,de); deg=2 if (dt.max()-dt.min())*24>3 and len(t)>=8 else 1
    cx=np.polyfit(dt,xi,deg); cy=np.polyfit(dt,eta,deg)
    rms=np.sqrt(np.mean((xi-np.polyval(cx,dt))**2+(eta-np.polyval(cy,dt))**2)/2)*206264.806
    sig=a.sigk*max(rms,a.sig_floor)/206264.806  # rad, per coordinate
    # attributable in the tangent plane: (xi0, eta0, xidot, etadot)
    A0=np.array([np.polyval(cx,0),np.polyval(cy,0),np.polyval(np.polyder(cx),0),np.polyval(np.polyder(cy),0)])
    Ot=obs_pos(t); O0=obs_pos(np.array([t0]))[0]
    Od=(obs_pos(np.array([t0+0.001]))[0]-obs_pos(np.array([t0-0.001]))[0])/0.002
    # tangent basis at (ra0,de0)
    u0=uvec(np.array([ra0]),np.array([de0]))[0]; ea=np.array([-np.sin(ra0),np.cos(ra0),0]); ed=np.cross(u0,ea)
    def dirs(A):
        # direction and its time derivative from tangent-plane attributable (gnomonic, first order)
        x,y,xd,yd=A; n=np.sqrt(1+x*x+y*y); u=(u0+x*ea+y*ed)/n
        ud=(xd*ea+yd*ed)/n-(u0+x*ea+y*ed)*(x*xd+y*yd)/n**3; return u,ud
    RHO=np.geomspace(a.rho_min,a.rho_max,a.nrho); RD=np.linspace(-a.rdot_max,a.rdot_max,a.nrdot)
    RR,DD=np.meshgrid(RHO,RD,indexing='ij'); RR=RR.ravel(); DD=DD.ravel()
    def predict(A,RR,DD):
        u,ud=dirs(A)
        X=O0[None,:]+RR[:,None]*u[None,:]; V=Od[None,:]+DD[:,None]*u[None,:]+RR[:,None]*ud[None,:]
        te0=-RR/C
        # emission-time offsets for each obs: (t_i - rho_i/c) - (t0 - rho/c)
        dts=dt[None,:]-(DD[:,None]*dt[None,:])/C
        # propagate on common offsets (light-time differences < 1e-4 d: use per-node mean shift correction)
        P=propagate(X,V,dt)  # (N,M,3)
        P=P+V[:,None,:]*(dts-dt[None,:])[:,:,None]
        L=P-Ot[None,:,:]; L/=np.linalg.norm(L,axis=2,keepdims=True)
        # project on obs tangent plane (gnomonic about ra0,de0)
        c=L@u0; return (L@ea)/c,(L@ed)/c,X,V
    # bound-orbit prefilter at nominal A
    u,ud=dirs(A0); X=O0[None,:]+RR[:,None]*u[None,:]; V=Od[None,:]+DD[:,None]*u[None,:]+RR[:,None]*ud[None,:]
    E=0.5*(V**2).sum(1)-GM/np.linalg.norm(X,axis=1); keep=E<0
    RR,DD=RR[keep],DD[keep]
    px,py,X,V=predict(A0,RR,DD)
    r0=np.r_[xi-px,eta-py] if False else None
    rx=xi[None,:]-px; ry=eta[None,:]-py  # (N,M)
    J=[]; steps=np.array([1e-7,1e-7,1e-6,1e-6])
    for k in range(4):
        Ak=A0.copy(); Ak[k]+=steps[k]; qx,qy,_,_=predict(Ak,RR,DD); J.append(np.concatenate([(qx-px),(qy-py)],1)/steps[k])
    J=np.stack(J,2)  # (N,2M,4)
    rv=np.concatenate([rx,ry],1)  # (N,2M)
    JTJ=np.einsum('nmk,nml->nkl',J,J); JTr=np.einsum('nmk,nm->nk',J,rv)
    dA=np.linalg.solve(JTJ+1e-30*np.eye(4)[None],JTr[...,None])[...,0]
    rc=rv-np.einsum('nmk,nk->nm',J,dA); chi2=(rc**2).sum(1)/sig**2
    # elements at corrected attributable (first-order: recompute state)
    Xs=[];Vs=[]
    for n0 in range(0,len(RR),20000):
        sl=slice(n0,n0+20000)
        for idx in [sl]:
            pass
    Ac=A0[None,:]+dA
    x_,y_,xd,yd=Ac.T; nrm=np.sqrt(1+x_**2+y_**2)
    U=(u0[None,:]+x_[:,None]*ea+y_[:,None]*ed)/nrm[:,None]
    Ud=(xd[:,None]*ea+yd[:,None]*ed)/nrm[:,None]-(u0[None,:]+x_[:,None]*ea+y_[:,None]*ed)*((x_*xd+y_*yd)/nrm**3)[:,None]
    Xc=O0[None,:]+RR[:,None]*U; Vc=Od[None,:]+DD[:,None]*U+RR[:,None]*Ud
    r,aa,e,inc=elements(Xc,Vc)
    ok=(aa>0)&(e<1)
    lw=-0.5*(chi2-chi2[ok].min()); w=np.where(ok,np.exp(np.clip(lw,-700,0)),0)  # grid is log-rho/uniform-rhodot => implicit prior uniform in log rho
    if a.prior=='rho': w=w*RR   # reweight to a prior uniform in rho (Virtanen et al. 2001 style)
    if w.sum()==0: res.append(dict(obj_id=o.obj_id,rank_ok=False)); continue
    w/=w.sum()
    # branches in log rho
    lr=np.log10(RR); bins=np.linspace(np.log10(a.rho_min),np.log10(a.rho_max),121); hst,_=np.histogram(lr,bins,weights=w)
    on=hst>1e-3*hst.max(); br=[]; i=0
    while i<len(on):
        if on[i]:
            j=i
            while j+1<len(on) and on[j+1]: j+=1
            m=(lr>=bins[i])&(lr<bins[j+1]); br.append((10**bins[i],10**bins[j+1],w[m].sum(),wpct(RR[m],w[m],[0.5])[0])); i=j+1
        else: i+=1
    br=sorted(br,key=lambda b:-b[2])
    d=dict(obj_id=o.obj_id,rank_ok=True,n_obs=len(t),sig_mas=sig*206264806,chi2_min=float(chi2[ok].min()),dof=2*len(t)-6,
           n_nodes=int(ok.sum()),n_eff=float(1/np.sum(w**2)))
    for nm,arr in (('r',r),('delta',RR),('a',aa),('e',e),('i',inc)):
        q=wpct(arr[ok],w[ok],[0.16,0.5,0.84]); d[f'{nm}_16'],d[f'{nm}_50'],d[f'{nm}_84']=q
        q2=wpct(arr[ok],w[ok],[0.025,0.975]); d[f'{nm}_2.5'],d[f'{nm}_97.5']=q2
    d['branches']=';'.join(f'Delta {b[0]:.2f}-{b[1]:.2f} AU (med {b[3]:.2f}) p={b[2]:.3f}' for b in br)
    d['n_branches']=len(br)
    for nm,lo,hi in (('P_inner',0,1.8),('P_mba',1.8,3.6),('P_hilda',3.6,6),('P_centaur',6,30),('P_tno',30,1e9)): d[nm]=float(w[ok][(r[ok]>=lo)&(r[ok]<hi)].sum())
    res.append(d); print(o.obj_id,len(t),f"r {d['r_16']:.2f}/{d['r_50']:.2f}/{d['r_84']:.2f}  a {d['a_50']:.2f} i {d['i_50']:.1f}  chi2 {d['chi2_min']:.0f}/{d['dof']}  {d['branches']}",flush=True)
pd.DataFrame(res).to_csv(a.out,index=False)
