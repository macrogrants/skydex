"""Reproduce in a NEW work directory (about 1 GB with public inputs)."""
from pathlib import Path
import sys, subprocess, csv, math
src=Path(__file__).resolve().parent
work=Path(sys.argv[1]).resolve();work.mkdir(exist_ok=False)
def call(script,*args,wd=work,stdout=None):
    subprocess.run([sys.executable,str(src/script),*map(str,args)],cwd=wd,check=True,stdout=stdout)
for name in ['manifest.txt','inputs.sha256']:
    (work/name).write_bytes((src/name).read_bytes())
if len(sys.argv)>2:
    cache=Path(sys.argv[2]).resolve()
    for line in (src/'manifest.txt').read_text().splitlines():
        f=line.split('/')[-1];(work/f).symlink_to(cache/f)
call('download.py')
for folder,driver in [(work,'reduce.py'),(work/'masked','mask_reduce.py')]:
    if folder!=work:
        folder.mkdir()
        for f in work.glob('*flt.fits'):(folder/f.name).symlink_to(f)
    call(driver,*range(6),wd=folder);call('twist.py',wd=folder)
    call('inject.py',7145,2000,wd=folder)
call('inject.py',7144,2000);call('stress.py',7146,2000)
for script in ['control.py','audit.py','check.py','feature.py','detail.py','postcheck.py']:call(script)
call('peakcheck.py',wd=work/'masked')
def probs(name):
    with (work/name).open() as fh:
        return {(int(a['lower_km']),int(a['sense']),float(a['dm'])):int(a['n_rec'])/int(a['n_trials']) for a in csv.DictReader(fh)}
sets=list(map(probs,['recovery7144.csv','recovery7145.csv','masked/recovery7145.csv','stress7146.csv']))
with (work/'limits.csv').open('w',newline='') as fh:
    writer=csv.writer(fh,lineterminator='\n');writer.writerow((src/'limits.csv').read_text().splitlines()[0].split(','))
    for lo,hi in [(20000,30000),(30000,50000),(50000,100000),(100000,200000),(200000,300000)]:
        def weakest(tab,dm):return min(tab[lo,s,dm] for s in [1,-1])
        def level(tab,cut):return max(m for a,s,m in tab if a==lo and weakest(tab,m)>=cut)
        m=level(sets[0],.92);v=weakest(sets[1],m);mask=weakest(sets[2],m)
        assert min(v,mask)>=.9
        writer.writerow([lo,hi,m,round(m+19.24,2),round(2.27+m,2),round(10**(-m*.4),8),*[round(1329/math.sqrt(p)*10**(-(m+2.27)/5),2) for p in (.04,.1,.2)],v,mask,level(sets[3],.9)])
print((work/'limits.csv').read_text())
with (work/'spot.csv').open('w') as out:call('spot.py',stdout=out)
with (work/'spot.csv').open() as fh:
    a=list(csv.DictReader(fh));print('Exposure-level spot check:',sum(int(t['recovered']) for t in a),'/',len(a))

with (work/'bright.csv').open('w') as out:call('bright.py',stdout=out)
with (work/'bright.csv').open() as fh:
    a=list(csv.DictReader(fh));print('Brighter exposure-level check:',sum(int(t['recovered']) for t in a),'/',len(a))
for table in ['spot.csv','bright.csv','recovery7144.csv','recovery7145.csv','stress7146.csv','limits.csv']:
    assert (work/table).read_bytes()==(src/table).read_bytes(), 'Changed result; inspect '+table
