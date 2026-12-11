"""Full-survey: intra-night slow tracklets -> cross-night links (>=3 nights) -> orbit fits."""
import sys,os,pickle,warnings; sys.path.insert(0,'code')
import numpy as np, pandas as pd, orbfit
from scipy.spatial import cKDTree
from collections import defaultdict
from multiprocessing import Pool
from common import unit
from pairs import find_pairs
warnings.filterwarnings('ignore')
def night_trk(d,D):
    if len(d)<2: return None
    u=unit(d.ra.values,d.dec.values); t=d.mjd.values
    pr=cKDTree(u).query_pairs(np.radians(14/3600),output_type='ndarray')
    if len(pr)==0: return None
    i,j=pr[:,0],pr[:,1]; sw=t[j]<t[i]; i,j=np.where(sw,j,i),np.where(sw,i,j)
    dt=t[j]-t[i]; sep=np.degrees(np.linalg.norm(u[j]-u[i],axis=1))*3600
    m=(dt>0.008)&(sep>=0.25)&(sep<=5.5*24*dt+0.1)
    i,j,dt,sep=i[m],j[m],dt[m],sep[m]
    T=pd.DataFrame(dict(t0=t[i]-37/86400.,t1=t[j]-37/86400.,ra0=d.ra.values[i],dec0=d.dec.values[i],ra1=d.ra.values[j],dec1=d.dec.values[j],dt=dt,rate=sep/(dt*24),oid0=d.oid.values[i],oid1=d.oid.values[j],night=D))
    T=T.sort_values('dt',ascending=False).drop_duplicates(['oid0','t0']).drop_duplicates(['oid1','t1'])
    return T
CONTROL=os.environ.get('CONTROL')=='1'
TRK='data/tapall_trk_control.pkl' if CONTROL else 'data/tapall_trk.pkl'
T=pd.read_pickle(TRK) if os.path.exists(TRK) else None
def work(args):
    k,r0=args
    mjd=np.concatenate([[T.t0[x],T.t1[x]] for x in k]); ra=np.concatenate([[T.ra0[x],T.ra1[x]] for x in k]); dec=np.concatenate([[T.dec0[x],T.dec1[x]] for x in k])
    try: f=orbfit.fit(mjd,ra,dec,np.array(['X05']*len(mjd)),sig=0.1,dgrid=[r0])
    except Exception: return None
    if f is None or f['rms']>0.2 or f['el']['r']<15: return None
    return (k,f['rms'],f['el'],f['sig_d'],f['X'],f['V'],f['tref'])
if __name__=='__main__':
    from tap_data import load
    d=load(); print('detections',len(d),'nights',d.night.nunique(),flush=True)
    T=pd.concat([x for x in (night_trk(g,D) for D,g in d.groupby('night')) if x is not None],ignore_index=True)
    if CONTROL:  # control: reverse each tracklet's intra-night motion (swap end positions, keep times)
        T[['ra0','ra1']]=T[['ra1','ra0']].values; T[['dec0','dec1']]=T[['dec1','dec0']].values
    T.to_pickle(TRK); print('tracklets',len(T),flush=True); print(T.groupby('night').size().sort_values().tail(15))
    b=find_pairs(T,22*1.02**np.arange(0,230),tmax=45.,tmin=0.5,sig_as=0.12,verbose=False)
    print('pairs',len(b),flush=True)
    adj=defaultdict(set); rr={}
    for (a,c),(sc,r) in b.items(): adj[a].add(c);adj[c].add(a);rr[(min(a,c),max(a,c))]=r
    night=T.night.values; tri=set()
    for a in adj:
        for c in adj[a]:
            if c<=a: continue
            for e in adj[a]&adj[c]:
                if e>c and len({night[a],night[c],night[e]})==3: tri.add((a,c,e))
    tri=sorted(tri); print('triangles',len(tri),flush=True)
    jobs=[(k,float(np.median([rr[(k[0],k[1])],rr[(k[0],k[2])],rr[(k[1],k[2])]]))) for k in tri]
    with Pool(7) as p: good=[x for x in p.imap_unordered(work,jobs,chunksize=20) if x]
    print('good triples',len(good),flush=True)
    pickle.dump((b,good),open('data/tapall_links_control.pkl' if CONTROL else 'data/tapall_links.pkl','wb'))
