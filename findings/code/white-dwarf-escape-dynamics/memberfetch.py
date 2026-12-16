"""Optional public-data rebuild for the exploratory cluster-member check."""
import pandas as pd
import numpy as np
from astropy.table import Table
from pathlib import Path
import io, requests, time, sys
from conservation import load,test
from concurrent.futures import ThreadPoolExecutor
d=Path(sys.argv[1] if len(sys.argv)>1 else 'query')
d.mkdir(parents=True,exist_ok=True)
def one(host):
    p=d/(host+'.tsv')
    if not p.exists() or 'inrj' not in p.read_text():
        for server in ['vizier.cfa.harvard.edu','vizier.cds.unistra.fr']:
            try:
                url='https://'+server+'/viz-bin/asu-tsv'
                reply=requests.get(url,params={'-out.max':'20000','-out':'Name,GaiaDR3,Prob,inrj,RA_ICRS,DE_ICRS,pmRA,pmDE','-source':'J/A+A/686/A42/members','Name':host},timeout=60)
                reply.raise_for_status()
                if 'GaiaDR3' not in reply.text:continue
                p.write_bytes(reply.content)
                time.sleep(.6)
                break
            except Exception as err: print(host,err)
    lines=[r for r in p.read_text().splitlines() if r.strip() and not r.startswith('#')]
    z=pd.read_csv(io.StringIO(chr(10).join(lines[:1]+lines[3:])),sep=chr(9),skipinitialspace=True)
    assert len(z)<20000 and z.Name.str.strip().eq(host).all()
    z['host']=host
    z=z[(z.Prob>=.6)&(z.inrj==1)]
    print(host,len(z),flush=True)
    return z[['host','GaiaDR3','Prob','RA_ICRS','DE_ICRS','pmRA','pmDE']]

def query(members):
    p=d/'members4.csv'
    if not p.exists():
        tab=Table(dict(id=members.GaiaDR3.unique()))
        b=io.BytesIO()
        tab.write(b,format='votable',tabledata_format='binary2')
        fields='source_id ra dec parallax parallax_error tentative_parallax_bias pmra pmdec unreliable_astrometry blended visibility_periods_used ruwe radial_velocity radial_velocity_error rv_assumed_sb2 rv_nb_transits rv_renormalised_gof'.split()
        sql='SELECT '+','.join('g.'+x for x in fields)+' FROM TAP_UPLOAD.list AS u JOIN gaiadr4.gaia_source AS g ON g.source_id=u.id'
        url='https://gea.esac.esa.int/tap-server/tap/sync'
        r=requests.post(url,data=dict(REQUEST='doQuery',LANG='ADQL',QUERY=sql,MAXREC=50000,FORMAT='csv',UPLOAD='list,param:up'),files={'up':('ids.xml',b.getvalue())},timeout=150)
        r.raise_for_status()
        if not r.content.startswith(b'source_id'): raise RuntimeError(r.text[:600])
        p.write_bytes(r.content)
    g=pd.read_csv(p)
    t=members.merge(g,left_on='GaiaDR3',right_on='source_id',validate='many_to_one')
    print('Requested, matched IDs',len(members),len(t))
    t['sep']=np.hypot((t.ra-t.RA_ICRS)*np.cos(np.deg2rad(t.DE_ICRS))*3600-.0015*t.pmRA,(t.dec-t.DE_ICRS)*3600-.0015*t.pmDE)
    t['plx']=t.parallax-t.tentative_parallax_bias
    good=(t.sep<.5)&(t.ruwe<1.3)&(t.visibility_periods_used>=10)&(t.unreliable_astrometry==False)&(t.blended==0)&(t.plx>0)&(t.plx>10*t.parallax_error)
    t['rv']=t.radial_velocity.where(t.radial_velocity_error.between(0,5,inclusive='right')&(t.rv_nb_transits>=5)&(t.rv_assumed_sb2==False)&(t.rv_renormalised_gof.fillna(0)<4))
    return t.loc[good,'host source_id Prob ra dec plx pmra pmdec rv'.split()].sort_values(['host','source_id'])
if __name__=='__main__':
    y=test(load())
    with ThreadPoolExecutor(max_workers=3) as ex:
        t=pd.concat(ex.map(one,y.loc[(y.label==2)&y.joint,'host'].unique()))
    query(t).to_csv(d/'members.csv',index=False)
