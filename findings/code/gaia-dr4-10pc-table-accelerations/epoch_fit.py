# DR4 epoch astrometry: position, parallax, proper motion and line-of-sight speed free, exact uniform-motion geometry
import sys,json,numpy as np
from astropy.table import Table
from scipy.optimize import least_squares,minimize
A=4.740470463; M=180/np.pi*3600e3
NAMES={2552928187080872832:"van Maanen 2",5332606522595645952:"LAWD 37",3713594960831605760:"Wolf 489",3022956969731332096:"HL 4",5639391810273308416:"CD-32 5613"}
def arr(x): return np.ma.filled(np.ma.asarray(x,dtype=float),np.nan)
def load(t):
    n=len(t); D={}
    tt=np.stack([arr(x) for x in t['obs_time_tcb']]); bc=np.asarray(t['obs_time_bary_corr'],float)
    D['t']=(tt+bc[:,None])/1e9/86400/365.25-7.5                    # years from J2017.5 (TCB), at the barycentre; data are ns from J2010.0
    D['th']=np.radians(np.stack([arr(x) for x in t['scan_pos_angle']]))
    D['w']=np.stack([arr(x) for x in t['centroid_pos_al']]); D['e']=np.stack([arr(x) for x in t['centroid_pos_error_al']])
    D['cf']=np.stack([arr(x) for x in t['colour_factor_al']])
    D['use']=np.stack([np.array([str(y).lower() in('true','1','t') for y in x]) for x in t['used_by_agis_al']])
    D['f']=np.repeat(np.asarray(t['parallax_factor_al'],float)[:,None],10,1); D['rb']=np.repeat((bc/1e9/499.004784)[:,None],10,1)
    D['tr']=np.repeat(np.arange(n)[:,None],10,1); D['ccd']=np.repeat(np.arange(10)[None],n,0); D['nu']=float(t['nu_eff_used_in_astrometry'][0]); D['xs']=float(t['agis_source_excess_noise'][0]); D['tid']=np.asarray(t['transit_id'])
    ok=np.isfinite(D['w'])&np.isfinite(D['e'])&(D['ccd']>0)&(abs(D['w'])<1e6)
    D['ok']=ok; return D
def pick(D,m): return {k:(v[m] if isinstance(v,np.ndarray) and v.shape==m.shape else v) for k,v in D.items()}
# q: a0,d0,plx,mua,mud,vr,(dnu) [,acc_a,acc_d]
def model(q,d,mode='lin'):
    a0,d0,p,ma,md,vr,dn=q[:7]; t=d['t']; den=1+(t*vr*p/A-p*d['rb'])/M; s,c=np.sin(d['th']),np.cos(d['th'])
    a=a0+ma*t; b=d0+md*t
    if mode=='acc': a=a+.5*q[7]*t*t; b=b+.5*q[8]*t*t
    return (a*s+b*c+p*d['f'])/den+dn*d['cf']
def solve(d,jc=0.,jt=0.,mode='lin',colour=True,q0=None):
    n=9 if mode=='acc' else 7; free=[i for i in range(n) if (i!=6 or colour) and (i!=5 or mode=='lin')]
    q=np.zeros(n); q[2]=200 if q0 is None else q0[2]
    if q0 is not None: q[:7]=q0[:7]
    v=d['e']**2+jc**2; tr=d['tr']
    ids,inv=np.unique(tr,return_inverse=True); S=np.bincount(inv,1/v)
    def wh(x):   # applies the inverse covariance of (diag v + jt^2 block)
        y=x/(v if x.ndim==1 else v[:,None])
        if jt==0: return y
        k=jt**2/(1+jt**2*S)
        if x.ndim==1: return y-(k*np.bincount(inv,y))[inv]/v
        return np.stack([y[:,i]-(k*np.bincount(inv,y[:,i]))[inv]/v for i in range(x.shape[1])],1)
    step=np.array([1,1,1,1,1,1,.01,.1,.1])[:n]
    for it in range(8):
        f0=model(q,d,mode); J=np.stack([(model(q+np.eye(n)[i]*step[i],d,mode)-model(q-np.eye(n)[i]*step[i],d,mode))/2/step[i] for i in free],1)
        r=d['w']-f0; WJ=wh(J); N=J.T@WJ; dq=np.linalg.solve(N,WJ.T@r); q[free]+=dq
        if np.all(abs(dq)<1e-7*np.maximum(1,abs(q[free]))): break
    r=d['w']-model(q,d,mode); C=np.zeros((n,n)); C[np.ix_(free,free)]=np.linalg.inv(N)
    logdet=np.log(v).sum()+np.log(1+jt**2*S).sum(); chi2=r@wh(r)
    return q,C,r,chi2,-.5*(chi2+logdet),len(free)
def clip(d,**k):
    m=np.ones(len(d['w']),bool)
    for i in range(6):
        q,C,r,c,L,nf=solve(pick(d,m),**k); rr=d['w']-model(q,d,k.get('mode','lin')); s=1.4826*np.median(abs(rr[m]/np.sqrt(d['e'][m]**2+k.get('jc',0)**2))); mm=abs(rr)<5*max(1,s)*np.sqrt(d['e']**2+k.get('jc',0)**2)
        if (mm==m).all(): break
        m=mm
    return m
if __name__=='__main__':
    rng=np.random.default_rng(7); out={}
    T=[Table.read(f,format='ascii.ecsv') for f in sys.argv[2:]]
    for t0 in T:
      for sid in np.unique(np.asarray(t0['source_id'])):
        t=t0[np.asarray(t0['source_id'])==sid]; D=load(t); nm=NAMES.get(int(sid),str(sid)); print('=== %s  transits %d, usable AF CCDs %d, used by AGIS %d, excess noise %.3f, nu %.4f, t %.2f..%.2f'%(nm,len(t),D['ok'].sum(),(D['ok']&D['use']).sum(),D['xs'],D['nu'],np.nanmin(D['t']),np.nanmax(D['t']))); o={}
        for lab,m in (('agis',D['ok']&D['use']),('all',D['ok'])):
            d=pick(D,m); d=pick(d,clip(d,jc=.05)) if lab=='all' else d
            # maximum-likelihood noise: per CCD (jc) and per transit (jt)
            f=lambda x:-solve(d,jc=abs(x[0]),jt=abs(x[1]))[4]; b=min((minimize(f,x0,method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-4)) for x0 in ([.03,.03],[.08,.02],[.02,.08])),key=lambda r:r.fun); jc,jt=abs(b.x)
            b1=minimize(lambda x:-solve(d,jc=abs(x[0]))[4],[.05],method='Nelder-Mead'); j1=abs(b1.x[0])
            for l2,k in (('per-CCD noise only',dict(jc=j1)),('per-CCD + per-transit',dict(jc=jc,jt=jt)),('same, colour fixed',dict(jc=jc,jt=jt,colour=False))):
                q,C,r,c,L,nf=solve(d,**k); print('%-5s %-22s n %d jc %.3f jt %.3f chi2/dof %.3f lnL %.1f | plx %.4f+-%.4f pm %.4f %.4f vr %.2f +- %.2f nu %.4f'%(lab,l2,len(r),k['jc'],k.get('jt',0),c/(len(r)-nf),L,q[2],C[2,2]**.5,q[3],q[4],q[5],C[5,5]**.5,D['nu']+q[6])); o[lab+' '+l2]=[q[5],C[5,5]**.5]
            k=dict(jc=jc,jt=jt); qa,Ca,_,_,La,_=solve(d,mode='acc',**k); m0=np.hypot(qa[3],qa[4]); u=np.array([qa[3],qa[4]])/m0; w=np.array([u[1],-u[0]]); c2=Ca[7:,7:]; kk=2*m0*qa[2]/M/A
            print('      acc: %.4f %.4f  along %.4f+-%.4f (vr %.2f+-%.2f) across %.4f+-%.4f'%(qa[7],qa[8],qa[7:]@u,(u@c2@u)**.5,-(qa[7:]@u)/kk,(u@c2@u)**.5/kk,qa[7:]@w,(w@c2@w)**.5))
            # bootstrap over visits (transits closer than 0.6 day kept together) with the two-level noise
            q0,*_=solve(d,**k); tt=np.array([d['t'][d['tr']==i].mean() for i in np.unique(d['tr'])])*365.25; ids=np.unique(d['tr']); od=np.argsort(tt); g=np.zeros(len(tt),int); g[od]=np.r_[0,np.cumsum(np.diff(tt[od])>.6)]; ng=g.max()+1; idx=[np.flatnonzero(np.isin(d['tr'],ids[g==j])) for j in range(ng)]
            B=[]
            for i in range(400):
                s=rng.integers(0,ng,ng); ii=np.concatenate([idx[j] for j in s]); db=pick(d,np.ones(len(d['w']),bool)); db={kk_:(v[ii] if isinstance(v,np.ndarray) and v.shape==d['w'].shape else v) for kk_,v in d.items()}; db['tr']=np.concatenate([d['tr'][idx[j]]+1000*n for n,j in enumerate(s)])
                try: B.append(solve(db,q0=q0,**k)[0][5])
                except Exception: pass
            B=np.array(B); lo,hi=np.percentile(B,[16,84]); print('      visit bootstrap (%d visits): median %.2f, 16-84%% half-width %.2f'%(ng,np.median(B),(hi-lo)/2)); o[lab+' boot']=[float(np.median(B)),float((hi-lo)/2)]
            # halves: leave out one year at a time
            yr=np.floor(d['t']+7.5-4.6+1e-9); print('      leave a year out:',' '.join('%.1f'%solve(pick(d,yr!=y),**k)[0][5] for y in np.unique(yr)))
            if lab=='agis':  # planted speed test: add 30 km/s to the data and refit
                qi=q0.copy(); qi[5]+=30; d2=dict(d); d2['w']=d['w']+model(qi,d)-model(q0,d); print('      planted +30 km/s recovered as %+.2f'%(solve(d2,**k)[0][5]-q0[5]))
        out[nm]=o
    json.dump(out,open(sys.argv[1],'w'),indent=1)
