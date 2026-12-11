import sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,'/workspace/exo-search/scripts'); sys.path.insert(0,'/workspace/k2-search/scripts')
import k2lib, batman, emcee
B='/workspace/k2-search'
J=json.load(open(B+'/results/e248d_phot.json')); P0,T00=J['P'],J['T0']; sd=J['sd']
lc=k2lib.load_k2(248731669,[14]); lc,_=k2lib.apply_bad(lc)
OTHERS=[(2.62415, 3076.0376, 0.05), (14.039, 3074.325, 0.1)]
def _omask(t):
    m=np.zeros(len(t),bool)
    for PP,TT,hw in OTHERS:
        ph=((t-TT+0.5*PP)%PP)-0.5*PP; m|=np.abs(ph)<hw
    return m
_m=~_omask(lc['t']); lc={k:(v[_m] if hasattr(v,'__len__') and not isinstance(v,str) and len(v)==len(_m) else v) for k,v in lc.items()}
t,f=lc['t'],lc['f']
EXP=0.02043; G=6.674e-8
RHOG,RHOG_ERR=3.5,0.30   # Gaia density
def model(theta,tt):
    t0,P,k,b,lr=theta
    rho=np.exp(lr)*1.41; aR=(G*rho*(P*86400)**2/(3*np.pi))**(1/3)
    if b>=aR: return None
    pm=batman.TransitParams(); pm.t0=t0; pm.per=P; pm.rp=k; pm.a=aR; pm.inc=np.degrees(np.arccos(b/aR)); pm.ecc=0.; pm.w=90.; pm.u=[0.40,0.30]; pm.limb_dark='quadratic'
    return batman.TransitModel(pm,tt,supersample_factor=9,exp_time=EXP).light_curve(pm)
def windows(half=0.35):
    W=[]
    for n in range(-1,50):
        tc=T00+n*P0; m=(np.abs(t-tc)<half)
        if m.sum()>=15: W.append((n,t[m],f[m]/np.nanmedian(f[m])))
    return W
W=windows()
# clip with a first-pass box model
def clip(W,th):
    out=[]
    for n,tt,ff in W:
        mf=model(th,tt); A=np.vstack([mf,mf*(tt-tt.mean())]).T; c=np.linalg.lstsq(A,ff,rcond=None)[0]; r=ff-A@c
        s=1.4826*np.median(np.abs(r-np.median(r))); ph=((tt-th[0]+0.5*th[1])%th[1])-0.5*th[1]
        k=((np.abs(r)<4*s)|((np.abs(ph)<0.09)&(r<0)))&(r<4*s); out.append((n,tt[k],ff[k]))
    return out
th0=[T00,P0,0.033,0.4,np.log(3.5)]
W=clip(W,th0)
res=[]
for n,tt,ff in W:
    mf=model(th0,tt); A=np.vstack([mf,mf*(tt-tt.mean())]).T; c=np.linalg.lstsq(A,ff,rcond=None)[0]; res.append(ff-A@c)
res=np.concatenate(res); sg=1.4826*np.median(np.abs(res-np.median(res))); print('clipped; windows',len(W),'npts',len(res),'sigma ppm',sg*1e6)
def chi2(theta):
    tot=0
    for n,tt,ff in W:
        mf=model(theta,tt)
        if mf is None: return 1e12
        A=np.vstack([mf,mf*(tt-tt.mean())]).T; c=np.linalg.lstsq(A,ff,rcond=None)[0]; tot+=np.sum((ff-A@c)**2)/sg**2
    return tot
null=0
for n,tt,ff in W:
    A=np.vstack([np.ones_like(tt),tt-tt.mean()]).T; c=np.linalg.lstsq(A,ff,rcond=None)[0]; null+=np.sum((ff-A@c)**2)/sg**2
print('null chi2',null)
def lnp(theta,mode):
    t0,P,k,b,lr=theta
    if not (0.01<k<0.6 and 0<=b<1+k and 0<lr<np.log(80) and abs(P-P0)<0.03 and abs(t0-T00)<0.08): return -np.inf
    lp=0
    if mode=='gaia': lp=-0.5*((np.exp(lr)-RHOG)/(RHOG*RHOG_ERR))**2
    if mode=='nongraz' :
        if b+k>1: return -np.inf
        lp=-0.5*((np.exp(lr)-RHOG)/(RHOG*RHOG_ERR))**2
    c=chi2(theta)
    if c>=1e11: return -np.inf
    return lp-0.5*c
from scipy.optimize import minimize
out={}
Rstar=0.53;
for mode in [sys.argv[1]]:
    best=None
    for k0,b0,r0 in [(0.039,0.3,5.9),(0.039,0.8,5.9),(0.045,0.95,10),(0.04,0.5,20),(0.04,0.2,3)]:
        if mode=='nongraz' and b0+k0>1: continue
        r=minimize(lambda x:-lnp([x[0],x[1],x[2],x[3],np.log(x[4])],mode) if np.isfinite(lnp([x[0],x[1],x[2],x[3],np.log(x[4])],mode)) else 1e12,[T00,P0,k0,b0,r0],method='Nelder-Mead',options=dict(xatol=1e-6,fatol=1e-3,maxiter=1500))
        if best is None or r.fun<best.fun: best=r
    xb=best.x; thb=[xb[0],xb[1],xb[2],xb[3],np.log(xb[4])]
    cb=chi2(thb); print(mode,'best: chi2 %.1f (null %.1f) k %.3f b %.2f rho %.1f'%(cb,null,xb[2],xb[3],xb[4]),flush=True)
    nd=5; nw=24
    rng=np.random.default_rng(3)
    p0=np.array(thb)+np.array([1e-4,1e-6,5e-4,1e-2,1e-2])*rng.standard_normal((nw,nd))
    p0[:,3]=np.clip(np.abs(p0[:,3]),0,1.05)
    if mode=='nongraz': p0[:,3]=np.minimum(p0[:,3],0.9-p0[:,2])
    s=emcee.EnsembleSampler(nw,nd,lnp,args=(mode,))
    s.run_mcmc(p0,1400,progress=False)
    ch=s.get_chain(discard=500,thin=5,flat=True)
    k=ch[:,2];b=ch[:,3];rho=np.exp(ch[:,4]);P=ch[:,1]
    aR=(G*rho*1.41*(P*86400)**2/(3*np.pi))**(1/3)
    T14=P/np.pi*np.arcsin(np.clip(np.sqrt(np.clip((1+k)**2-b**2,0,None))/aR,0,1))*24
    dep=k**2
    q=lambda x:[float(v) for v in np.percentile(x,[16,50,84])]
    print('  %s posterior: k %s b %s rho %s T14[h] %s Rp[Re,R*=0.53] %s ; P(b+k>1)=%.2f ; P(b>0.9)=%.2f'%(mode,np.round(q(k),3),np.round(q(b),2),np.round(q(rho),1),np.round(q(T14),2),np.round(q(k*Rstar*109.1),2),np.mean(b+k>1),np.mean(b>0.9)),flush=True)
    out[mode]=dict(chi2=cb,best=thb,k=q(k),b=q(b),rho=q(rho),T14=q(T14),Rp=q(k*Rstar*109.1),pgraz=float(np.mean(b+k>1)),aR=q(aR),null=null)
    np.save(B+'/results/e248d_chain_%s.npy'%mode,ch[::4])
json.dump(out,open(B+'/results/e248d_fit_%s.json'%sys.argv[1],'w'))
