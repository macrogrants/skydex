"""Prospective scoring rule for HIP 90717. One row per observing night.
python hip13_score.py observed.csv --dir .
CSV header: utc,night,instrument,broad,narrow,sigma_split,accepted
Use mean exposure mid-time as UTC YYYY-MM-DDTHH:MM:SSZ; night is a unique
local observing-night label. Use only one stable instrumental setup at a time.
Velocities and the estimated uncertainty of their difference are in km/s.
Use barycentric velocities with positive for recession, broad and narrow
templates identified by line width before comparing predictions. Report
ambiguous nights explicitly as accepted=0. Do not assign zero separation.
"""
from pathlib import Path
from datetime import datetime
import argparse
import csv
import numpy as np
from hip13_forecast import EPOCH, separation, slots

def load_nights(path):
    with path.open('r',encoding='utf-8-sig',newline='') as stream:
        lines=list(csv.DictReader(stream))
    if any(r['accepted'] not in ('0','1') for r in lines):
        raise ValueError('Specify accepted=0 or 1 for every row')
    records=[r for r in lines if r['accepted']=='1']
    if not records: raise ValueError('No unambiguous nightly pairs')
    if len(set(r['instrument'] for r in records))!=1 or not records[0]['instrument'].strip():
        raise ValueError('Score one instrument at a time')
    if len({r['night'] for r in records})!=len(records) or any(not r['night'].strip() for r in records):
        raise ValueError('Provide exactly one average per observing night')
    t=np.array([(datetime.strptime(r['utc'],'%Y-%m-%dT%H:%M:%SZ')-EPOCH).total_seconds()/86400 for r in records])
    b,n,s=np.array([[float(r[k]) for k in ('broad','narrow','sigma_split')] for r in records]).T
    if not np.all(np.isfinite([b,n,s])) or np.any(s<=0):
        raise ValueError('Values must be finite with positive uncertainties')
    return t,b,n,s,len(lines)-len(records)

def evaluate(t,b,n,s,models):
    D=b-n
    ix=slots(t)
    main,late=ix['May'],ix['October']
    test=main|late
    if min(main.sum(),late.sum())<3:
        raise ValueError('Inconclusive primary test: need three usable nights each in May and October')
    def contrast(x):
        return x[late].mean()-x[main].mean()
    def variance(x,a):
        return max(np.var(x[a],ddof=1),np.mean(s[a]**2))/a.sum()
    # Conservative within-night/observed scatter proxy, not a population test.
    err=np.sqrt(variance(D,main)+variance(D,late))
    c=contrast(D)
    good=np.abs(c)>3*err and contrast(b)>0 and contrast(n)<0 and c>0
    metrics=dict(n_May=int(main.sum()),n_October=int(late.sum()),contrast_kms=c,
                 scatter_proxy_kms=err,broad_change=contrast(b),narrow_change=contrast(n),
                 direction_screen=bool(good),within_fixed_windows=int(test.sum()))
    ix.pop('November')
    # Centre once to remove a fixed template zero-point difference. Each window
    # has the same total weight, each accepted night within it the same share.
    windows=[v for v in ix.values() if v.any()]
    metrics['windows']=len(windows)
    metrics['intermediate_coverage']=len(windows)>=4
    def score(y):
        residual=D-y
        offset=np.mean([residual[v].mean() for v in windows])
        loss=np.mean([np.mean((residual[v]-offset)**2) for v in windows])
        return dict(predicted_change=contrast(y),contrast_error=c-contrast(y),
                    constant_offset=offset,centered_rmse=np.sqrt(loss))
    runs={'constant':score(np.zeros_like(t))}
    for model in models:
        runs[model['model']]=score(separation(model,t))
    return metrics,runs

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('observed',type=Path)
    parser.add_argument('--dir',type=Path,default=Path(__file__).parent)
    args=parser.parse_args()
    t,b,n,s,rejected=load_nights(args.observed)
    with (args.dir/'clocks.csv').open() as fp:
        models=[{k:(v if k=='model' else float(v)) for k,v in row.items()} for row in csv.DictReader(fp)]
    metrics,runs=evaluate(t,b,n,s,models)
    print('Excluded nights:',rejected)
    for k,v in metrics.items():print(k,v)
    for model,scores in runs.items():
        print(model, {k:round(float(v),3) for k,v in scores.items()})
    if not metrics['intermediate_coverage']:
        print('Insufficient coverage to compare period families. Only report the endpoint test.')
    print('A positive screen is not confirmation of a third star.')

if __name__=='__main__':main()
