import json,math,csv
d=json.load(open('tic.json'));v=json.load(open('vsx.json'))['VSXObjects']['VSXObject']
sep=lambda a,b,c,e:3600*math.hypot((a-c)*math.cos(math.radians((b+e)/2)),b-e)
out=[]
for r in d:
    if not(r['gaiabp'] and r['gaiarp'] and r['GAIAmag']) or not(11<=r['GAIAmag']<=13.8) or not(-.1<=r['gaiabp']-r['gaiarp']<=.7): continue
    nb=[q for q in d if q['ID']!=r['ID'] and abs(q['dec']-r['dec'])<.012 and sep(r['ra'],r['dec'],q['ra'],q['dec'])<42 and q['Tmag']<r['Tmag']+1]
    vs=[x for x in v if abs(float(x['Declination2000'])-r['dec'])<.003 and sep(r['ra'],r['dec'],float(x['RA2000']),float(x['Declination2000']))<8]
    out.append(dict(tic=r['ID'],ra=r['ra'],dec=r['dec'],T=r['Tmag'],G=r['GAIAmag'],bprp=round(r['gaiabp']-r['gaiarp'],3),gaia=r['GAIA'],teff=r['Teff'],blend=len(nb),vsx=';'.join(f"{x['Name']}|{x.get('VariabilityType')}|{x.get('Period')}" for x in vs)))
w=csv.DictWriter(open('stars.csv','w'),out[0].keys());w.writeheader();w.writerows(out)
iso=[o for o in out if not o['blend']]
print(len(out),'isolated',len(iso),'not in VSX',sum(not o['vsx'] for o in iso),'known DSCT',sum('DSCT' in o['vsx'] for o in iso))
