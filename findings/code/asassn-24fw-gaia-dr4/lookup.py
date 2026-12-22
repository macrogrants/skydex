"""Build certified function tables using FLINT balls, never platform trig."""
import numpy as np
from flint import arb,ctx
from pathlib import Path
ctx.prec=150
def exact_bound(a):
    f=float(a)
    assert abs(a-arb(f))<arb('2e-15')
    return f
# Beyond 2*pi in the unwrapped branch. For h, B rises steeply near 1.
N=16384
T=np.empty((32*N+1,2))
for i in range(len(T)):
    x=arb(i)/N
    T[i]=[exact_bound(x.sin()),exact_bound(x.cos())]
H=np.empty((8*N+1,2))
for j in range(len(H)):
    x=arb(j)/(8*N)
    z=(1-x*x).sqrt()
    b=(x.asin()-x*z)/(4*x**3) if j else arb(1)/6
    H[j]=[exact_bound(b),exact_bound(z)]
assert np.min(np.diff(H[:,0]))>0
with open('lookup.bin','wb') as f:
    T.tofile(f)
    H.tofile(f)
print('FLINT enclosures verified',T.shape,H.shape)
