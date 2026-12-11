"""injection-recovery: python 05_inject.py NSTARS  -> results/inject/EPIC.json (resumable, 1 process)"""
import sys, os, json, numpy as np
sys.path.insert(0,'/workspace/exo-search/scripts'); sys.path.insert(0,'/workspace/k2-search/scripts')
import pandas as pd, k2lib
B='/workspace/k2-search'; os.makedirs(f'{B}/results/inject',exist_ok=True)
N=int(sys.argv[1])
d=pd.read_csv(f'{B}/meta/targets.csv').sample(N,random_state=7)
for _,r in d.iterrows():
    of=f'{B}/results/inject/{int(r.epic)}.json'
    if os.path.exists(of): continue
    meta=dict(camps=str(r.camps),rho=float(r.rho) if np.isfinite(r.rho) else 1.0,kp=float(r.k2_kepmag),rad=float(r.k2_rad))
    lc=k2lib.load_k2(int(r.epic),[int(x) for x in str(r.camps).split(';')])
    if lc is None: json.dump([],open(of,'w')); continue
    rng=np.random.default_rng(int(r.epic)%100000); res=[]
    for k in range(6):
        single=(k==5)
        Rp=rng.uniform(1,4); P=float(np.exp(rng.uniform(np.log(1),np.log(25)))) if not single else 2000.
        t0=float(rng.uniform(lc['t'].min()+2,lc['t'].min()+2+min(P,60)))
        b=rng.uniform(0,0.7); k_=Rp*0.009168/max(meta['rad'],0.08); dep=min(k_**2,0.3)
        D=0.54*(P/365.)**(1/3)*meta['rho']**(-1/3)*np.sqrt(max(1-b*b,0.05))
        def inj(t,P=P,t0=t0,D=D,dep=dep):
            ph=np.abs(((t-t0+0.5*P)%P)-0.5*P); ing=min(D*k_/(1+k_),D/3)
            m=np.clip((D/2-ph)/max(ing,1e-4),0,1)
            return 1-dep*m
        lcc={kk:(v.copy() if isinstance(v,np.ndarray) else v) for kk,v in lc.items()}
        try: o=k2lib.run(int(r.epic),meta=meta,inject=inj,lc=lcc)
        except Exception as ex: res.append(dict(err=repr(ex)[:100])); continue
        hit=False; snr=None
        if single:
            for e in o['single']:
                if abs(e['tc']-t0)<0.2 and e['snr']>=10: hit=True; snr=e['snr']
            ok_cov=bool(np.any(np.abs(lc['t']-t0)<D/2))
        else:
            ok_cov=True
            for c in o['periodic']+o.get('long',[]):
                if c['snr']>=10 and c.get('sde',0)>=8 and any(abs(c['P']*m/P-1)<0.005 for m in (1,2,0.5)): hit=True; snr=c['snr']
        exp=dep/(o['sig_ppm']/1e6)*np.sqrt(max(np.sum(np.abs(((lc['t']-t0+0.5*P)%P)-0.5*P)<D/2),1))
        res.append(dict(Rp=Rp,P=P,t0=t0,D=D,depth=dep,single=single,covered=ok_cov,hit=hit,snr=snr,expsnr=float(exp)))
    json.dump(res,open(of,'w'))
    print(r.epic,sum(x.get('hit',False) for x in res),flush=True)
