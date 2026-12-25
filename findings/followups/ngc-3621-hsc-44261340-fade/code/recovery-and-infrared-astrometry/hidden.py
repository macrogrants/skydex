"""Check compact model output, without needing the image or atmosphere libraries."""
import csv
from pathlib import Path
from math import log10
from datetime import date


def read(name):
    with Path(__file__).with_name(name + '.csv').open(encoding='utf8') as f:
        return list(csv.DictReader(f))


data = {r['label']:r for r in read('flux')}
for key in ['J','H','F770W','F2100W','optical']:
    r = data[key]
    print(key,'central plus two scales, zero plus two scales',float(r['uJy'])+2*float(r['scale']),2*float(r['scale']))
for case in ['base1K','extra','extra_noK','extra_H_zero','extra_H_zero_noK','extra_mid','extra_3s']:
    limits = [float(r['Lupper']) for r in read('stress') if r['case']==case]
    assert len(limits)==5
    print(case,round(min(limits)),round(max(limits)))
    if case=='extra':
        assert 60000 < max(limits) < 60300 < 64938
    if case=='extra_H_zero':
        assert 64938 < max(limits) < 65200
for case in ['H','H_without_K']:
    minimum = min(float(r['minimum']) for r in read('thresholds') if r['tag']==case)
    assert round(minimum,2)==(2.42 if case=='H' else 1.56)
    print(case,minimum)
print('Alternative early normalization',64938*2.8/3)

obs = [r for r in read('flux') if r['used']=='True']
for r in read('heating'):
    if r['mode']!='fine':
        continue
    score = sum(((float(r[v['label']])-float(v['uJy']))/float(v['scale']))**2 for v in obs)
    assert abs(score-float(r['score'])) < .0002, (score,r['score'])
    print(r['law'],'score',round(score,3))
