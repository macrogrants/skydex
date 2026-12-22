"""ASASSN-24fw, Joshua Wicoff, 19 December 2026. ESA/Gaia/DPAC.
Quick: python reproduce.py. For continuous orbit coverage add --cover.
Run from an extracted copy with Python 3.12, python-flint, NumPy and SciPy.
Coverage requires g++ with OpenMP and C++20. No network or optimizer needed.
"""
import numpy as np,sys,os,subprocess,shutil,tempfile,csv
from pathlib import Path
from scipy.stats import chi2
base=Path(__file__).resolve().parent
def run(args,stdin=None):
    print(' '.join(map(str,args)),flush=True)
    subprocess.run(args,check=True,stdin=stdin)
with tempfile.TemporaryDirectory() as path:
    for f in base.iterdir():
        if f.is_file() and f.suffix in ['.cpp','.txt','.py','.csv']:shutil.copy(f,path)
    os.chdir(path)
    sys.path.insert(0,path)
    import weights as w
    X=[]; y=[]; sd=[]
    for ident,pts,den,avg in w.rows:
        X.append(list(map(float,avg[:6]))+[float(sum(v*b[j]*t**k for t,v,b in pts)/den) for k in (2,3) for j in (0,1)])
        y.append(float(avg[6]))
        sd.append(float((1/den+w.R('.0004')).sqrt()))
    X,y,sd=map(np.array,(X,y,sd))
    with open('residuals.csv') as fp: tab=list(csv.DictReader(fp))
    for k,col in [(6,'linear_mas'),(10,'cubic_mas')]:
        A=X[:,:k]
        r=y-A@np.linalg.lstsq(A/sd[:,None],y/sd,rcond=None)[0]
        assert np.max(abs(r-[float(row[col]) for row in tab]))<1.e-8
        print(col,'Q =',sum((r/sd)**2))
    names=[]
    for g,score in [(11,'10.5'),(15,'9.91'),(20,'9.6')]:
        name='stress20_'+str(g)+'_'+score
        w.build(name,score,str(.001*g))
        names.append(name)
        print('g =',g,'uas, tail ceiling if coverage verified',chi2.sf(float(score)**2,68))
    with open('common.csv') as fp: trials=list(csv.DictReader(fp))
    for label in ['strong11','strong20']:
        print(label,'of 16 correction examples, above critical radius',sum(float(r[label])>np.sqrt(chi2.isf(.05,68)) for r in trials))
    if '--cover' in sys.argv:
        os.environ.setdefault('OMP_NUM_THREADS','4')
        run([sys.executable,'lookup.py'])
        run([sys.executable,'cross.py',*names])
        for src,ext in [('cover','dat'),('original_union','cross')]:
            run(['g++','-std=c++20','-ffp-contract=off','-fno-fast-math','-O3','-fopenmp',src+'.cpp','-o',src])
            for name in names:
                for m in ['1','0']:
                    print(name,flush=True)
                    with open(name+'.'+ext) as f:run(['./'+src,m],stdin=f)
        print('All twelve branches completed. Statistical interpretation remains conditional.')
    else:print('Quick numerical check only. Add --cover to run both all-period solvers.')
