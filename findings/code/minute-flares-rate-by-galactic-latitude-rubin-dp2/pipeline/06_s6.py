import numpy as np,pandas as pd,requests,io,time
from concurrent.futures import ThreadPoolExecutor
t0=time.time(); k=pd.read_parquet('work/c5.parquet')
H={'X-DL-AuthToken':'anonymous.0.0.anon_access','X-DL-TimeoutRequest':'60'}
def q(sql):
    for a in range(4):
        try:
            r=requests.get('https://datalab.noirlab.edu/query/query',params={'sql':sql,'ofmt':'csv','async':'False'},headers=H,timeout=60)
            if r.ok and r.text.startswith('ra'): return pd.read_csv(io.StringIO(r.text))
            msg=r.text[:200]
        except Exception as ex: msg=str(ex)[:200]
        time.sleep(2*(a+1))
    print('FAIL',msg,flush=True)
def cones(tab,cols,rad,out,kk=k):
    J=[f"select {cols} from {tab} where "+' or '.join(f"q3c_radial_query(ra,dec,{r:.5f},{d:.5f},{rad/3600:.6f})" for r,d in zip(kk.ra[s:s+60],kk.dec[s:s+60])) for s in range(0,len(kk),60)]
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(q,J))
    print(tab,'failed',sum(r is None for r in R),'of',len(R),f'{time.time()-t0:.0f}s',flush=True); pd.concat([r for r in R if r is not None]).to_parquet(out)
if __name__=='__main__':
    cones('gaia_dr3.gaia_source','ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,pmra,pmdec',12,'gaia.parquet')
    cones('nsc_dr2.object','ra,dec,gmag,rmag,imag,zmag,class_star,ndet,pmra,pmdec',4,'nsc.parquet')
