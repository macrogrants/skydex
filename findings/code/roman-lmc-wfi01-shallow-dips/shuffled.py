"""Post-selection null. Place exposures in one common random order for all stars."""
from pathlib import Path
import sys
import numpy as np
import h5py
import pandas as pd

from binning import root,binflux
from scan import scan
from refit import fitcurve
from vet import pick
rng=np.random.default_rng(20261216)
with h5py.File(root/'screen.h5') as g,h5py.File(root/'lmc.h5') as h:
    order=rng.permutation(g['flux'].shape[1])
    found=[]; count=0
    for i in range(0,len(g['flux']),4096):
        flux=g['flux'][i:i+4096][:,order]
        b,e=binflux(flux)[:2]
        valid,base,noise,scores=scan(b,e)
        count+=valid.sum()
        for k in range(2):
            for row in np.flatnonzero(scores[k,:,0]>=6):
                score,t1,t2,w,depth=scores[k,row]
                y=flux[row].astype(float)/base[row]-1
                raw=h['phot/flux'][i+row][order].astype(float)/base[row]-1
                r,box,ok=fitcurve(y,raw,[t1,t2] if k else [t1],w,depth/base[row])
                r.update(label=int(h['stars/label'][i+row]),kind=['single','pair'][k],score=score,
                    coverage=1,nn_distance=100,psf_flags=0,wing_frac=0,inst_r=0,local_depth=0,psf_ratio=1)
                found.append(r)
    print('Eligible',count,'triggers',len(found))
    if found:
        v=pick(pd.DataFrame(found))
        print(v.groupby('kind').size(),v.failed.eq('').sum())
        v.to_csv('shuffled_triggers.csv',index=False)
