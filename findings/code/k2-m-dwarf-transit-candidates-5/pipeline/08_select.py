"""select candidates from results/stars -> results/candidates.json ; computes cross-star coincidence of single events"""
import json, glob, numpy as np, sys, collections
od=sys.argv[1] if len(sys.argv)>1 else 'results/stars'
R=[]
for f in glob.glob(f'/workspace/k2-search/{od}/*.json'):
    try: r=json.load(open(f))
    except Exception: continue
    if r.get('error'): continue
    R.append(r)
# coincidence: single-event times (snr>=7) across all stars, binned 0.1 d
tim=collections.Counter()
for r in R:
    for e in r['single']:
        if e['snr']>=7: tim[round(e['tc']*10)]+=1
def coinc(tc): return sum(tim[round(tc*10)+k] for k in (-1,0,1))-1
C=[]
for r in R:
    m=r.get('meta') or {}
    base=dict(epic=r['epic'],kp=m.get('kp'),rad=m.get('rad'),teff=m.get('teff'),sig_ppm=r['sig_ppm'],camps=r['camps'])
    for kind in ('periodic','long'):
        for c in r.get(kind,[]):
            if c['snr']>=10 and c.get('sde',0)>=8 and c['D']/c['P']<0.08 and c['depth']<0.05 and c['ntr']>=2:
                if c.get('oe_sig') is not None and c['oe_sig']>4: continue
                if c.get('sec_snr') is not None and c['sec_snr']>5: continue
                if c['maxfrac']>0.7: continue   # one epoch dominates
                C.append(dict(base,kind=kind,**{k:c[k] for k in ('P','t0','D','depth','snr','ntr','oe_sig','sec_snr','maxfrac','sde')}))
    for c in r.get('linked',[]):
        if c['snr']>=10 and c['depth']<0.05:
            C.append(dict(base,kind='linked',P=c['P'],t0=c['t0'],D=c['D'],depth=c['depth'],snr=c['snr'],ntr=c['ntr'],duo=c.get('duo')))
    for e in r['single'][:3]:
        if e['snr']>=10 and e['depth']<0.05 and e['cov_b']>=3 and e['cov_a']>=3 and e['D']>=0.08:
            cc=coinc(e['tc'])
            if cc>=2: continue
            C.append(dict(base,kind='single',P=None,t0=e['tc'],D=e['D'],depth=e['depth'],snr=e['snr'],coinc=cc))
# one per star+kind: best snr
best={}
for c in C:
    k=(c['epic'],c['kind'])
    if k not in best or c['snr']>best[k]['snr']: best[k]=c
C=sorted(best.values(),key=lambda c:-c['snr'])
tag=sys.argv[2] if len(sys.argv)>2 else ''
json.dump(C,open(f'/workspace/k2-search/results/candidates{tag}.json','w'))
print('stars',len(R),'candidates',len(C),collections.Counter(c['kind'] for c in C))
for c in C[:40]: print(c['epic'],c['kind'],c.get('P') and round(c['P'],3),round(c['t0'],2),round(c['depth']*1e6),round(c['snr'],1),c.get('coinc'),c['kp'],c['rad'])
