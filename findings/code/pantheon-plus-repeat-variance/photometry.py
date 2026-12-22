"""Validate event identity with published SNANA photometry, not a SALT refit."""
from core import *
import json,hashlib,re
from itertools import combinations

def entries():
    import csv
    with open(root/'phot_sources.csv') as f:
        lookup={Path(v['path']).name:v for v in csv.DictReader(f)}
    for f in sorted((root/'input/phot').glob('*')):
        v=lookup[f.name]; raw=f.read_bytes()
        assert len(raw)==int(v['size'])
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==v['sha']
        meta={}; rows=[]
        for line in raw.decode(errors='replace').splitlines():
            if ':' not in line: continue
            key,vals=line.split(':',1); key=key.strip()
            if key=='OBS': rows.append(vals.split())
            else:meta[key]=vals.split()
        obs=pd.DataFrame([x[:len(meta['VARLIST'])] for x in rows],columns=meta['VARLIST'])
        obs=obs[['MJD','FLUXCAL','FLUXCALERR']].astype(float)
        sig=obs.FLUXCAL/obs.FLUXCALERR
        times=obs.MJD[(sig>=5)&(obs.FLUXCALERR>0)].values
        ra=float(meta['RA'][0]); dec=float(meta.get('DECL',meta.get('DEC'))[0])
        sep=np.hypot((ra-d.RA)*np.cos(t),dec-d.DEC)*3600
        ids=np.flatnonzero(sep<5)
        matches=ids[[np.any(abs(times-d.PKMJD[i])<15) for i in ids]]
        nearest=sep.argmin()
        row=dict(path=v['path'],git_sha=v['sha'],sha256=hashlib.sha256(raw).hexdigest(),snid=meta['SNID'][0],survey=meta['SURVEY'][0],
            ra=ra,dec=dec,sep_arcsec=sep.min(),N=len(obs),Nheader=int(meta['NOBS'][0]),
            n_good=len(times),n_near=sum(abs(times-d.PKMJD[nearest])<15),first_row=min(matches) if len(matches) else -1,
            first_mjd=times.min() if len(times) else None,last_mjd=times.max() if len(times) else None)
        yield row,times
if __name__=='__main__':
    data=list(entries())
    records=pd.DataFrame([r for r,times in data]);records.to_csv(out/'photometry.csv',index=False)
    print(records[['snid','survey','sep_arcsec','N','Nheader','n_near','first_row']].to_string(index=False))
    print(len(records),records.N.sum(),records.n_near.sum())
    # Ensure cross-survey follow-up uses distinct sampling dates.
    matches=[]
    for j,q in records.groupby('first_row'):
        if j<0:continue
        for a,b in combinations(q.index,2):
            ta,tb=data[a][1],data[b][1]
            dt=np.abs(ta[:,None]-tb[None,:])
            matches.append(dict(first_row=j,a=records.snid[a],b=records.snid[b],survey1=records.survey[a],survey2=records.survey[b],
                separate_a=np.sum(dt.min(axis=1)>.02),separate_b=np.sum(dt.min(axis=0)>.02)))
    pairs=pd.DataFrame(matches)
    pairs.to_csv(out/'photometry_pairs.csv',index=False)
    print('distinct epochs',pairs.query('separate_a>0 and separate_b>0 and survey1!=survey2').first_row.nunique())
