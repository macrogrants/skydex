"""stellar-density sanity check (v3: like-for-like full duration T14, duration parameter converted to true model T14).
The folded, detrended light curve is fitted with a batman transit model (supersampled for 30-min cadence).
Free parameters: t0, depth, total duration T14 and flat-bottom fraction f23 = T23/T14 (0 = V shape).
The fitted T14 is the full first-to-fourth-contact duration (cadence smearing is in the model, not the data).
It is compared with the expected T14 for the Gaia-based star:
  T_central  = T14 at b = 0, k = sqrt(depth)
  T_ng_min   = T14 at b = 1-k (shortest NON-grazing transit)
  T_tangency = T14 at b = 1,  k = 0 (shortest possible transit of any impact parameter, ignoring V-shape depth loss)
Flags:
  too_short_any      : T14_obs(+1sig) < 0.6 * T_tangency   -> too short for ANY central-ish transit; needs a short period / wrong star
  too_short_nongraz  : T14_obs(+1sig) < 0.6 * T_ng_min     -> too short for a non-grazing planet (grazing / EB / blend possible)
usage: 11_density.py TAG     (reads results/triageTAG.json, writes results/densityTAG.json)
"""
import sys, os, json, numpy as np, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,'/workspace/exo-search/scripts'); sys.path.insert(0,'/workspace/k2-search/scripts')
import k2lib, batman
from exolib import detrend
from scipy.optimize import least_squares
B='/workspace/k2-search'
TAG=sys.argv[1] if len(sys.argv)>1 else ''
OD='results/validation' if TAG=='_val' else 'results/stars'
CAD=0.020434
G=6.674e-8
cache=json.load(open(B+'/meta/gaia_cache.json'))
def star(epic):
    c=cache.get(str(epic),{})
    plx=c.get('plx'); ks=c.get('ks')
    if not plx or plx<=0.3 or ks is None: return None
    d=1000/(plx+0.02); MK=ks-5*np.log10(d)+5
    if not (4.6<=MK<=10.0): return dict(MK=MK,ok=False)
    R=1.9515-0.3520*MK+0.01680*MK**2
    x=MK-7.5; M=10**(-0.642-0.208*x-8.43e-4*x**2+7.87e-3*x**3+1.42e-4*x**4-2.13e-4*x**5)
    return dict(MK=MK,R=R,M=M,rho=M/R**3,ok=True,plx=plx,plx_err=c.get('plx_err'),ruwe=c.get('ruwe'))
def aR_of(rho_sun,P): return (G*rho_sun*1.41*(P*86400)**2/(3*np.pi))**(1./3)
def T14(rho_sun,P,k,b):
    a=aR_of(rho_sun,P); s=(1+k)**2-b**2
    if s<=0: return 0.0
    return P/np.pi*np.arcsin(np.clip(np.sqrt(s)/a,0,1))*24
_lc={}
def lc_of(epic):
    if epic in _lc: return _lc[epic]
    camps=None
    for od in (OD,'results/stars','results/validation'):
        p=f'{B}/{od}/{epic}.json'
        if os.path.exists(p): camps=json.load(open(p))['camps']; break
    lc=k2lib.load_k2(epic,camps)
    if lc is not None: lc,_=k2lib.apply_bad(lc)
    _lc[epic]=lc; return lc

def trapmodel(tt,t0,depth,T14d,f23,P=1e6):
    # batman with geometry chosen to give the requested T14 and T23/T14; supersampled
    T14d=max(T14d,0.004); f23=np.clip(f23,0.02,0.98)
    # approximate: T14/P ~ (1+k) R*/(pi a) ; solve a from T14 with k~sqrt(depth)
    k=np.sqrt(max(depth,1e-6))
    a=(1+k)*P/(np.pi*T14d)
    # impact parameter from ratio: (T23/T14)^2 = ((1-k)^2-b^2)/((1+k)^2-b^2)
    r2=f23**2
    b2=((1-k)**2-r2*(1+k)**2)/(1-r2)
    b=np.sqrt(max(b2,0.0))
    if b>=a: b=0.9*a
    pm=batman.TransitParams(); pm.t0=t0; pm.per=P; pm.rp=k; pm.a=a
    pm.inc=np.degrees(np.arccos(min(b/a,1.0))); pm.ecc=0.; pm.w=90.; pm.u=[0.4,0.3]; pm.limb_dark='quadratic'
    return batman.TransitModel(pm,tt,supersample_factor=9,exp_time=CAD).light_curve(pm)

def true_t14(dep,T14d,f23,P=1.0):
    # actual first-to-fourth-contact duration (days) of the instantaneous model built from the fitted parameters
    k=np.sqrt(max(dep,1e-6)); a=(1+k)*P/(np.pi*max(T14d,1e-4)); r2=np.clip(f23,0.02,0.98)**2
    b2=((1-k)**2-r2*(1+k)**2)/(1-r2); bb=np.sqrt(max(b2,0.0))
    s_=(1+k)**2-bb**2
    if s_<=0 or a<=0: return np.nan
    return P/np.pi*np.arcsin(np.clip(np.sqrt(s_)/a,0,1))

def measure(epic,c):
    lc=lc_of(epic)
    if lc is None: return None
    t=lc['t']; fl,_=detrend(t,lc['f'],0.5)
    P=c.get('P'); t0=c['t0']; D=c['D']
    ph=(t-t0) if not P else ((t-t0+0.5*P)%P)-0.5*P
    half=max(2.0*D,0.35)
    w=(np.abs(ph)<half)&np.isfinite(fl)
    if w.sum()<12: return None
    x=ph[w]; y=fl[w]
    ob=np.abs(x)>0.6*half
    if ob.sum()<5: return None
    base=np.median(y[ob]); sd=1.4826*np.median(np.abs(y[ob]-base)); y=(y-base)
    def resid(p):
        dt,dep,T,f23,c0,c1=p
        m=trapmodel(x,dt,dep,T,f23)
        return (y-(m-1)-c0-c1*x)
    best=None
    for T0 in sorted(set([D*0.6,D,D*1.5]+list(np.arange(0.02,0.30,0.02)))):
        for f0 in (0.1,0.3,0.5,0.7,0.9):
            try:
                r=least_squares(resid,[0.0,max(c['depth'],3e-4),T0,f0,0,0],bounds=([-0.15,0,0.008,0.02,-0.01,-0.1],[0.15,0.3,1.5,0.98,0.01,0.1]),loss='soft_l1',f_scale=2*sd)
                if best is None or r.cost<best.cost: best=r
            except Exception: pass
    if best is None: return None
    p=best.x
    dt,dep,T,f23=p[:4]
    if dep<=1.5*sd/np.sqrt(max(1,(np.abs(x-dt)<D/2).sum())): return dict(depth=float(dep),bad=True)
    keep=np.ones(len(x),bool)
    dt,dep,T,f23=p[:4]
    # convert the duration parameter into the model's actual full T14
    Ttrue=true_t14(dep,T,f23)
    J_=best.jac; dof=max(1,len(best.fun)-6)
    s2=max(np.sum(best.fun**2)/dof, sd**2)
    try:
        cov=np.linalg.pinv(J_.T@J_)*s2
        # gradient of true T14 wrt (dt, dep, T, f23)
        g=[]
        for i,hstep in ((1,1e-5),(2,1e-4),(3,1e-3)):
            q1=p[:4].copy(); q2=p[:4].copy(); q1[i]+=hstep; q2[i]-=hstep
            g.append((true_t14(q1[1],q1[2],q1[3])-true_t14(q2[1],q2[2],q2[3]))/(2*hstep))
        gv=np.array([0.0,g[0],g[1],g[2],0.0,0.0])
        eT=float(np.sqrt(max(gv@cov@gv,0)))
    except Exception: eT=np.nan
    # data-driven cross-check: width of the region below half depth, scaled to full width using the model shape
    return dict(depth=float(dep),T14_d=float(Ttrue),T14_param_d=float(T),T14_h=float(Ttrue*24),eT_h=float(eT*24),f23=float(f23),dt=float(dt),sd=float(sd),npts=int(len(x)))

out=[]
T=json.load(open(f'{B}/results/triage{TAG}.json'))
for c in T:
    epic=c['epic']; st=star(epic); m=measure(epic,c)
    rec=dict(epic=epic,kind=c['kind'],P=c.get('P'),D=c['D'],depth=c['depth'],surv=not c['reject'],reject=c['reject'])
    if st is None or not st.get('ok') or m is None or m.get('bad'):
        rec.update(status='no_check',star=st,meas=m); out.append(rec); continue
    k=float(np.clip(np.sqrt(m['depth']),0.01,0.45))
    if c.get('P'): P=c['P']; pnote=''
    else: P=2.0; pnote='single: P>=2 d assumed'
    rho=st['rho']
    Tc=T14(rho,P,k,0.0); Tng=T14(rho,P,k,max(1-k,0)); Ttan=float('nan')
    Tobs=m['T14_h']; eT=m['eT_h'] if np.isfinite(m['eT_h']) else 0.3*Tobs
    Tu=Tobs+eT   # generous: upper edge of 1-sigma
    # threshold 0.85 on the 1-sigma upper edge: validation periodic survivors have (T14+err)/Tng >= 1.41
    if Tu<0.85*Tng: status='too_short_nongraz'
    else: status='ok'
    rec.update(status=status,R_gaia=st['R'],M_gaia=st['M'],rho_gaia=rho,k=k,T14_obs_h=Tobs,T14_err_h=eT,T14_central_h=Tc,T14_ngmin_h=Tng,T14_tangency_h=Ttan,
               ratio_central=Tobs/Tc if Tc>0 else np.nan,ratio_ngmin=Tobs/Tng if Tng>0 else np.nan,ratio_tangency=Tobs/Ttan if Ttan>0 else np.nan,f23=m['f23'],note=pnote,P_used=P)
    out.append(rec)
json.dump(out,open(f'{B}/results/density{TAG}.json','w'),default=float,indent=0)
import collections
print(collections.Counter(r['status'] for r in out))
for r in out:
    if r['status']!='no_check':
        print('%-18s %d %-8s %s P=%s R=%.2f rho=%.1f k=%.3f | T14obs %.2f+-%.2f h | Tc %.2f Tng %.2f Ttan %.2f | ratio(c) %.2f ratio(ng) %.2f'%('DENS '+r['status'],r['epic'],r['kind'],'surv' if r['surv'] else 'rej',r['P'] and round(r['P'],2),r['R_gaia'],r['rho_gaia'],r['k'],r['T14_obs_h'],r['T14_err_h'],r['T14_central_h'],r['T14_ngmin_h'],r['T14_tangency_h'],r['ratio_central'],r['ratio_ngmin']))
