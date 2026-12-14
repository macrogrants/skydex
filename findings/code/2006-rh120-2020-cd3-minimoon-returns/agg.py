import pickle, glob, sys, numpy as np
from datetime import datetime, timedelta
def d(jd): return (datetime(2000,1,1,12)+timedelta(days=float(jd)-2451545.0)).strftime('%Y-%m-%d')
def yr(jd): return 2000+(jd-2451545.0)/365.25
def load(name, files=None):
    tag=name.replace(' ','_'); eps=None
    for f in (files or [f'out/cl_{tag}_{di}.pkl' for di in (-1,1)]):
        try: x=pickle.load(open(f,'rb'))
        except FileNotFoundError: return None
        if eps is None: eps=[[] for _ in x['caps']]
        for k,c in enumerate(x['caps']): eps[k]+=list(c)
    # merge episodes touching each other (split at the start epoch or 1-step gaps)
    out=[]
    for e in eps:
        e=sorted(e); m=[]
        for s in e:
            if m and s[0]-m[-1][1] <= 1.5:
                p=m[-1]; m[-1]=(p[0],s[1],s[1]-p[0],min(p[3],s[3]),p[4]+s[4])
            else: m.append(s)
        out.append(m)
    return out
def windows(eps, gap_yr=3.0):
    allst=sorted((yr(s[0]),k,s) for k,e in enumerate(eps) for s in e)
    groups=[]
    for y,k,s in allst:
        if groups and y-groups[-1]['ylast']<=gap_yr: g=groups[-1]
        else: g={'items':[]}; groups.append(g)
        g['items'].append((k,s)); g['ylast']=y
    return groups
if __name__=='__main__':
    names=sys.argv[1:]
    for n in names:
        if '=' in n: n, fl = n.split('='); eps=load(n, fl.split(','))
        else: eps=load(n)
        if eps is None: print(n,'pending'); continue
        N=len(eps); print(f'== {n}  ({N} orbits incl. nominal)')
        for g in windows(eps):
            ks=set(k for k,_ in g['items'])
            # per-clone: total days, max rev, earliest start, latest end
            per={}
            for k,s in g['items']:
                p=per.setdefault(k,[s[0],s[1],0.0,9,0.0]); p[0]=min(p[0],s[0]); p[1]=max(p[1],s[1]); p[2]+=s[2]; p[3]=min(p[3],s[3]); p[4]=max(p[4],s[4])
            arr=np.array(list(per.values()))
            nom = 0 in ks
            st=np.percentile(arr[:,0],[16,50,84]); en=np.percentile(arr[:,1],[16,50,84])
            print(f"  {d(st[1])} -> {d(en[1])}  frac={len(ks)/N:.2f}  nominal={'Y' if nom else 'n'}  days(med)={np.median(arr[:,2]):.0f}  rmin(med)={np.median(arr[:,3]):.4f}  rev(med/max)={np.median(arr[:,4]):.2f}/{arr[:,4].max():.2f}  TCO frac={np.mean(arr[:,4]>=1)*len(ks)/N:.2f}  start16-84 {d(st[0])}..{d(st[2])}")
