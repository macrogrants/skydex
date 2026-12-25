"""Check compact model output, without needing the image or atmosphere libraries."""
import csv
from pathlib import Path
from math import log10
from datetime import date


def read(name):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf8') as f:
        return list(csv.DictReader(f))


stars = read('periodic')
assert len(stars) == 417
for c in read('cases'):
    lum, mag = [], []
    for band, tag in [('3.6', '36'), ('4.5', '45')]:
        delta = float(c['delta'+tag])
        absolute = 4*3.14159265359*(3.5e6*3.08567758e16)**2*delta*1e-32*299792458/(float(band)*1e-6)/3.828e26
        amplitude = 2.5*log10(1 + delta/float(c['late'+tag]))
        assert abs(absolute - float(c['nuLnu'+tag])) < .04
        assert abs(amplitude - float(c['mag'+tag])) < .00001
        lum.append({i for i,s in enumerate(stars) if float(s['dL'+band]) >= absolute})
        mag.append({i for i,s in enumerate(stars) if float(s['Amp'+band]) >= amplitude})
    counts = [len(set.intersection(*sets)) for sets in (lum,mag,lum+mag)]
    assert counts == [int(c[k]) for k in ('large_delta','large_amp','both')]
    if c['case']=='nominal':
        half = [s for s in stars if all(float(s['dL'+b]) >= .5*float(c['nuLnu'+t]) and float(s['Amp'+b]) >= float(c['mag'+t]) for b,t in [('3.6','36'),('4.5','45')])]
        assert len(half)==2
    print(c['case'], 'SPIRITS absolute, magnitude, joint', *counts)

days = (date(2010,6,4) - date(2009,10,27)).days - 1  # last possible instant in October visit
echo = max(float(r['K']) for r in read('echo') if float(r['days']) >= days and int(r['L']) == 200000)
assert days == 219 and .033 < echo < .034
print('Minimum AU, maximum echo in microJy', days*86400*299792458/2/149597870700, echo)
grid = {r['test']:float(r['interval_upper']) for r in read('constant') if r['Tstar']=='3100' and r['p']=='2.2'}
star = next(r for r in read('constant_check') if r['Tstar']=='3100' and r['p']=='2.2')
other = 56802*.187 + 79.44*38.225 + 167.85*49.178
limit = (other + 883.21*26.721)/float(star['cost'])
need = (100000*float(star['cost'])-other)/883.21
assert abs(limit-float(star['nominal'])) < 2 and abs(need-float(star['I1_needed_for_100k'])) < .002
assert 64000 < grid['nights'] < 64100 < grid['I1_40'] < 80000 < 100000 < grid['both60'] < grid['cold60']
print('Four-filter limit in Suns, required 3.6 microJy', limit,need)

grains = [r for r in read('grains') if r['tag'] in ('Graphite','PAHion')]
assert len(grains)==2
for train, test in [(('F770W','F2100W'),('F1000W','F1130W')), (('F1000W','F1130W'),('F770W','F2100W'))]:
    def pair(k):
        return [float(g[k])/float(g['fraction']) for g in grains]
    obs = {r['label']:float(r['uJy']) for r in read('flux')}
    a,b = pair(train[0])
    c,d = pair(train[1])
    det = a*d-b*c
    x,y = (obs[train[0]]*d-obs[train[1]]*b)/det,(obs[train[1]]*a-obs[train[0]]*c)/det
    pred = [round(x*u+y*v,2) for u,v in map(pair,test)]
    assert x>0 and y>0 and pred in ([23.89,29.11],[41.78,35.67])
    print('Static spectrum from',train,'predicts',test,pred)

obs = [r for r in read('flux') if r['used']=='True']
for r in read('heating'):
    if r['mode']!='fine':
        continue
    score = sum(((float(r[v['label']])-float(v['uJy']))/float(v['scale']))**2 for v in obs)
    assert abs(score-float(r['score'])) < .0002, (score,r['score'])
    print(r['law'],'score',round(score,3))
