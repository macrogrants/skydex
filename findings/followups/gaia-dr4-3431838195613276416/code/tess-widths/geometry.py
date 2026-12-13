"""Illustrative uniform-disk geometry, not an orbital fit. NumPy only.
See Winn 2010, arXiv 1001.2010, equations 7, 8 and 16.
"""
import numpy as np

def overlap(d,k):
    # Radii 1 and k. Separation d in units of their sum. Area in units of pi.
    z=np.maximum(d*(1+k),1e-12)
    x=(z*z+1-k*k)/(2*z)
    def cap(u):
        u=np.clip(u,-1,1)
        return (np.arccos(u)-u*np.sqrt(1-u*u))/np.pi
    return cap(x)+k*k*cap((z-x)/k)

assert np.allclose(overlap(np.array([0.,1.]),.5),[.25,0])
b=np.linspace(0,.999,1000)
x=np.linspace(-.85,.85,341)
# x = e sin(omega), primary at true longitude pi/2.
ratio=(1+x)/(1-x)
# Index the larger impact parameter to cover both signs symmetrically.
bp=b[None,:]/np.maximum(1,ratio[:,None])
bs=bp*ratio[:,None]
def geometry(k):
    area=overlap(b,k)
    half=np.interp(area/2,area[::-1],b[::-1])
    chord=np.sqrt(np.maximum(half**2-b**2,0))
    def at(x,val):return np.interp(x,b,val)
    widths=at(bp,chord)/np.maximum(at(bs,chord),1e-12)/ratio[:,None]
    assert np.allclose(widths[:,0],1/ratio)
    # Fraction of each eclipsed disk covered at mid-eclipse.
    return widths,at(bp,area),at(bs,area)/k**2

tests=[(1.8,2.9,.30,.25),(1.6,3.2,.20,.20),(1.8,2.9,0.,0.)]
valid=np.zeros((len(tests),len(x)),bool)
for k in np.geomspace(.25,4.,81):
    w,fp,fs=geometry(k)
    for j,(lo,hi,dp,ds) in enumerate(tests):
        # Minimum required fractions of total light cannot sum to more than one.
        viable=(dp/np.maximum(fp,1e-12)+ds/np.maximum(fs,1e-12)<=1)
        valid[j]|=np.any((w>=lo)&(w<=hi)&viable,axis=1)
for test,row in zip(tests,valid):
    runs=np.split(x[row],np.flatnonzero(np.diff(x[row])>.006)+1)
    print(test,[(round(float(r.min()),3),round(float(r.max()),3)) for r in runs if len(r)])
