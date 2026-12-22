"""Reproduce the positional-dependence audit using four public tables."""
import csv
import hashlib
import json
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen
import os
os.chdir(Path(__file__).resolve().parent)
from download import urls
from audit import run
for name, want in json.load(open('inputs.json')).items():
    f=Path('input')/name
    if not f.exists():
        with urlopen(urls[name],timeout=180) as stream:
            val=stream.read()
        assert hashlib.sha256(val).hexdigest()==want
        f.write_bytes(val)
    assert hashlib.sha256(f.read_bytes()).hexdigest()==want
run()
def index(file,x,y,idcol):
    lookup={}
    with open('input/'+file) as f:
        for row in csv.DictReader(f):
            key=Decimal(row[x]),Decimal(row[y])
            lookup.setdefault(key,[]).append(row[idcol])
    return lookup
r=index('fashi2.csv','ra','dec','fashi_id')
a=index('alfalfa.csv','RAdeg_HI','DECdeg_HI','AGCNr')
independent={(int(i),int(j)) for k in r.keys()&a.keys() for i in r[k] for j in a[k]}
tab=list(csv.DictReader(open('results/fashi2_identical.csv')))
assert independent=={(int(t['fid']),int(t['A_AGC'])) for t in tab}
assert len(independent)==9127
agg=json.load(open('results/ties.json'))
assert (agg['fashi2_mutual']['n'],agg['fashi2_mutual']['same'])==(28438,9079)
assert (agg['fashi1_mutual']['n'],agg['fashi1_mutual']['same'])==(3619,5)
assert agg['cross_unresolved']==0 and agg['cross']['same']==9062
assert agg['cross']['blank_OC']==78 and agg['cross_common']==28233
from selection import check
check()
with open('exact.csv') as stream:
    published={(int(t['FASHI_DR2']),int(t['AGC'])) for t in csv.DictReader(stream)}
assert published==independent
print('Decimal join, supplied identifiers and sky matching agree.')
