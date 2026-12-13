"""Recompute the positional screen using Python 3.10+ standard library.
python compare.py
python compare.py --extract outriggers1.csv tns_public_frbs.csv.zip
The latter rebuilds both small tables from the exact archived source files.
Use a separate directory for new data and revise the analysis for other epochs.
"""
import csv, hashlib, io, sys, zipfile
from pathlib import Path
from datetime import datetime
from math import sin, cos, asin, radians, degrees, sqrt, hypot
here = Path(__file__).resolve().parent
A, B = 'FRB20231110A', 'FRB20240203C'
keys = 'name ra dec dm id date team mode ra_err dec_err dm_err rep'.split()
digests = ['4b068b53b1223b93a74790814d0e66fbc4ef1f76e2a1d7660ea8b0a1ef25fe1a', 'deb6d7b94cab58d5dbc896d13609c58da4e3f95ca4f0691c72220910e114720b']
def write(name,fields,rows):
    with (here/name).open('w',newline='',encoding='utf8') as file:
        w=csv.DictWriter(file,fields,extrasaction='ignore',lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def extract(out,tns):
    for p,sha in zip([out,tns],digests):
        if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=sha:
            raise ValueError('Different input snapshot. Use included tables to reproduce.')
    with zipfile.ZipFile(tns) as z:
        f=io.StringIO(z.read(z.namelist()[0]).decode('utf-8-sig'))
        next(f)
        records=list(csv.DictReader(f))
    byname={}
    for x in records:
        byname.setdefault(x['name'],x)
    with open(out,encoding='utf-8-sig') as f:
        k=list(csv.DictReader(f))
    cols='tns_name event_id ra dec dm a_err b_err theta host_ra host_dec second_ra second_dec host_p_ox second_p_ox'.split()
    for x in k:
        x['date']=byname.get(x['tns_name'],{}).get('discovery_date','')
    write('kko.csv',cols+['date'],k)
    rows=[]
    for name,x in byname.items():
        if x['reporting_group'] in ('CHIMEFRB','') or not (x['ra'] and x['dec'] and x['dm']):
            continue
        rows.append(dict(x,id=x['objid'],date=x['discovery_date'],team=x['reporting_group'],
                         mode=x['instrument'],rep=x['repeater_of']))
    write('comparison.csv',keys,rows)
if len(sys.argv)>1:
    if len(sys.argv)!=4 or sys.argv[1]!='--extract':
        sys.exit(__doc__)
    extract(*sys.argv[2:])
def read(name):
    with (here/name).open(encoding='utf8') as file:
        return list(csv.DictReader(file))
k=read('kko.csv')
other=read('comparison.csv')
craft=[x for x in other if x['team']=='CRAFT' and x['mode'] in ('Coherent','Incoherent')]
def sep(a,b,shift=0):
    d,e=map(radians,[float(a['dec']),float(b['dec'])])
    r=radians(float(a['ra'])-float(b['ra'])-shift)
    h=sin((d-e)/2)**2+cos(d)*cos(e)*sin(r/2)**2
    return 7200*degrees(asin(sqrt(min(1,h))))
def scan(label,rows):
    ranked=sorted((sep(a,b),a['tns_name'],b['name'],abs(float(a['dm'])-float(b['dm'])))
                  for a in k for b in rows if a['tns_name']!=b['name'])
    print(label,len(k),len(rows),len(ranked),'comparisons')
    for r in [15,60,300]:
        print('within',r,'arcsec:',sum(x[0]<=r for x in ranked))
    for s,a,b,dm in ranked[:3]:
        print(a,b,'%.4f arcsec, |dDM| %.3f'%(s,dm))
    return ranked
r=scan('CRAFT',craft)
scan('Wider named reporting groups',other)
scan('One CRAFT event per nonempty repeater label or name',
     list({x['rep'].removeprefix('FRB') or x['name'][3:]:x for x in reversed(craft)}.values()))
# Negative controls preserve clustering within each catalog. These rotations
# omit real time/sky selection and cannot give a calibrated false-alarm rate.
for radius in [15,60,300]:
    possible=[(a,b) for a in k for b in craft if abs(float(a['dec'])-float(b['dec']))*3600<=radius]
    hits=sum(any(sep(a,b,i/10)<=radius for a,b in possible) for i in range(1,3600))
    print('RA shifts with a hit within',radius,'arcsec:',hits,'of 3599')
print('DM differences <= 5.95 (all separations):',sum(x[3]<=5.95+1e-9 for x in r))
a=next(x for x in k if x['tns_name']==A)
b=next(x for x in craft if x['name']==B)
print('Days between TNS discovery timestamps:',(datetime.fromisoformat(b['date'])-datetime.fromisoformat(a['date'])).total_seconds()/86400)
for host in ('host','second'):
    g={key:a[host+'_'+key] for key in ('ra','dec')}
    print(host,'to ASKAP in arcsec:',sep(g,b))
# Local east,north plane. Both position angles measured east of north.
e=(float(b['ra'])-float(a['ra']))*3600*cos(radians(float(a['dec'])))
n=(float(b['dec'])-float(a['dec']))*3600
t=radians(float(a['theta']))
u,v=e*sin(t)+n*cos(t),e*cos(t)-n*sin(t)
p,q=float(a['a_err'])*60,float(a['b_err'])*60
print('KKO major/minor offsets and axes (arcsec):',u,v,p,q)
print('KKO normalized radius:',hypot(u/p,v/q))
# Gordon et al. Table B1, FRB axes 0.60 and 0.47 arcsec at PA=0,
# not the optical tie-adjusted uncertainty.
for scale in [0.5,1,2]:
    xx=(scale*p*sin(t))**2+(scale*q*cos(t))**2+.47**2
    yy=(scale*p*cos(t))**2+(scale*q*sin(t))**2+.60**2
    xy=scale**2*(p*p-q*q)*sin(t)*cos(t)
    print('KKO scale',scale,'joint radius',sqrt((e*e*yy+n*n*xx-2*e*n*xy)/(xx*yy-xy*xy)))
dm=abs(float(a['dm'])-float(b['dm']))
# TNS 179357 reports 887.5 MHz and 288 MHz bandwidth, sampling 13.8 ms.
delay=4.148808*dm*(.7435**-2-1.0315**-2)
print('Nominal residual sweep in ms and samples:',delay,delay/13.8)
