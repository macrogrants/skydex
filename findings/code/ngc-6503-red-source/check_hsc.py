"""Read public source catalogs only. No images. python3 check_hsc.py --online"""
import csv, io, statistics, sys, math, hashlib, urllib.request as url, urllib.parse as parse, json, pathlib, datetime
root=pathlib.Path(__file__).resolve().parent
a,d = 267.33306410,70.15238187
query="""SELECT TOP 2000 matchid,matchra,matchdec,sourcera,sourcedec,catid,det,flags,magaper2,magauto,ci,startmjd,detector,filter,imagename
FROM hsc4.detailed_catalog WHERE 1=CONTAINS(POINT('ICRS',matchra,matchdec),CIRCLE('ICRS',267.33306410,70.15238187,0.00055555556))"""
hsc4="https://mast.stsci.edu/vo-tap/api/v0.1/mast_catalogs/sync?"+parse.urlencode(dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=query,MAXREC=2000))
hsc3="https://catalogs.mast.stsci.edu/api/v0.1/hsc/v3/detailed.csv?ra=267.33306410&dec=70.15238187&radius=0.00055555556&pagesize=2000"
def offset(r):
    return 3600*math.hypot((float(r['matchra'])-a)*math.cos(math.radians(d)),float(r['matchdec'])-d)
for key,link in [('hsc4',hsc4),('hsc3',hsc3)]:
    p=root/(key+'.csv')
    if '--online' in sys.argv:
        with url.urlopen(link,timeout=30) as r:
            b=r.read(1000000)
        assert b'matchid' in b[:300].lower() and len(b)<1000000,b[:200]
        p.write_bytes(b)
        p.with_suffix('.json').write_text(json.dumps(dict(source=link,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256=hashlib.sha256(b).hexdigest()),indent=2)+'\n')
    b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==json.loads(p.with_suffix('.json').read_text())['sha256']
    rows=[{k.lower():v for k,v in r.items()} for r in csv.DictReader(io.StringIO(b.decode('utf-8-sig')))]
    print(key,len(rows),'rows',len(set(r['matchid'] for r in rows)),'matches')
    for r in sorted(rows,key=offset):
        if offset(r)<0.50: print(r['matchid'],round(offset(r),5),r['imagename'],r['det'],r['flags'],r['magaper2'])
    mid={'hsc4':'80305817','hsc3':'97691893'}[key]
    obs=sorted([r for r in rows if r['matchid']==mid and r['filter']=='F814W' and r['det']=='Y'],key=lambda r:float(r['startmjd']))
    assert len(obs)==(3 if key=='hsc4' else 2)
    for col in ('magaper2','magauto'):
        print(key,col,[round(10**(-0.4*(float(r[col])-float(obs[0][col]))),5) for r in obs])
