"""Offline arithmetic audit of the released data. Standard library only."""
import csv,json,math
from pathlib import Path
from datetime import date
here=Path(__file__).resolve().parent
def table(file):return list(csv.DictReader((here/file).open()))
def rms(values):return (sum(x*x for x in values)/len(values))**.5
def angle(a,b,c,d):
    r=math.radians
    h=math.sin(r(b-d)/2)**2+math.cos(r(b))*math.cos(r(d))*math.sin(r(a-c)/2)**2
    return math.degrees(2*math.asin(h**.5))*3600
def norm(s):return sum(float(k)/60**i for i,k in enumerate(s.split()))
def dist(p):return angle(*(float(p[k]) for k in ('ra','dec','pred_ra_itf','pred_dec_itf')))
allrows=table('positions.csv')
itf=[p for p in allrows if p['code']!='W84']
w=[p for p in allrows if p['code']=='W84']
lines=(here/'itf.mpc').read_text().splitlines()
assert len(lines)==len(set(lines))==len(itf)==32 and len(w)==12
assert len(set((p['code'],p['jd_utc']) for p in allrows))==44
for l,p in zip(lines,itf):
    assert len(l)==80 and l[77:]==p['code'] and l[5:12].strip()==p['label']
    y,m,d=l[15:32].split()
    jd=1721424.5+date(int(y),int(m),1).toordinal()+float(d)-1
    assert abs(jd-float(p['jd_utc']))<1e-8
    assert angle(norm(l[32:44])*15,norm(l[45:56])*(-1 if l[44]=='-' else 1),float(p['ra']),float(p['dec']))<1e-6
t=sorted(set(math.floor(float(p['jd_utc'])+.5) for p in itf))
ns=[1]
for a,b in zip(t,t[1:]):
    if b-a>237:ns.append(0)
    ns[-1]+=1
print('ITF identifiers',len(set(p['label'] for p in itf)),'nights by apparition',ns)
print('ITF in-fit and W84 prediction RMS, arcsec',rms(list(map(dist,itf))),rms(list(map(dist,w))))
assert round(rms(list(map(dist,w))),3)==.212
print('combined span, Julian years',(max(float(p['jd_utc']) for p in allrows)-min(float(p['jd_utc']) for p in allrows))/365.25)
frames=table('frames.csv')
assert {p['EXPNUM'] for p in w}=={p['EXPNUM'] for p in frames}
assert len(frames)==12 and all(int(p['flagged_11x11'])==0 for p in frames)
print('min distance to flagged pixel, px',min(float(p['nearest_flag_px']) for p in frames))
for night in sorted(set(p['UTC'][:10] for p in frames)):
    ids=[p['EXPNUM'] for p in frames if p['UTC'].startswith(night)]
    if len(ids)==2:
        a,b=[p for p in w if p['EXPNUM'] in ids]
        print(night,'seconds, arcsec',86400*(float(b['jd_utc'])-float(a['jd_utc'])),angle(*[float(p[k]) for p in [a,b] for k in ['ra','dec']]))
ctrl=table('controls.csv')
print('control RMS, arcsec',rms([math.hypot(float(p['east']),float(p['north'])) for p in ctrl]))
print('ITF-only osculating elements',json.loads((here/'orbit.json').read_text())['elements_J2000'])

def sky(p,model):
    cols=('pred_ra_itf','pred_dec_itf') if model else ('ra','dec')
    return [float(p[k]) for k in cols]
def motion(a,b):
    A,D,B,F=map(math.radians,a+b)
    east=math.sin(B-A)*math.cos(F)
    north=math.cos(D)*math.sin(F)-math.sin(D)*math.cos(F)*math.cos(B-A)
    return angle(*a,*b),math.degrees(math.atan2(east,north))%360
byid={p['EXPNUM']:p for p in w}
for i,j in [('1251777','1251803'),('992564','993769')]:
    for model in [False,True]:
        sep,pa=motion(sky(byid[i],model),sky(byid[j],model))
        print(i,j,'predicted' if model else 'measured','arcsec, PA east of north (deg)',sep,pa)
        if i=='1251777':
            assert round(sep,2)==(29.87 if model else 29.70) and 225<pa<270
        else:
            assert 23.8<sep/60<24 and 270<pa<315
for k in ['993769','993770']:
    assert dist(byid[k])<.25
    print('May 6 radial offset, arcsec',k,dist(byid[k]))
for p,q in [('992564','992565'),('993769','993770')]:
    a,b=byid[p],byid[q]
    ratio=angle(*sky(a,False),*sky(b,False))/math.hypot(float(a['sigma_eff']),float(b['sigma_eff']))
    print('May shift / combined positional uncertainty',p,q,ratio)
    assert ratio<2
april=[p for p in itf if p['label'] in ['P11eNQ2','P11eTtF']]
gap=1440*(min(float(p['jd_utc']) for p in april if p['label']=='P11eTtF')-max(float(p['jd_utc']) for p in april if p['label']=='P11eNQ2'))
print('Pan-STARRS 1 gap on April 10, minutes',gap)
