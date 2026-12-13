"""IRSA TAP helpers with hard timeouts (sync for small queries, async for big ones)."""
import io, time, requests, pandas as pd
TAP = 'https://irsa.ipac.caltech.edu/TAP'
MER = 'euclid_dr1_mer_catalogue_wide_survey'
S = requests.Session()

def sync(q, timeout=120, fmt='csv'):
    r = S.post(f'{TAP}/sync', data=dict(QUERY=q, LANG='ADQL', FORMAT=fmt), timeout=timeout)
    r.raise_for_status()
    if r.text.lstrip().startswith('<?xml') and 'ERROR' in r.text:
        raise RuntimeError(r.text[:800])
    return pd.read_csv(io.StringIO(r.text))

def async_q(q, max_wait=3600, poll=15, fmt='csv'):
    r = S.post(f'{TAP}/async', data=dict(QUERY=q, LANG='ADQL', FORMAT=fmt, PHASE='RUN'), timeout=60, allow_redirects=False)
    job = r.headers.get('Location') or r.url
    t0 = time.time()
    while True:
        ph = S.get(f'{job}/phase', timeout=30).text.strip()
        if ph == 'COMPLETED': break
        if ph in ('ERROR', 'ABORTED'):
            raise RuntimeError(f'{ph}: ' + S.get(f'{job}/error', timeout=30).text[:800])
        if time.time()-t0 > max_wait:
            S.post(f'{job}/phase', data=dict(PHASE='ABORT'), timeout=30)
            raise TimeoutError(job)
        time.sleep(poll)
    res = S.get(f'{job}/results/result', timeout=600)
    return pd.read_csv(io.StringIO(res.text))
