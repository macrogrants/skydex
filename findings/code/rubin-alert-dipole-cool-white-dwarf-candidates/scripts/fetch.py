import pandas as pd, numpy as np, subprocess, os, time
from concurrent.futures import ThreadPoolExecutor
import os
W=os.environ.get('WD_WORK','work')  # working directory: candidates-v3.csv, raw/, models/ and outputs
c=pd.read_csv(W+'/candidates-v3.csv',dtype={'oid':str})
T=[(r.id,r.ra,r.dec) for r in c.itertuples()]+[('C',9.48687,-44.35515),('D',241.56070,-12.73664)]
R=W+'/raw/'
def tap(url,key,q,out,tries=5):
    if os.path.exists(out): return 'c'
    p=subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)),'tap.sh'),url,key,q,out,str(tries)],capture_output=True,text=True); return p.stdout.strip()[:150] or 'ok'
def curl(url,out):
    if os.path.exists(out): return 'c'
    for k in range(4):
        p=subprocess.run(['curl','-s','-m','180','-o',out+'.tmp',url])
        if p.returncode==0 and os.path.exists(out+'.tmp') and os.path.getsize(out+'.tmp')>0:
            os.rename(out+'.tmp',out); return 'ok'
        time.sleep(5+5*k)
    return 'FAIL'
G='https://gea.esac.esa.int/tap-server/tap/sync'; I='https://irsa.ipac.caltech.edu/TAP/sync'; N='https://datalab.noirlab.edu/tap/sync'
def job(t):
    k,ra,dec=t; cd=np.cos(np.radians(dec)); log=[]
    r20=20/3600; r12=12/3600
    log.append(tap(G,'FORMAT',f"SELECT * FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},{r20}))",R+f'{k}_g3.csv'))
    log.append(tap(G,'FORMAT',f"SELECT * FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},{r20}))",R+f'{k}_g4.csv'))
    log.append(tap(G,'FORMAT',f"SELECT * FROM gaiadr4.all_source_astrometry WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},{r20}))",R+f'{k}_g4asa.csv'))
    log.append(tap(I,'FORMAT',f"SELECT source_name,ra,dec,sigra,sigdec,w1mpro,w1sigmpro,w2mpro,w2sigmpro,pmra,pmdec,sigpmra,sigpmdec,meanobsmjd,w1snr,w2snr FROM catwise_2020 WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{r20}))=1",R+f'{k}_cw.csv'))
    log.append(tap(N,'FORMAT',f"SELECT * FROM nsc_dr2.object WHERE dec BETWEEN {dec-r20} AND {dec+r20} AND ra BETWEEN {ra-r20/cd} AND {ra+r20/cd}",R+f'{k}_nsco.csv',8))
    log.append(tap(N,'FORMAT',f"SELECT * FROM nsc_dr2.meas WHERE dec BETWEEN {dec-r12} AND {dec+r12} AND ra BETWEEN {ra-r12/cd} AND {ra+r12/cd}",R+f'{k}_nscm.csv',8))
    if dec>-31: log.append(curl(f"https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?ra={ra}&dec={dec}&radius={12/3600}&pagesize=10000",R+f'{k}_ps1det.csv'))
    if dec>-31: log.append(curl(f"https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv?ra={ra}&dec={dec}&radius={15/3600}",R+f'{k}_ps1mean.csv'))
    print(k,log,flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(job,T))
