"""Exploratory broad-line fit to Gaia DR4 spectra. All fits done in coefficient space."""
import numpy as np, pandas as pd
from scipy.linalg import block_diag
from scipy.optimize import nnls
from response import observed
from pathlib import Path
r=np.load('response.npz')
w=r['w']
zs=np.linspace(1.25,1.75,1001)
def scan(member,sigma=1900,degree=2,lines=(154.948,190.873,279.875)):
    x,c=zip(*observed(member))
    whit=np.linalg.inv(np.linalg.cholesky(block_diag(*c)))
    y=whit@np.concatenate(x)
    response=whit@np.column_stack((r['bp'],r['rp'])).T
    # Fit continuum by orthogonal projection, then non-negative line intensities
    l=np.log(w/600)
    cont=response@np.stack([(w/600)**(-1.5)*l**i for i in range(degree+1)],axis=1)
    q=np.linalg.qr(cont)[0]
    p=np.eye(len(y))-q@q.T
    y0=p@y
    proj=p@response
    def prof(line):
        u=299792.458*(w[None,:]/((1+zs[:,None])*line)-1)
        return np.exp(-.5*(u/sigma)**2)@proj.T
    models=np.stack([prof(line) for line in lines],axis=2)
    f=np.array([nnls(a,y0)[1]**2 for a in models])
    i=np.argmin(f)
    ok=zs[f<=f[i]+4]
    result=dict(member=member,sigma=sigma,degree=degree,lines='+'.join(str(k) for k in lines),
        z_best=zs[i],chi2_min=f[i],ncoeff=len(y),chi2_cont=y0@y0,local_lo=min(ok),local_hi=max(ok),
        cost_DESI=np.interp({'B':1.51034519,'C':1.51490995}[member],zs,f)-f[i],
        cost_z151=np.interp(1.51,zs,f)-f[i])
    return f,result
if __name__=='__main__':
    out=[];fits={'z':zs}
    for m in 'BC':
        for s,d,ls in [(1900,2,[154.948,190.873,279.875]),(1100,2,[154.948,190.873,279.875]),(3200,2,[154.948,190.873,279.875]),(1900,1,[154.948,190.873,279.875]),(1900,3,[154.948,190.873,279.875]),(1900,2,[190.873,279.875]),(1900,2,[154.948,190.873]),(1900,2,[154.948,279.875]),(1900,2,[139.7,154.948,164.04,190.873,279.875])]:
            f,row=scan(m,s,d,ls)
            out.append(row)
            fits[m+str(len(out))]=f
    pd.DataFrame(out).to_csv('results.csv',index=False,float_format='%.6f')
    pd.DataFrame(fits).to_csv('profiles.csv',index=False,float_format='%.6f')
