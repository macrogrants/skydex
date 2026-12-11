import sys,pickle,warnings; sys.path.insert(0,'code')
import numpy as np, pandas as pd, orbfit
from collections import defaultdict
from known import Known
warnings.filterwarnings('ignore')
T=pd.read_pickle('data/tapall_trk.pkl'); b,good=pickle.load(open('data/tapall_links.pkl','rb'))
par={}
def find(x):
    while par.setdefault(x,x)!=x: par[x]=par[par[x]]; x=par[x]
    return x
for g in good:
    a,c,e=g[0]; par[find(c)]=find(a); par[find(e)]=find(a)
G=defaultdict(set)
for g in good: G[find(g[0][0])].update(g[0])
K=Known(); rows=[]
for gid,m in G.items():
    m=sorted(m,key=lambda x:T.t0[x])
    mjd=np.concatenate([[T.t0[x],T.t1[x]] for x in m]); ra=np.concatenate([[T.ra0[x],T.ra1[x]] for x in m]); dec=np.concatenate([[T.dec0[x],T.dec1[x]] for x in m])
    u=np.unique(np.round(mjd,6),return_index=True)[1]; mjd,ra,dec=mjd[u],ra[u],dec[u]
    f=orbfit.fit(mjd,ra,dec,np.array(['X05']*len(mjd)),sig=0.1)
    if f is None: continue
    km=K.match(mjd[0],ra[0],dec[0],tol=0.04,stn='X05'); e=f['el']
    rows.append(dict(nobs=len(mjd),nights=len({T.night[x] for x in m}),arc=mjd.max()-mjd.min(),ra=ra[0],dec=dec[0],rms=f['rms'],r=e['r'],sig_d=f['sig_d'],a=e['a'],e=e['e'],i=e['i'],
        known=km[0][0] if km else '',ksep=km[0][1] if km else np.nan,kH=km[0][3] if km else np.nan,krho=km[0][2] if km else np.nan,oids=sorted({int(T.oid0[x]) for x in m}|{int(T.oid1[x]) for x in m}),t0=mjd[0]))
R=pd.DataFrame(rows); R.to_pickle('data/tapall_objects.pkl')
pd.set_option('display.width',230); pd.set_option('display.max_rows',200)
print(len(R),'objects; known',(R.known!='').sum(),'unknown',(R.known=='').sum())
print(R.drop(columns=['oids','t0']).round(3).sort_values(['known','r']).to_string())
