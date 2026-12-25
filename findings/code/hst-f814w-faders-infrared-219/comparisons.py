"""Replay three case studies from the Skydex repository, with Python 3.
Pass --full-grid to repeat the M74 dust template search rather than replaying
the saved winners. No image reduction, internet access or packages required.
"""
import csv
import sys
from datetime import date
from math import cos, exp, hypot, log, log10, pi, sin
from pathlib import Path
from statistics import mean, median

here = Path(__file__).resolve().parent
base = here.parent
red = base / 'ngc-6946-hsc-21042694-fade'
nova = base / 'ngc-4395-hsc-23257348-nova'
pair = base / 'm74-1293-infrared-pair'
powers = {'constant':0, 'shallow':2/3, 'steep':5/3}


def rows(directory, table):
    with (directory/(table+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def col(data, field):
    return [float(r[field]) for r in data]


# Five red visits. Score a low at one or both endpoints, then scan a sinusoid.
data = rows(red,'hubble')
times = [date.fromisoformat(r['start_date']).toordinal() for r in data]
y = col(data,'F814W_aperture_uJy')
early = rows(red,'early')[0]
first = float(early['normalized_2001_uJy'])/float(early['matched_2010_uJy'])
last = float(data[-1]['Dec_Mar_matched_uJy'])/float(data[-2]['Dec_Mar_matched_uJy'])
print('NGC 6946 matched red ratios', first, last)
assert len(y)==5 and times[-1]-times[-2]==106
for lows in ([4],[0,4]):
    groups = [[v for i,v in enumerate(y) if (i in lows)==flag] for flag in (False,True)]
    value = sum(sum(((v-mean(g))/.030)**2 for v in g) for g in groups)
    print('Lower visits', lows, 'score', value)


def harmonic(period):
    phase = [2*pi*(t-times[0])/period for t in times]
    c,s = list(map(cos,phase)),list(map(sin,phase))
    cm,sm,ym = sum(c)/5,sum(s)/5,sum(y)/5
    cc = sum((v-cm)**2 for v in c)
    ss = sum((v-sm)**2 for v in s)
    cs = sum((x-cm)*(z-sm) for x,z in zip(c,s))
    cy = sum((x-cm)*(v-ym) for x,v in zip(c,y))
    sy = sum((z-sm)*(v-ym) for z,v in zip(s,y))
    det = cc*ss-cs*cs
    if det<=1.e-14:
        return float('inf'),False
    u,v = (ss*cy-cs*sy)/det,(cc*sy-cs*cy)/det
    b = ym-u*cm-v*sm
    return sum(((f-b-u*x-v*z)/.030)**2 for f,x,z in zip(y,c,s)),b>=hypot(u,v)


fit = [harmonic(1/(1/4000 + j*(1/100-1/4000)/80000)) for j in range(80001)]
mins = sum(ok and loss<min(5,fit[j-1][0],fit[j+1][0])
           for j,(loss,ok) in enumerate(fit) if 0<j<len(fit)-1)
print('Positive wave minima below five', mins)
assert mins==14
for name,p in powers.items():
    scale = 53/(last**(-1/p)-1) if p else 100.
    depth = 0 if p else -log(last)*(1+53/scale)**2
    assert abs(exp(-depth/(1+53/scale)**2)*(1+53/scale)**(-p)-last)<1e-10
    print('NGC 6946',name,'days',scale,'depth',depth)

# Refit Hubble photometry to equal-weight log colors and split the X-ray visits.
bands = ['F275W','F336W','F438W','F555W','F814W']
data = rows(nova,'hubble')
flux = [median(float(r['aperture_uJy'])/(float(r['EE'])-float(r['loss']))
               for r in data if r['filter']==k) for k in bands]
ab = 23.9-2.5*log10(flux[3])-5*log10(4e6/10)
count = len({r['nova'] for r in rows(nova,'m87')})
print('NGC 4395 green absolute AB magnitude',ab,'M87 matches',count)
assert len(data)==15 and count==20 and round(ab,2)==-5.87


def color_model(row):
    template = [float(row[k]) for k in bands+['I1','I2']]
    diff = [log(x/u) for x,u in zip(flux,template)]
    offset = mean(diff)
    return sum((v-offset)**2 for v in diff),int(row['kelvin']),[x*exp(offset) for x in template]


_,temp,model = min(map(color_model,rows(here,'colors4395')))
print('Blackbody K, fluxes in microJy',temp,model)
assert temp==9142
ir = rows(nova,'irac')
for field in ('optical_fit_uJy','north_fit_uJy'):
    values = col(ir,field)
    for i in range(2):
        feb,mar,aug = values[i::2]
        x,z = mar-feb,aug-feb
        ratio = z/x
        print(field,ir[i]['band_um'],'rise',x,'Aug/March excess',ratio,'extra depth',-log(ratio))
        for key in ('shallow','steep'):
            p = powers[key]
            t = 129/(ratio**(-1/p)-1)
            k = (1+129/30)**(-p)
            floor = (z-k*x)/(1-k)
            assert floor>=0 and abs(floor+(x-floor)*k-z)<1e-9
            print(key,'days',t,'floor for 30 days',floor)

xmm = rows(nova,'xmm')


def likelihood(data):
    terms = [(float(r['counts']),float(r['background']),float(r['exposure_ks'])) for r in data]
    lo,hi = 0.,5.
    for _ in range(70):
        amp = (lo+hi)/2
        if sum(t*(n/(b+t*amp)-1) for n,b,t in terms)>0:
            lo = amp
        else:
            hi = amp
    return sum(n*log(b+t*lo)-(b+t*lo) for n,b,t in terms)


gain = 2*(likelihood(xmm[:2])+likelihood(xmm[2:])-likelihood(xmm))
assert round(gain,1)==60.4
print('XMM twice log likelihood gain',gain)


def offsets(band):
    return {(r['registration'],r['subtraction']): complex(float(r['east_arcsec']),float(r['north_arcsec']))
            for r in rows(pair,'webb') if r['filter']==band}


short,long = offsets('F200W'),offsets('F444W')
sep = [abs(v-long[key]) for key,v in short.items()]
print('M74 separations in arcsec',len(sep),min(sep),max(sep))
assert len(sep)==9 and .127<min(sep)<max(sep)<.135
for band in ['5.6','12.8','15.0']:
    measurements = [r for r in rows(pair,'return') if r['band_um']==band and r['flux_uJy']]
    a,b = [col([r for r in measurements if r['date'].startswith(epoch)],'flux_uJy')
           for epoch in ['2023-07','2025-12']]
    assert min(b)>max(a)
    print('M74',band,'ratio',median(b)/median(a))

data = rows(pair,'spitzer')
t,y,e = [col(data,k) for k in ('MJD','relative_uJy','scatter_uJy')]
w = [1/v**2 for v in e]
groups = [[]]
for i,v in enumerate(t):
    if i and v-t[i-1]>75:
        groups.append([])
    groups[-1].append(i)
hold = rows(pair,'holdouts')
tracks = rows(here,'tracks74')
assert len(groups)==len(hold)==16 and len(t)==28
errors = {name:[] for name in ['step','wave',*powers]}


def grid(lo,hi,n):
    return [lo*(hi/lo)**(i/(n-1)) for i in range(n)]


for fold,held in enumerate([[]]+groups,-1):
    train = [j for j in range(len(t)) if j not in held]
    eras = [[i for i in train if (t[i]<55000)==cold] for cold in (False,True)]
    mids = [(t[i]+t[j])/2 for i,j in zip(train,train[1:])]

    def center(xs):
        means = [sum(w[j]*xs[j] for j in era)/sum(w[j] for j in era) for era in eras]
        return [x-means[t[j]<55000] for j,x in enumerate(xs)]

    def dot(a,b):
        return sum(w[j]*a[j]*b[j] for j in train)

    z = center(y)
    total = dot(z,z)

    def regression(signal):
        x = center(signal)
        xx = dot(x,x)
        amp = max(0,dot(z,x))/xx if xx>1e-15 else 0.
        return amp*amp*xx/total,sum(w[j]*(z[j]-amp*x[j])**2 for j in held)

    def wave(period):
        phases = [2*pi*(v-58000)/period for v in t]
        c,s = center(list(map(cos,phases))),center(list(map(sin,phases)))
        cc,ss,cs,cz,sz = dot(c,c),dot(s,s),dot(c,s),dot(c,z),dot(s,z)
        det = cc*ss-cs*cs
        a,b = (ss*cz-cs*sz)/det,(cc*sz-cs*cz)/det
        return (a*cz+b*sz)/total,sum(w[j]*(z[j]-a*c[j]-b*s[j])**2 for j in held),period

    def track(start,scale,tau,p):
        return regression([1 if v<start else exp(-tau/(1+(v-start)/scale)**2)*(1+(v-start)/scale)**(-p) for v in t])

    result = {'step':max((regression([float(v<mid) for v in t]) for mid in mids),key=lambda row:row[0])}
    best = max((wave(period) for period in range(260,2851,2)),key=lambda row:row[0])
    result['wave'] = best[:2]
    if fold>=0:
        assert abs(best[1]-float(hold[fold]['wave_error']))<1.e-4
    else:
        assert best[2]==1454
    for key,p in powers.items():
        r = next(row for row in tracks if row['history']==key and int(row['omitted'])==fold)
        chosen = track(float(r['onset_MJD']),float(r['timescale_days']),float(r['depth']),p)
        assert abs(chosen[0]-float(r['explained']))<1.e-6 and abs(chosen[1]-float(r['error']))<1.e-5
        if '--full-grid' in sys.argv:
            winner = max((track(mid,scale,depth,p) for mid in mids for scale in grid(30,5500,21)
                          for depth in [0]+grid(.05,100,15)),key=lambda row:row[0])
            assert abs(winner[0]-chosen[0])<1.e-6 and abs(winner[1]-chosen[1])<1.e-5
        result[key] = chosen
    for name,(explained,error) in result.items():
        if fold<0:
            print('M74',name,'explained',round(explained,5))
        else:
            errors[name].append(error)
for name,vals in errors.items():
    print('M74',name,'prediction error',round(sum(vals),2),'wave wins',sum(x<y for x,y in zip(errors['wave'],vals)))
assert [round(sum(v),2) for v in errors.values()]==[268.93,56.57,254.09,275.09,278.98]
