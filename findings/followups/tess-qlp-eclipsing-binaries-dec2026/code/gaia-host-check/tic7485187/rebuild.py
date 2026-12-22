"""Optional online extraction of visits.csv from sources.csv, or --cache DIR for local inputs."""
import argparse, csv, hashlib, io, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
sources = {r['file']:r for r in csv.DictReader((root/'sources.csv').open())}
stars = {'A':'5933563191438241408','B':'5933563191438240384',
         'C':'5933562985279808256','D':'5933563191438244096'}

def pull(name,cache):
    rec = sources[name]
    if cache:
        data = (cache/name).read_bytes()
    else:
        import requests
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        with requests.Session() as s:
            s.mount('https://', HTTPAdapter(max_retries=Retry(total=3,backoff_factor=2,
                      status_forcelist=(429,500,502,503,504))))
            r=s.get(rec['url'],timeout=120)
            r.raise_for_status()
            data=r.content
    if name.endswith('.zip'):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            files=[x for x in z.namelist() if x.lower().endswith('.csv')]
            assert len(files)==1
            data=z.read(files[0])
    if hashlib.sha256(data).hexdigest()!=rec['csv_sha256']:
        print('CSV differs from original byte stream. Verify derived visits before use.',name)
    return pd.read_csv(io.BytesIO(data),dtype={'transit_id':str,'source_id':str,
            'gaia_dr4_source_id':str,'gaia_dr4_alt_host':str})

def vec(s):
    return np.fromstring(str(s).strip('()'),sep=',')

def images(r):
    # Bias-corrected window sums only for the common ungated 1-D geometry.
    samples=vec(r.af19_samples)
    na,nc=vec(r.n_samp_al)[1:],vec(r.n_samp_ac)[1:]
    spans=(na*nc).astype(int)
    out=np.full(9,np.nan)
    if r.g_class!=2 or sum(spans)!=len(samples): return out
    lo=0
    for j,w in enumerate(spans):
        if nc[j]==1 and w==(12 if j==0 else 18) and vec(r.gates)[j+1]==0:
            out[j]=samples[lo:lo+w].sum()
        lo+=w
    return out

def rebuild(cache):
    parent=pull('pinned.csv',cache)
    r=parent[parent.tic_id==7485187].iloc[0]
    assert (r.gaia_dr4_source_id,r.gaia_dr4_alt_host)==(stars['A'],stars['B'])
    assert np.allclose([r.period_d,r.epoch_bjd_tdb,r.secondary_phase,r.duration_h_approx,
                       r.period_err_d,r.epoch_err_d],[4.967241,2460815.0513,.5814,4.08,.000027,.0024],rtol=0,atol=1e-9)
    field=pull('7485187.csv',cache).set_index('source_id')
    rows=[]
    for lab,sid in stars.items():
        def table(suffix):
            d=pull(sid+suffix+'.zip',cache)
            assert (d.source_id==sid).all() and d.transit_id.is_unique
            return d.set_index('transit_id')
        e=table('')
        if lab in 'AB':
            c=table('ccd')
            a=table('ast')
            m=table('img')
        for k,t in e.iterrows():
            flags=vec(t.phot_ccd_proc_flags)[1:10].astype(int)
            q=dict(star=lab,source_id=sid,ra=field.at[sid,'ra'],dec=field.at[sid,'dec'],
                   transit=k,tcb=t.g_obs_time,g=t.g_flux,snr=t.g_flux_over_error,n=t.g_n_obs,
                   good=sum((flags & 319)==0),zero=sum(flags==0),reject=sum((flags & 128)>0))
            if lab in 'AB':
                ast=a.loc[k]
                angles=vec(ast.scan_pos_angle)[1:]
                q.update(angle=np.nanmedian(angles) if np.isfinite(angles).any() else np.nan,
                         blended=ast.blended,multi=ast.multipeak,used=ast.used_by_agis_al.count('true'),
                         sm=c.loc[k,'sm_flux'],smflag=int(vec(t.phot_ccd_proc_flags)[0]))
                assert np.array_equal(flags,vec(c.loc[k,'phot_ccd_proc_flags'])[1:10])
                for prefix,vals in [('af',vec(c.loc[k,'af_flux'])),('flag',flags),('image',images(m.loc[k]))]:
                    for j,x in enumerate(vals,1):q[prefix+str(j)]=x
            rows.append(q)
    return pd.DataFrame(rows).sort_values(['star','tcb','transit'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--cache',type=Path)
    p.add_argument('--out',type=Path,default=Path('rebuilt.csv'))
    args=p.parse_args()
    rebuild(args.cache).to_csv(args.out,index=False,float_format='%.16g')
