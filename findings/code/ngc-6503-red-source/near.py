"""Reproducible catalog cones at J174919.935+700908.57. Python 3, standard library."""
import csv, io, gzip, json, pathlib, sys, hashlib, urllib.request as url, urllib.parse as parse, math, datetime, time, re
root=pathlib.Path(__file__).resolve().parent
a,d=267.33306410,70.15238187
def tap(host,query):
    return host+'?'+parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=query))
tables={'hcv':'J/A+A/630/A92','spirits':'J/ApJ/877/110/table3','vsx':'B/vsx','gcvs':'B/gcvs','gaia3':'I/355/gaiadr3'}
links={'gaia4':tap('https://gea.esac.esa.int/tap-server/tap/sync',"SELECT TOP 100 source_id,ra,dec,ref_epoch,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',267.33306410,70.15238187,0.0041666667))"),'simbad':tap('https://simbad.cfa.harvard.edu/simbad/sim-tap/sync',"SELECT TOP 100 main_id,ra,dec,otype FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',267.33306410,70.15238187,0.006))")}
for k,t in tables.items():
    links[k]='https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?'+parse.urlencode({'-source':t,'-c':f'{a} {d}','-c.rs':15,'-out.max':100,'-out.add':'_r,_RAJ2000,_DEJ2000'})
for k,link in links.items():
    try:
        p=root/(k+('.tsv' if k in tables else '.csv'))
        if '--online' in sys.argv and not p.exists():
            time.sleep(0.8)
            with url.urlopen(link,timeout=25) as r:
                b=r.read(512000)
            assert len(b)<512000 and b'<html' not in b.lower() and (k not in tables or b'#Table' in b),b[:150]
            p.write_bytes(b)
            p.with_suffix('.json').write_text(json.dumps(dict(source=link,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256=hashlib.sha256(b).hexdigest()),indent=2)+'\n')
        b=p.read_bytes()
        assert hashlib.sha256(b).hexdigest()==json.loads(p.with_suffix('.json').read_text())['sha256']
        s=b.decode('utf-8-sig')
        if k in tables:
            rows=[float(r.split('\t')[0]) for r in s.splitlines() if re.match(r'^\s*[0-9.]+\t',r)]
            print(k,[x for x in s.split('\n') if x.startswith('#Table')],len(rows),min(rows,default=None),flush=True)
        else:
            rows=[3600*math.hypot((float(r['ra'])-a)*math.cos(math.radians(d)),float(r['dec'])-d) for r in csv.DictReader(io.StringIO(s))]
            print(k,len(rows),min(rows,default=None),flush=True)
    except Exception as e:
        print(k,'unavailable',str(e)[:100],flush=True)
