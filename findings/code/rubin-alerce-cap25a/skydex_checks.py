"""MPChecker and SkyBoT lookups at each object's first-detection epoch (observer X05), plus a known-object control."""
import re,json,math,requests,pandas as pd
from astropy.time import Time
from astropy.coordinates import Angle
import astropy.units as u
o=json.load(open('submission/skydex/findings/code/rubin-alerce-cap25a/orbits.json'))
T={n:(e['first_ra'],e['first_dec'],e['first_mjd_utc']) for n,e in o.items()}
k=pd.read_pickle('data/tapall_objects.pkl'); k=k[k.known=='2025 MW348'].iloc[0]; T['control 2025 MW348']=(k.ra,k.dec,k.t0)
for n,(ra,dec,mjd) in T.items():
    r=requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',params={'-ep':f'{mjd+2400000.5:.5f}','-ra':f'{ra:.6f}','-dec':f'{dec:.6f}','-rd':0.25,'-mime':'text','-output':'basic','-loc':'X05'},timeout=60)
    rows=sorted((float(l.split('|')[7]),l.split('|')[1].strip(),l.split('|')[4].strip()) for l in r.text.splitlines() if '|' in l and not l.startswith('#'))
    print(n,'SkyBoT:',len(rows),'objects; nearest',rows[:2])
    t=Time(mjd,format='mjd')
    data={'year':t.ymdhms.year,'month':f'{t.ymdhms.month:02d}','day':f'{t.ymdhms.day+mjd%1:.5f}','which':'pos','ra':Angle(ra,u.deg).to_string(unit=u.hour,sep=' ',precision=2,pad=True),'decl':Angle(dec,u.deg).to_string(unit=u.deg,sep=' ',precision=1,pad=True,alwayssign=True),'TextArea':'','radius':'15','limit':'26.0','oc':'X05','sort':'d','mot':'h','tmot':'s','pdes':'u','needed':'f','ps':'n','type':'p'}
    txt=re.sub(r'<[^>]+>','',requests.post('https://www.minorplanetcenter.net/cgi-bin/mpcheck.cgi',data=data,timeout=180,headers={'User-Agent':'Mozilla/5.0'}).text)
    rows=[]
    for l in txt.splitlines():
        m=re.match(r'^(.{24})\s+(\d\d \d\d \d\d\.\d) ([+-]\d\d \d\d \d\d)\s+([\d.]+)\s+([\d.]+)([EW])\s+([\d.]+)([NS])\s+(\d+)([+-])\s+(\d+)([+-])',l)
        if m: rows.append((round(math.hypot(float(m.group(5)),float(m.group(7))),1),m.group(1).strip(),int(m.group(9)),int(m.group(11))))
    print(n,'MPChecker:',len(rows),'objects within 15 arcmin; nearest (arcmin, name, motion RA, Dec arcsec/h)',sorted(rows)[:2],'| checked',re.search(r'Number of objects checked = (\d+)',txt).group(1))
