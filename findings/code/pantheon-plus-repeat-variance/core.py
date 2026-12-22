from pathlib import Path
import numpy as np
import pandas as pd
import scipy.linalg as la
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from itertools import combinations
from scipy import stats
from collections import Counter
from functools import lru_cache
root=Path(__file__).resolve().parent
out=root/'results'
out.mkdir(exist_ok=True)
d=pd.read_csv(root/'input/Pantheon+SH0ES.dat',sep=r'\s+',dtype={'CID':str})
n=len(d)
assert n==1701
r,t=np.radians(d.RA),np.radians(d.DEC)
pos=np.column_stack([np.cos(t)*np.cos(r),np.cos(t)*np.sin(r),np.sin(t)])
def near(rad):
    return cKDTree(pos).query_pairs(2*np.sin(np.radians(rad/3600)/2),output_type="ndarray")
def pairs(rad=5,days=5):
    i,j=near(rad).T
    time=d.PKMJD.to_numpy()
    return sorted((int(a),int(b)) for a,b in zip(i,j) if abs(time[a]-time[b])<=days)
def components(edges,N=n):
    A=np.zeros((N,N),bool)
    for i,j in edges: A[i,j]=1
    k,lab=connected_components(A,directed=False)
    return [np.where(lab==x)[0] for x in range(k) if (lab==x).sum()>1]
def cpairs(gs):
    return sorted(p for g in gs for p in combinations(g,2))
def contrasts(gs):
    rows=[(i,g[0]) for g in gs for i in g[1:]]
    i,j=np.array(rows).T
    D=np.zeros((len(rows),n))
    D[np.arange(len(i)),i]=1
    D[np.arange(len(i)),j]=-1
    return D,i,j
@lru_cache
def cov(which='STAT+SYS'):
    C=np.fromstring((root/f'input/Pantheon+SH0ES_{which}.cov').read_text(),sep=' ')
    assert C[0]==n and C.size==n*n+1
    C=C[1:].reshape(n,n)
    assert np.isfinite(C).all() and np.abs(C-C.T).max()<1e-7
    return (C+C.T)*.5
y=d.m_b_corr.to_numpy()
cal=d.IS_CALIBRATOR.to_numpy().astype(bool)
hf=d.USED_IN_SH0ES_HF.to_numpy().astype(bool)&~cal
survey,idx=np.unique(d.IDSURVEY,return_inverse=True)
S=np.eye(len(survey))[idx]
snames={1:'SDSS',4:'SNLS',5:'CSP',10:'DES',15:'PS1MD',18:'CNIa0.02',50:'LOWZ',51:'LOSS1',56:'SOUSA',57:'LOSS2',61:'CfA1',62:'CfA2',63:'CfA3S',64:'CfA3K',65:'CfA4p2',66:'CfA4p3',100:'HST',101:'SNAP',106:'CANDELS',150:'Foundation'}
def ladder(C,mask=None,hel=True):
    z=d.zHD.to_numpy()
    q=-.55
    cz=299792.458*z*(1+(1-q)*z/2-(1-q-3*q*q+1)*z*z/6)
    if hel: cz*= (1+d.zHEL.to_numpy())/(1+z)
    u=y-np.where(cal,d.CEPH_DIST.to_numpy(),25+5*np.log10(cz))
    X=np.column_stack([np.ones(n),-hf.astype(float)])
    if mask is None: mask=cal|hf
    x=X[mask]; cinvx=la.solve(C[np.ix_(mask,mask)],x,assume_a='pos')
    var=la.inv(x.T@cinvx)
    L=np.zeros((2,n)); L[:,mask]=var@cinvx.T
    mb,b=L@u; h0=10**(b/5)
    return h0,h0*np.log(10)*np.sqrt(var[1,1])/5,mb,L[1],u
def mapping(key):
    o=np.arange(n)
    if key!='file':
        df=pd.read_csv(root/f'input/{key}.csv')
        o[df.data_row]=df.iloc[:,-1]
    assert sorted(o)==list(range(n))
    assert (d.zHD.values[o]==d.zHD.values).all()
    return o
def ordered(key,which="STAT+SYS"):
    o=mapping(key); return cov(which)[np.ix_(o,o)]
vpec=d.m_b_corr_err_VPEC.to_numpy()
raw=d.m_b_corr_err_RAW.to_numpy()
scale=d.biasCor_m_b_COVSCALE.to_numpy()
floor=d.biasCor_m_b_COVADD.to_numpy()
