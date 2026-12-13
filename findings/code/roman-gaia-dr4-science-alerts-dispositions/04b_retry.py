import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import io,time,requests,pandas as pd,numpy as np,subprocess
W='work/muse_gaiadr4alert'
UA={'User-Agent':'sky-muse_gaiadr4alert/1.0 public-data research read-only'}
K=pd.read_csv(f'{W}/known_dispositions.csv',dtype={'source_id':str})
SIM=['https://simbad.harvard.edu/simbad/sim-tap/sync','https://simbad.cds.unistra.fr/simbad/sim-tap/sync']
def cone_sim(ra,dec):
    q=f"SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {10/3600:.6f})) = 1"
    for ep in SIM:
        for a in range(4):
            try:
                r=requests.post(ep,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,request='doQuery',lang='adql',format='csv',query=q),headers=UA,timeout=120)
                if r.status_code==200 and not r.text.lstrip().startswith('<') and 'QUERY_STATUS' not in r.text[:500]:
                    return pd.read_csv(io.StringIO(r.text)),r.text
            except Exception: pass
            time.sleep(4)
    return None,None
for i,r in K.iterrows():
    if str(r.simbad).startswith('NOT CHECKED'):
        d,txt=cone_sim(float(r.ra),float(r.dec))
        if d is None: print(r['name'],'still failed'); continue
        if len(d)==0: K.loc[i,'simbad']='no match within 10 arcsec'; K.loc[i,'simbad_id']=''; K.loc[i,'simbad_sep']=''
        else:
            sep=np.hypot((d.ra.values-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec.values-r.dec)*3600; j=int(np.argmin(sep))
            K.loc[i,'simbad']=f"{d.main_id.iloc[j]} ({d.otype.iloc[j]})"; K.loc[i,'simbad_id']=d.main_id.iloc[j]; K.loc[i,'simbad_sep']=float(sep[j])
            tag=''.join(ch if ch.isalnum() else '_' for ch in str(r['name'])); open(f'{W}/known/{tag}_simbad_retry.csv','w').write(txt)
        print(r['name'],'->',K.loc[i,'simbad'],K.loc[i,'simbad_sep'])
K.to_csv(f'{W}/known_dispositions.csv',index=False)
