"""Project synthetic input spectra onto the DR4 coefficient basis, precomputing a linear response."""
import numpy as np
import pandas as pd
from gaiaxpy.simulator.simulator import _simulate
from gaiaxpy.input_reader.input_correction import prepare_corrections,correct_coefficients
from gaiaxpy.spectrum.utils import get_covariance_matrix
from gaiaxpy import calibrate
import ast
cor=prepare_corrections()
def corr(arr,b):
    return correct_coefficients(arr,cor[b],b)
def observed(m):
    row=pd.read_csv(m+'mean.csv').iloc[0].copy()
    for k in row.index:
        if k.endswith(('_coefficients','_errors','_correlations')):
            row[k]=np.array(ast.literal_eval(row[k]))
            if k.endswith("_correlations"):
                n=int(row[k[:2]+"_n_parameters"])
                a=np.eye(n); a[np.tril_indices(n,-1)]=row[k]
                row[k]=a+a.T-np.eye(n)
    return [(corr(row[b+'_coefficients'],b), get_covariance_matrix(row,b)) for b in ['bp','rp']]
if __name__=='__main__':
    for m in 'BC':
        obs=observed(m)
        print(m,[(x[:2],c.shape) for x,c in obs],flush=True)
        t,w=calibrate(m+'mean.csv',release='dr4',save_file=False)
        print(t.source_id, np.median(t.flux[0]),flush=True)
    w=np.arange(300.,1201.,2.)
    base=(w/600)**(-1.5)
    trial=base+np.exp(-0.5*((w-388)/3)**2)
    flux=1.e-19*np.vstack((base,trial,base+np.eye(len(w))*30))
    s,_=_simulate(pd.DataFrame({'source_id':range(len(flux)), 'flux':list(flux)}),sampling=w,parallel=False,save_file=False)
    matrices=[]
    for b in ['bp','rp']:
        x=np.array([corr(a,b) for a in s[b+'_coefficients']])
        mat=(x[2:]-x[0])/30
        print('Response check',b,np.max(abs(trial@mat-x[1])),np.max(abs(base@mat-x[0])))
        assert np.max(abs(trial@mat-x[1]))<1e-6
        matrices.append(mat)
    np.savez('response.npz',w=w,bp=matrices[0],rp=matrices[1])
