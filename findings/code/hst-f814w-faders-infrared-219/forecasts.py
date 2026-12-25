"""Replay forecast summaries and compare the two Hubble time origins. Standard library."""
import csv
from collections import Counter
from pathlib import Path
from statistics import mean

def read(name):
    with Path(__file__).with_name(name+'.csv').open(newline='') as f:
        return list(csv.DictReader(f))

def yes(row,key):
    return row[key]=='True'

def value(row,key):
    return float(row[key])

def count(data,key):
    return sum(yes(r,key) for r in data)

allrows = read('forecasts')
new = {x['site']:x for x in read('recovery-census')}
assert len(allrows)==len(new)==219
assert all(new[r['site']]['HSC']==r['HSC'] and new[r['site']]['selected_faint']==r['faint_date'] for r in allrows)
good = [r for r in allrows if r['faint_check']=='low']
assert len(good)==215 and count(good,'earlier_low')==22
assert sum(int(r['paired_days']) for r in allrows)==3176
assert sum(int(r['paired_days']) for r in good)==3122
opt = [r for r in good if int(r['follow_visits'])>0]
back = {r['site'] for r in opt if r['outcome'].startswith('Above')}
earliest = {s for s,r in new.items() if r['outcome']=='return'}
assert len(opt)==45 and len(back)==27 and len(earliest)==35 and back<earliest
assert len([s for s in earliest-back if new[s]['faint_again']])==7
print('Selected faint date',Counter(r['outcome'] for r in allrows))
print('First low adds',len(earliest-back),'returns to the earlier',len(back))
for prefix,target in [('',[.600,.625,.648,.660,.502]),('broad_',[.606,.603,.644,.660,.502])]:
    models = ['steady','remnant','fallback','constant_low','halflight']
    error = [round(mean(value(r,prefix+k+'_test_MAE') for r in opt),3) for k in models]
    print(prefix or 'primary',dict(zip(models,error)))
    assert error==target

ir = [r for r in good if r['TRAIN_period_days']]
assert (len(ir),count(ir,'cycle_wins_both'),count(ir,'cycle_halves_both'))==(69,29,16)
splits = ['split60_','','split80_']
common = [r for r in ir if all(r[p+'TRAIN_period_days'] for p in splits)]
wins = [r for r in common if all(yes(r,p+'cycle_wins_both') for p in splits)]
periods = [[value(r,p+'TRAIN_period_days') for p in splits] for r in wins]
stable = [x for x in periods if max(x)<=1.1*min(x)]
assert (len(common),len(wins),len(stable))==(53,12,8)
print('Spitzer',len(ir),'eligible, 29 beat both baselines, 16 halve errors')
print('All splits',len(common),'eligible,',len(wins),'pass all,',len(stable),'within 10%')

assert sum(int(r['postIR_post_days'])>0 for r in good)==44
post = [r for r in good if r['postIR_holdout']]
assert len(post)==21 and sum(r in opt for r in post)==10
names = ['star','remnant','fallback','cycle_period_MSE']
averaged = [sum(value(r,'postIR_'+k)<value(r,'postIR_flat') for r in post) for k in names]
wave = sum(all(value(r,'postIR_wave'+c)<value(r,'postIR_flat'+c) for c in '12') for r in post)
both = [count(post,'postIR_'+k+'_wins_both') for k in names[:3]]+[wave]
assert averaged==[6,5,5,13] and both==[3,3,2,10]
assert count(post,'postIR_cycle_cycle_wins_both')==6
print('Post-fade gains over constant, averaged then each band',averaged,both)
print('Wave beats constant AND trend in each band at 6 sites')
