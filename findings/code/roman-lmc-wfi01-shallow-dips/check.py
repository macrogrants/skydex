"""Check fitted curves, refit the split depths and recover the viewer points."""
from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
cat = pd.read_csv(root/'catalog.csv')
curves = pd.concat(pd.read_csv(f) for f in sorted(root.glob('curves*.csv')))
times = pd.read_csv(root/'epochs.csv').mjd.to_numpy()
assert len(cat) == cat.label.nunique() == 22
assert set(cat.label) == set(curves.label)
assert len(times) == 579 and (np.diff(times)>0).all()
assert cat.kind.value_counts().to_dict() == {'single':17, 'pair':5}
t = (times-times[0])*24
dt = np.median(np.diff(t))
width = (t[-1]+dt)/42
print('L4       depth     even      odd    (percent)')
for q in cat.itertuples():
    v = curves[curves.label==q.label]
    assert np.max(abs(v.mjd_utc.to_numpy()-times)) < 1e-8
    assert np.max(abs(v.hours.to_numpy()-t)) < 1e-8
    c = v.clean.to_numpy()
    y = c/q.baseline-1
    centers = [q.t1] if q.kind=='single' else [q.t1,q.t2]
    shape = sum(np.clip((0.5-abs(t-x)/q.duration)/q.ingress_frac,0,1) for x in centers)
    model = 1+q.offset+q.trend*(t-10)/20-q.amplitude*shape
    assert np.max(abs(model*q.baseline-v.model_dn_s.to_numpy())) < 1e-5
    assert abs(q.depth-q.amplitude/(1+q.offset)) < 1e-9
    depths = []
    for parity in [0,1]:
        use = np.isfinite(y) & (np.arange(len(y))%2 == parity)
        X = np.column_stack([np.ones(use.sum()), t[use]-10, -shape[use]])
        z = y[use]
        p = np.linalg.lstsq(X,z,rcond=None)[0]
        for _ in range(5):
            w = np.minimum(1,2.5*q.noise/np.maximum(abs(z-X@p),1e-10))
            p = np.linalg.lstsq(X*w[:,None], z*w, rcond=None)[0]
        depths.append(p[2]/(1+p[0]))
    assert np.max(abs(np.array(depths)-[q.even,q.odd])) < 1e-6
    print('%d  %8.3f %8.3f %8.3f' % (q.label,100*q.depth,100*depths[0],100*depths[1]))
    if q.label==21931:
        def mad(x):
            return 1.4826*np.nanmedian(abs(x-np.nanmedian(x)))
        noise = mad(np.diff(c))/np.sqrt(2)
        points = []
        for k in range(42):
            i = np.flatnonzero(abs(t-((k+.5)*width-dt/2))<width/2)
            j = i[abs(c[i]-np.nanmedian(c[i])) <= 4*max(noise,mad(c[i]))]
            if len(j)>=5:
                error = max(noise,np.std(c[j],ddof=1))/np.sqrt(len(j))
                points.append([t[j].mean(),c[j].mean(),error])
print('21931 hours, clean DN/s, bin error DN/s')
np.savetxt(__import__('sys').stdout,points,fmt='%.5f',delimiter=',')
