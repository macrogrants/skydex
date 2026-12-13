"""Check DAD DR2 exposure coverage. Requires astro-datalab, anonymous queries.
No private positions or times are sent to the service.
"""
from dl import queryClient as qc
from pathlib import Path
import csv,io
def read(sql):
    s=qc.query(sql=sql,fmt='csv')
    return list(csv.DictReader(io.StringIO(s)))
def verify(rows):
    assert len(rows)==23622 and all(x['mjdobs'] and x['dateobs'] for x in rows)
    assert any('160627_071233' in x['expname'] for x in rows)
    exp=[float(x['mjdobs']) for x in rows]
    data=list(csv.DictReader(Path(__file__).with_name('positions.csv').open()))
    w=[float(r['jd_utc'])-2400000.5 for r in data if r['code']=='W84']
    print('DAD UTC',min(x['dateobs'] for x in rows),max(x['dateobs'] for x in rows))
    print(len(exp),'exposure rows. Minimum gap in days',min(w)-max(exp))
    assert min(w)-max(exp)>164
if __name__=='__main__':
    verify(read('select * from dad_dr2.movexp'))
    for tbl in ('movobs','addobs'):
        query=('select count(*) as n, count(e.mjdobs) as matched, max(e.mjdobs) as last_mjd from dad_dr2.'+tbl+
               ' o left join dad_dr2.movexp e on o.dataset=e.dataset and o.expid=e.expid')
        print(tbl,read(query),flush=True)
    import math
    orphan=read('select o.dataset,o.expid,o.ra_obs,o.dec_obs from dad_dr2.addobs o left join dad_dr2.movexp e on o.dataset=e.dataset and o.expid=e.expid where e.mjdobs is null')
    assert len(orphan)==43207
    def xyz(a,b):
        a,b=map(math.radians,(float(a),float(b)))
        return math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)
    targets=[xyz(p['ra'],p['dec']) for p in csv.DictReader(Path(__file__).with_name('positions.csv').open()) if p['code']=='W84']
    d=min(math.dist(xyz(o['ra_obs'],o['dec_obs']),t) for o in orphan for t in targets)
    print('additional rows with no exposure match',len(orphan),'nearest in degrees',math.degrees(2*math.asin(d/2)))
