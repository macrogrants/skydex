import numpy as np,pandas as pd,requests,io,time
from concurrent.futures import ThreadPoolExecutor
t0=time.time(); c=pd.read_parquet('work/c4.parquet'); l=pd.read_parquet('work/lc.parquet')
m=(c.contrast>1.5)&(c.nsso==0); l=l[l.i.isin(c.index[m])]
# holes: same-night visits between first and last detection, same band as a detection, deep enough to have seen the median detected flux, but nothing there
d=l[l.det&(l.rel>.3)].groupby('i').agg(a=('mjd','min'),z=('mjd','max'),med=('flux','median'),lo=('flux','min'))
l=l.join(d,on='i'); hole=(~l.det)&(l.mjd>l.a)&(l.mjd<l.z)&(l.lo>8*l.err)
c['holes']=hole.groupby(l.i).sum().reindex(c.index).fillna(0)
c['neg']=(l.det&(l.flux<0)).groupby(l.i).sum().reindex(c.index).fillna(0)
k=c[m&(c.holes==0)&(c.neg==0)&(c.ndip==0)].copy(); print('contiguous single episode',len(k),'|b|>15',(k.b.abs()>15).sum())
H={'X-DL-AuthToken':'anonymous.0.0.anon_access','X-DL-TimeoutRequest':'110'}
def q(sql):
    for a in range(5):
        try:
            r=requests.get('https://datalab.noirlab.edu/query/query',params=dict(sql=sql,ofmt='csv',async_='False'.replace('_','')),headers=H,timeout=130)
            if r.ok and not r.text.startswith('Error'): return pd.read_csv(io.StringIO(r.text))
            msg=r.text[:200]
        except Exception as ex: msg=str(ex)[:200]
        time.sleep(3*(a+1))
    print('FAIL',msg); return None
def cones(tab,cols,rad):
    J=[]
    for s in range(0,len(k),60):
        p=k.iloc[s:s+60]; J.append(f"select {cols} from {tab} where "+' or '.join(f"q3c_radial_query(ra,dec,{r:.5f},{d:.5f},{rad/3600:.6f})" for r,d in zip(p.ra,p.dec)))
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(q,J))
    print(tab,'failed chunks',sum(r is None for r in R),'of',len(R),f'{time.time()-t0:.0f}s'); return pd.concat([r for r in R if r is not None])
k.to_parquet('work/c5.parquet')
cones('gaia_dr3.gaia_source','ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,pmra,pmdec',12).to_parquet('work/gaia.parquet')
cones('nsc_dr2.object','ra,dec,gmag,rmag,imag,zmag,class_star,ndet,pmra,pmdec',4).to_parquet('work/nsc.parquet')
