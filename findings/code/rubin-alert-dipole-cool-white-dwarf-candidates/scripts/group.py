import pandas as pd, numpy as np
x=pd.read_csv('data/dip_all.csv',dtype={'oid':str})
x=x[x.ssobjectid==0]
lat=np.radians(-30.2446); lon=-70.7494
def circ(a):
    r=np.radians(a); C,S=np.cos(r).mean(),np.sin(r).mean(); R=np.hypot(C,S)
    return np.degrees(np.arctan2(S,C)), np.degrees(np.sqrt(-2*np.log(max(R,1e-9))))
def lst(mjd): return (280.46061837+360.98564736629*(mjd-51544.5)+lon)%360
rows=[]
for oid,g in x.groupby('oid'):
    t=g.mjd.values; nights=pd.Series(np.floor(t-0.5)).nunique()
    if nights<2: continue
    ang,asd=circ(g.dipoleangle)
    H=np.radians(lst(t)-g.ra.values); dec=np.radians(g.dec.values)
    pa=np.degrees(np.arctan2(np.sin(H),np.tan(lat)*np.cos(dec)-np.sin(dec)*np.cos(H)))
    _,parasd=circ(pa); dd=np.abs(((g.dipoleangle.values-pa)+90)%180-90)
    f=g.scienceflux.where(g.scienceflux>0)
    mags={b:31.4-2.5*np.log10(f[g.band==i].median()) if (g.band==i).any() and f[g.band==i].notna().any() else np.nan for i,b in zip(range(1,7),'grizyu')}
    rows.append(dict(oid=oid,n=len(g),nights=nights,ra=g.ra.median(),dec=g.dec.median(),len=g.dipolelength.median(),rel=g.reliability.median(),
      span=np.ptp(t),mjd=np.median(t),ang=ang,angsd=asd,parasd=parasd,ang2para=np.median(dd),
      bands=''.join(sorted(set('grizyu'[b-1] for b in g.band))),**{'m'+k:v for k,v in mags.items()}))
r=pd.DataFrame(rows)
r.to_csv('data/multi3.csv',index=False)
c=r[(r.angsd<25)]
d=c[(c.parasd>15)&(c.ang2para>20)]
print('multi-night',len(r),'consistent',len(c),'DCR-free',len(d))
import os
# Optional: object lists from earlier rounds, to flag objects already examined. Skipped if absent.
old=set()
for f in ['data/multi_analysis.csv','data/multi2_analysis.csv']:
    if os.path.exists(f): old|=set(pd.read_csv(f,dtype={'oid':str}).oid)
print('of DCR-free, new oids not in rounds 1-2:',(~d.oid.isin(old)).sum())
d.to_csv('data/dcrfree3.csv',index=False)
