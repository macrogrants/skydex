import numpy as np
def design(t,f,K):
    ph=2*np.pi*np.outer(f,t)  # nf x n
    cols=[np.ones_like(ph)]
    for k in range(1,K+1): cols+= [np.cos(k*ph), np.sin(k*ph)]
    return np.stack(cols,-1)   # nf x n x p
def chi2_grid(t,y,w,freqs,K=3,chunk=400,extra=None):
    """extra: n x q matrix of additional regressors (e.g. per-band offsets) shared across freqs"""
    out=np.empty(len(freqs))
    for s in range(0,len(freqs),chunk):
        X=design(t,freqs[s:s+chunk],K)
        if extra is not None: X=np.concatenate([X[...,1:], np.broadcast_to(extra,(X.shape[0],)+extra.shape)],-1)
        Xw=X*w[None,:,None]
        A=np.einsum('fnp,fnq->fpq',Xw,X); b=np.einsum('fnp,n->fp',Xw,y)
        try: beta=np.linalg.solve(A,b[...,None])[...,0]
        except np.linalg.LinAlgError: beta=np.linalg.lstsq(A[0],b[0],rcond=None)[0][None].repeat(len(A),0)
        r=y[None,:]-np.einsum('fnp,fp->fn',X,beta)
        out[s:s+chunk]=(r**2*w[None,:]).sum(1)
    return out
def fit(t,y,w,f,K=3,extra=None):
    X=design(t,np.array([f]),K)[0]
    if extra is not None: X=np.concatenate([X[:,1:],extra],1)
    Xw=X*w[:,None]; beta=np.linalg.solve(Xw.T@X, Xw.T@y)
    return beta, X@beta
