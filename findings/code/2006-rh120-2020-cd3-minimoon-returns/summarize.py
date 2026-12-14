import os
import pickle, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmsim import *
def jd2date(jd):
    from datetime import datetime, timedelta
    return (datetime(2000,1,1,12)+timedelta(days=jd-2451545.0)).strftime('%Y-%m-%d')
pat = sys.argv[1] if len(sys.argv)>1 else 'out/nom_*.pkl'
rows=[]
for f in sorted(glob.glob(pat)):
    d=pickle.load(open(f,'rb'))
    for des,caps in zip(d['des'],d['caps']):
        for c in caps:
            if c[2] >= 1: rows.append((des,c))
rows.sort(key=lambda x:(x[0],x[1][0]))
for des,c in rows:
    print(f"{des:12s} {jd2date(c[0])} -> {jd2date(c[1])}  {c[2]:6.1f} d  rmin={c[3]:.4f} AU  rev={c[4]:.2f}")
