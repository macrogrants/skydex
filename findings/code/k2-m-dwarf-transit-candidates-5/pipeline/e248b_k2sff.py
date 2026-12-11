import sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,'/workspace/exo-search/scripts'); sys.path.insert(0,'/workspace/k2-search/scripts')
import k2lib
from exolib import detrend
J=json.load(open('/workspace/k2-search/results/e248b_phot.json')); P,T0=J['P'],J['T0']
for src in ('everest','k2sff'):
    lc=k2lib.load_k2(248731669,[14],src=src); lc,_=k2lib.apply_bad(lc)
    t,f=lc['t'],lc['f']; fl,_=detrend(t,f,0.5)
    ok=np.isfinite(fl); t=t[ok]; fl=fl[ok]
    sd=1.4826*np.median(np.abs(fl-np.median(fl)))
    def snr(P,t0,wid=0.04):
        ph=((t-t0+0.5*P)%P)-0.5*P; m=np.abs(ph)<wid/2; o=(np.abs(ph)>wid)&(np.abs(ph)<0.4)
        if m.sum()<5: return 0,0
        dep=np.median(fl[o])-np.mean(fl[m]); return dep/(sd/np.sqrt(m.sum())),dep
    s,d=snr(P,T0); rng=np.random.default_rng(5)
    nph=[snr(P,T0+rng.uniform(0.1,P-0.1))[0] for _ in range(3000)]
    nP=[]
    for _ in range(1500):
        Pr=rng.uniform(2.5,4.0); nP.append(max(snr(Pr,T0+rng.uniform(0,Pr))[0],0))
    # without events near gaps/with sigma-clipped worst event
    print(src,'N',len(t),'sd ppm %.0f'%(sd*1e6),'SNR %.1f depth %.0f ppm'%(s,d*1e6),'| random-phase null max %.1f, p99.9 %.1f | random-P null max %.1f p99.9 %.1f'%(max(nph),np.percentile(nph,99.9),max(nP),np.percentile(nP,99.9)))
    # fold depth by half
    n=np.round((t-T0)/P); 
    for lab,sel in (('first half',n<13),('second half',n>=13),('odd',n%2==1),('even',n%2==0)):
        ph=((t-T0+0.5*P)%P)-0.5*P; m=sel&(np.abs(ph)<0.02); o=sel&(np.abs(ph)>0.08)&(np.abs(ph)<0.4)
        print('   ',lab,'depth %.0f +- %.0f ppm'%((np.median(fl[o])-np.mean(fl[m]))*1e6,sd/np.sqrt(m.sum())*1e6))
