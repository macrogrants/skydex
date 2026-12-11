"""Minimal async TAP client for ALeRCE (forces https on redirected job URLs)."""
import requests, time, io, re
BASE='https://tap.alerce.online/tap/async'
def fix(u): return u.replace('http://','https://')
def run(query,maxrec=1000000,wait=3000,poll=10,verbose=True):
    r=requests.post(BASE,data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','MAXREC':maxrec,'QUERY':query},allow_redirects=False,timeout=120)
    job=fix(r.headers['Location'])
    requests.post(job+'/phase',data={'PHASE':'RUN'},allow_redirects=False,timeout=120)
    t=time.time()
    while True:
        ph=requests.get(job+'/phase',timeout=120).text.strip()
        if ph not in ('QUEUED','EXECUTING','PENDING'): break
        if time.time()-t>wait: raise TimeoutError(job)
        time.sleep(poll)
    if verbose: print(ph,round(time.time()-t),'s',job,flush=True)
    if ph!='COMPLETED':
        raise RuntimeError(requests.get(job+'/error',timeout=120).text[:500])
    return requests.get(job+'/results/result',timeout=600).content
if __name__=='__main__':
    import pandas as pd
    c=run("select oid,sid,mjd,ra,dec,band from alerce_tap.detection where mjd between 61228.32 and 61228.36")
    d=pd.read_csv(io.BytesIO(c)); print(len(d)); print(d.head(3)); print(d.sid.value_counts()); print(d.mjd.nunique())
    d.to_pickle('data/tap_test.pkl')
