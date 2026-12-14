"""Direct, catalog-independent measurements at fixed positions, before any source fitting."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import warnings

FREQ, PEAK, T0 = 6.5725, 0.5906128468694757, 61361.67598699074
CYCLE = 2*np.pi
Y, X = np.mgrid[-10:11,-10:11]
SAMPLES = np.arange(-4,5)/9

def read_frames(root, ep):
    files=sorted(Path(root).glob(ep+'[0-9][0-9][0-9].npz'))
    values={k:[] for k in ('id','x','y','mjd','jac','err','dq','data')}
    for file in files:
        with np.load(file, allow_pickle=False) as z:
            for k in values: values[k].append(z[k])
    d={k:np.stack(v) for k,v in values.items()}
    d['i']=np.array([int(f.stem[1:]) for f in files])
    d['t']=d['mjd']-T0
    assert (d['id']==d['id'][0]).all() and d['id'][0,0]==(31080 if ep=="A" else 11637)
    assert (np.diff(d['t'])>0).all() and d['data'].shape==(len(files),65,21,21)
    return d

def phot(d,allow=4100):
    # Exclude bad, saturated, persistence, hot and uncorrected pixels.
    # Include fitted jumps and warm pixels only in the permissive analysis.
    x,y=d['x'],d['y']
    u=X-(x-np.rint(x))[...,None,None]
    v=Y-(y-np.rint(y))[...,None,None]
    r2=u*u+v*v
    data=d['data'].astype(float)
    q=d['dq']
    good=(q & np.uint32(0xffffffff ^ allow))==0
    good &= np.isfinite(data)&np.isfinite(d['err'])&(d['err']>0)
    ring=good&(r2>=25)&(r2<=81)
    bg=np.nanmedian(np.where(ring,data,np.nan),axis=(-2,-1))
    ok=(ring.sum(axis=(-2,-1))>=80)&~((~good)&(r2<=2.25)).any(axis=(-2,-1))
    sub=np.where(good,data-bg[...,None,None],0.)
    def measure(w):
        s=(w*sub).sum(axis=(-2,-1))
        lost=(w*~good).sum(axis=(-2,-1))/np.maximum(w.sum(axis=(-2,-1)),1.e-6)
        return np.where(ok&(lost<=.08)&(s>0),s,np.nan)
    smooth=measure(np.exp(-r2/(2*1.15**2))*(r2<=16))
    # Integrate the circular aperture, subdividing each intersected pixel.
    core=(...,slice(7,14),slice(7,14))
    a=np.zeros_like(r2)
    for dx in SAMPLES:
        for dy in SAMPLES:
            a[core]+=((u[core]+dx)**2+(v[core]+dy)**2<=4)
    aperture=measure(a/81)
    return smooth,aperture,bg
