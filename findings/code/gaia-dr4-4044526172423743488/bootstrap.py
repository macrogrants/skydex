"""Bootstrap, known-good/known-bad controls and sign-flip null for the orbit.
Uses the saved draws when present; pass --rerun to regenerate them (about 10 min on 6 cores)."""
import os; os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np, pandas as pd, requests, io, sys, time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from orbitfit import *
CTRL=HERE/'downloads'; CTRL.mkdir(exist_ok=True)
def dl(sid,t):
    fn=str(CTRL/f'{sid}_{t}.csv')
    if os.path.exists(fn): return fn
    for k in range(4):
        try:
            r=requests.get("https://gea.esac.esa.int/data-server/data",params=dict(ID=f"Gaia DR4 {sid}",RELEASE="Gaia DR4",RETRIEVAL_TYPE=t,DATA_STRUCTURE="DATAMODEL_GAIA",FORMAT="csv"),timeout=120)
            if r.ok and r.content.startswith(b'solution_id'): open(fn,'wb').write(r.content); return fn
        except Exception: pass
        time.sleep(3)
def load_any(sid):
    d=pd.read_csv(CTRL/f'{sid}_EPOCH_ASTROMETRY.csv'); R=[]
    for j,r in d.iterrows():
        ok=bl(r.used_by_agis_al); t,a,y,s=arr(r.obs_time_tcb)/8.64e13-2739.375,arr(r.scan_pos_angle),arr(r.centroid_pos_al),arr(r.centroid_pos_error_al)
        for l in np.flatnonzero(ok&np.isfinite(y)&np.isfinite(s)): R.append([t[l]+r.obs_time_bary_corr/8.64e13,a[l],r.parallax_factor_al,y[l],s[l],j])
    return transit_bin(np.array(sorted(R)))
PG=1/np.arange(1/3000,1/10,1/(6*1700))
IU=np.triu_indices(9)
def prep(B):
    t,psi=B[:,0],np.radians(B[:,1]); X=single(B); G=[]
    for P in PG:
        a=2*np.pi*t/P; s,c=np.sin(psi),np.cos(psi)
        G.append(np.c_[X,c*np.cos(a),s*np.cos(a),c*np.sin(a),s*np.sin(a)])
    return np.array(G)/B[:,4][None,:,None]
def pgram(G,y,w):
    Gw=G*w[None,:,None]; A=np.einsum('gni,gnj->gij',Gw,Gw); r=np.einsum('gni,n->gi',Gw,y*w)
    A[:,range(9),range(9)]*=1+1e-10
    return (y*y*w*w).sum()-np.einsum('gi,gi->g',r,np.linalg.solve(A,r[...,None])[...,0])
def best(B,G,w,nt=4):
    c=pgram(G,B[:,3]/B[:,4],w); pk=[]
    for i in np.argsort(c):
        if all(abs(i-k)>4 for k in pk): pk.append(i)
        if len(pk)==nt: break
    o=None
    for i in pk:
        P=PG[i]
        for e in(.1,.45):
            for ph in(0,.33,.67):
                try: v,b,r=fitorb(B,(P,ph*P,e),w,span=.04 if P<400 else .4)
                except Exception: continue
                if o is None or r@r<o[0]: o=(r@r,v[0],v[2],*elems(b,v),b[4])
    return o
def task(a):
    B,seed,kind=a; global _c
    k=B.tobytes()
    if globals().get('_k')!=k: globals()['_k']=k; globals()['_G']=prep(B)
    G=globals()['_G']; rng=np.random.default_rng(seed); n=len(B)
    if kind=='boot': return best(B,G,np.sqrt(np.bincount(rng.integers(0,n,n),minlength=n)))
    if kind=='visit':
        g=np.r_[0,np.cumsum(np.diff(B[:,0])>2)]; m=g.max()+1; return best(B,G,np.sqrt(np.bincount(rng.integers(0,m,m),minlength=m)[g]))
    b,r=lsq(single(B),B); g=np.r_[0,np.cumsum(np.diff(B[:,0])>2)]; s=rng.choice([-1,1],g.max()+1)[g]  # sign-flip null by visit
    C=B.copy(); C[:,3]=r*s*B[:,4]; y=C[:,3]/C[:,4]; r0=lsq(single(C),C)[1]; return ((r0@r0)-pgram(G,y,np.ones(n)).min())/(r0@r0)
NAMES={('boot','TARGET'):'bootstrap_target_transits',('visit','TARGET'):'bootstrap_target_visits',('boot','GOOD'):'bootstrap_control_good',('boot','BAD'):'bootstrap_control_bad'}
HDR='chi2,period_d,ecc,a0_mas,inc_deg,fM_msun,parallax_mas'
if __name__=='__main__':
    GOOD,BAD='2078568806098099840','2143673707068703744'
    with ThreadPoolExecutor(4) as p: got=list(p.map(lambda s:(s,dl(s,'EPOCH_ASTROMETRY')),[GOOD,BAD]))
    print('controls downloaded',sum(x[1] is not None for x in got),'of',len(got))
    ok={s for s,f in got if f}
    T=transit_bin(load('nss')); sets={'TARGET':T}
    for n,s in(('GOOD P=164.13',GOOD),('BAD P=107.20',BAD)):
        if s in ok: sets[n]=load_any(s)
    nw=max(2,min(6,(os.cpu_count() or 4)-2)); print('workers',nw,flush=True)
    with ProcessPoolExecutor(nw) as ex:
        for n,B in sets.items():
            o=best(B,prep(B),np.ones(len(B))); r=lsq(single(B),B)[1]
            print(f'\n{n}: {len(B)} transits, single chi2 {r@r:.0f}; blind best chi2 {o[0]:.1f} P {o[1]:.2f} e {o[2]:.2f} a0 {o[3]:.3f}',flush=True)
            for kind in(('boot','visit') if n=='TARGET' else('boot',)):
                fn=HERE/(NAMES[kind,n.split()[0]]+'.csv')
                R=np.loadtxt(fn,delimiter=',',skiprows=1) if fn.exists() and '--rerun' not in sys.argv else np.array([x for x in ex.map(task,[(B,i,kind) for i in range(500)],chunksize=10) if x])
                np.savetxt(fn,R,delimiter=',',fmt='%.6f',header=HDR,comments='')
                print(f'  {kind} n={len(R)} 16/50/84%: P',np.percentile(R[:,1],[16,50,84]).round(2),'a0',np.percentile(R[:,3],[16,50,84]).round(3),'fM',np.percentile(R[:,5],[16,50,84]).round(2),'| frac within 1%% of best P: %.3f'%np.mean(abs(R[:,1]/o[1]-1)<.01),flush=True)
                if n=='TARGET': print('   fM>1: %.3f  fM 2.5%%: %.2f'%(np.mean(R[:,5]>1),np.percentile(R[:,5],2.5)))
        N=np.array(list(ex.map(task,[(T,i,'null') for i in range(1000)],chunksize=10)))
        np.savetxt(HERE/'null_signflip.csv',N,fmt='%.6f',header='fractional_chi2_improvement',comments='')
        c=pgram(prep(T),T[:,3]/T[:,4],np.ones(len(T))); r=lsq(single(T),T)[1]
        print('\nnull (visit sign flips): target circular improvement %.3f; null median %.3f max %.3f; n>=target %d/1000'%((r@r-c.min())/(r@r),np.median(N),N.max(),(N>=(r@r-c.min())/(r@r)).sum()))
    print('\nflexible scan-angle-only models (any bias that depends only on angle)')
    for K in(4,6,8):
        Xh=np.c_[single(T),harm(T,range(2,K+1))]; rh=lsq(Xh,T)[1]; ro=lsq(np.c_[Xh,orb(T,(P0,T0,E0))],T)[1]
        print(f'  harmonics 2..{K}: chi2 {rh@rh:.1f} ({Xh.shape[1]} par); adding orbit -> {ro@ro:.1f}')
    v0,b0,r0=fitorb(T); print('  orbit only: chi2 %.1f (12 par)'%(r0@r0))
