import sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,'/workspace/exo-search/scripts'); sys.path.insert(0,'/workspace/k2-search/scripts')
import k2lib
from exolib import detrend
from astropy.io import fits
B='/workspace/k2-search'
lc=k2lib.load_k2(248731669,[14]); lc,_=k2lib.apply_bad(lc)
OTHERS=[(2.62415, 3076.0376, 0.05), (14.039, 3074.325, 0.1)]
def _omask(t):
    m=np.zeros(len(t),bool)
    for PP,TT,hw in OTHERS:
        ph=((t-TT+0.5*PP)%PP)-0.5*PP; m|=np.abs(ph)<hw
    return m
_m=~_omask(lc['t']); lc={k:(v[_m] if hasattr(v,'__len__') and not isinstance(v,str) and len(v)==len(_m) else v) for k,v in lc.items()}
t,f,sec=lc['t'],lc['f'],lc['sec']; fl,_=detrend(t,f,0.5)
sd=1.4826*np.median(np.abs(fl-np.median(fl))); print('per-cadence sigma ppm',sd*1e6)
P0=21.9566; T00=3077.96
# refine ephemeris by box scan (C12 + C19), width 0.04 d
def chi(P,t0,wid=0.10,sel=None):
    ph=((t-t0+0.5*P)%P)-0.5*P
    m=np.abs(ph)<wid/2; o=(np.abs(ph)>wid)&(np.abs(ph)<0.6)
    if m.sum()<5: return -1e9,0
    dep=np.median(fl[o])-np.mean(fl[m]); return dep/(sd/np.sqrt(m.sum())),dep
best=(-1,0,0,0)
for P in np.arange(P0-0.02,P0+0.02,0.0005):
    for t0 in np.arange(T00-0.06,T00+0.06,0.005):
        s,dep=chi(P,t0)
        if s>best[0]: best=(s,P,t0,dep)
print('refined: SNR %.1f P %.6f t0 %.4f depth %.0f ppm'%best[:3]+(best[3]*1e6,) if False else 'refined SNR %.1f P %.6f t0 %.4f depth %.0f ppm'%(best[0],best[1],best[2],best[3]*1e6))
P,T0=best[1],best[2]
# duration scan
for wid in (0.06,0.08,0.10,0.12,0.14,0.16):
    s,dep=chi(P,T0,wid); print('  box width %.2f d (%.1f h): depth %.0f ppm SNR %.1f'%(wid,wid*24,dep*1e6,s))
# epoch list
ns=range(-2,50)
ev=[]
for n in ns:
    tc=T0+n*P
    m=np.abs(t-tc)<0.05
    o=(np.abs(t-tc)>0.15)&(np.abs(t-tc)<0.7)
    if m.sum()>=1 and o.sum()>=10: ev.append((n,tc,int(m.sum()),float((np.median(fl[o])-np.mean(fl[m]))*1e6),int(sec[m][0])))
# empirical per-event error: random same-size windows in the same campaign
rng=np.random.default_rng(1)
def null_sigma(camp,nc,N=600):
    idx=np.where(sec==camp)[0]; out=[]
    for k in range(N):
        i=rng.choice(idx); tc=t[i]
        if np.min(np.abs(((tc-T0+0.5*P)%P)-0.5*P))<0.2: continue
        m=np.abs(t-tc)<0.05; o=(np.abs(t-tc)>0.15)&(np.abs(t-tc)<0.7)
        if m.sum()>=max(1,nc-1) and o.sum()>=10: out.append((np.median(fl[o])-np.mean(fl[m]))*1e6)
    return np.std(out),np.mean(out),len(out)
ev2=[]
for n,tc,nc,dep,c in ev:
    s,mu,N=null_sigma(c,nc); ev2.append(dict(n=n,tc=tc,nc=nc,dep=dep,camp=c,err=s))
print('events',len(ev2))
for e in ev2: print('  n=%3d tc %.3f camp %d ncad %d depth %6.0f +- %4.0f ppm  (%.1f sigma)'%(e['n'],e['tc'],e['camp'],e['nc'],e['dep'],e['err'],e['dep']/e['err']))
def wmean(es):
    if not es: return None
    w=np.array([1/e['err']**2 for e in es]); d=np.array([e['dep'] for e in es]); return float((w*d).sum()/w.sum()),float(1/np.sqrt(w.sum())),len(es)
c14=[e for e in ev2 if e['camp']==14]
print('ALL C14: %.0f +- %.0f ppm (n=%d)'%wmean(c14))
c19=[e for e in ev2 if e['camp']==19]
pass
odd=[e for e in c14 if e['n']%2]; even=[e for e in c14 if e['n']%2==0]
mo,eo,no=wmean(odd); me,ee,ne=wmean(even)
print('ODD  %.0f +- %.0f (n=%d); EVEN %.0f +- %.0f (n=%d); diff %.0f +- %.0f ppm = %.1f sigma'%(mo,eo,no,me,ee,ne,me-mo,np.hypot(eo,ee),(me-mo)/np.hypot(eo,ee)))
h=np.median([e['n'] for e in c14]); a=[e for e in c14 if e['n']<=h]; b_=[e for e in c14 if e['n']>h]
m1=wmean(a); m2=wmean(b_); print('first half %.0f +- %.0f (n=%d); second half %.0f +- %.0f (n=%d); diff %.1f sigma'%(m1+m2+((m2[0]-m1[0])/np.hypot(m1[1],m2[1]),)) if False else 'first half %.0f +- %.0f (n=%d); second half %.0f +- %.0f (n=%d); diff %.1f sigma'%(m1[0],m1[1],m1[2],m2[0],m2[1],m2[2],(m1[0]-m2[0])/np.hypot(m1[1],m2[1])))
qs=np.array_split(sorted(c14,key=lambda e:e['n']),4)
print('quarters:',[tuple(round(x) for x in wmean(list(q))[:2])+(len(q),) for q in qs])
d=np.array([e['dep'] for e in c14]); er=np.array([e['err'] for e in c14]); mu=wmean(c14)[0]
chi2=np.sum(((d-mu)/er)**2); print('per-event scatter: chi2 %.1f for %d dof; fraction of events > 0: %.2f; min sigma %.1f'%(chi2,len(d)-1,np.mean(d>0),(d/er).min()))
# jackknife: leave one out mean range
jk=[wmean([e for e in c14 if e is not x])[0] for x in c14]; print('leave-one-out mean range %.0f - %.0f ppm'%(min(jk),max(jk)))
# 2P fold: depth at phase 0 and 0.5 of 2P
P2=2*P
for lab,off in (('2P phase 0.0 (even events)',0.0),('2P phase 0.5 (odd events)',0.5),('P phase 0.5 (secondary)',0.5*P)):
    pp=P2 if '2P' in lab else P
    tt0=T0+(off*P2 if '2P' in lab else off)
    ph=((t-tt0+0.5*pp)%pp)-0.5*pp
    m=np.abs(ph)<0.05; o=(np.abs(ph)>0.15)&(np.abs(ph)<0.7)
    print('  %-30s depth %.0f +- %.0f ppm (n=%d cad)'%(lab,(np.median(fl[o])-np.mean(fl[m]))*1e6,sd/np.sqrt(m.sum())*1e6*1e0,m.sum()))
# P/2 check (phase 0.25, 0.75 of P: events at half period would be at 0.5)
# thruster firings
h13=fits.open('/var/tmp/k2-search-data/e248b/tpf_c14.fits.gz'); dd=h13[1].data; tq=np.array(dd['TIME'],float); qq=np.array(dd['QUALITY'],int)
thr=tq[((qq&1048576)>0)&np.isfinite(tq)]; gt=[]
for x in thr:
    if not gt or x-gt[-1][-1]>0.1: gt.append([x])
    else: gt[-1].append(x)
fire=np.array([np.mean(g) for g in gt]); Pf=np.median(np.diff(fire)); print('n firings',len(fire),'median interval',Pf,' P/Pf =',P/Pf)
since=[]
for e in c14:
    pv=fire[fire<e['tc']]; since.append(e['tc']-pv[-1] if len(pv) else np.nan)
since=np.array(since); print('days since firing per event:',np.round(since,3)); print('roll phase (since/Pf):',np.round((since/Pf)%1,2))
# gap proximity
def gapdist(tc):
    tt=t[sec==14]; i=np.searchsorted(tt,tc); l=tt[i-1] if i>0 else -1e9; r=tt[i] if i<len(tt) else 1e9
    # nearest big gap (>0.05d) edge
    dts=np.diff(tt); big=np.where(dts>0.05)[0]; edges=np.concatenate([tt[big],tt[big+1]]) if len(big) else np.array([1e9])
    return float(np.min(np.abs(edges-tc)))
gd=np.array([gapdist(e['tc']) for e in c14]); print('gap distance (d):',np.round(gd,2))
far=[e for e,g in zip(c14,gd) if g>0.1]; print('events >0.1 d from any gap: n=%d mean %.0f +- %.0f'%(len(far),*wmean(far)[:2]))
nofire=[e for e,s in zip(c14,since) if s>0.03]; print('events >0.03 d after firing: n=%d mean %.0f +- %.0f'%(len(nofire),*wmean(nofire)[:2]))
# roll-phase matched controls
ctrl=[];
for s in since:
    for fi in fire:
        tc=fi+s
        if np.min(np.abs(((tc-T0+0.5*P)%P)-0.5*P))<0.3: continue
        m=(np.abs(t-tc)<0.05)&(sec==14); o=(np.abs(t-tc)>0.15)&(np.abs(t-tc)<0.7)&(sec==14)
        if m.sum()>=2 and o.sum()>=10: ctrl.append((np.median(fl[o])-np.mean(fl[m]))*1e6)
ctrl=np.array(ctrl); print('roll-phase-matched controls n=%d: mean %.0f std %.0f ppm; max %.0f; count > 600 ppm: %d; > 1000: %d; real events mean %.0f'%(len(ctrl),ctrl.mean(),ctrl.std(),ctrl.max(),(ctrl>600).sum(),(ctrl>800).sum(),mu))
# all-phase false alarm: dips with depth>=1800 ppm for >=2 cad windows over whole LC
allv=[]
for tc in np.arange(t[sec==14].min()+0.5,t[sec==14].max()-0.5,0.0204*3):
    m=(np.abs(t-tc)<0.05); o=(np.abs(t-tc)>0.15)&(np.abs(t-tc)<0.7)
    if m.sum()>=2 and o.sum()>=10: allv.append((np.median(fl[o])-np.mean(fl[m]))*1e6)
allv=np.array(allv); print('any-time 2-cad windows n=%d: frac > 1800 ppm: %.4f ; frac>1500 %.4f (expect chance to see 14/17 events above 1800: tiny)'%(len(allv),(allv>800).mean(),(allv>600).mean()))
json.dump(dict(P=P,T0=T0,events=ev2,ctrl=ctrl.tolist(),since=since.tolist(),fire=fire.tolist(),sd=sd),open(B+'/results/e248d_phot.json','w'))
