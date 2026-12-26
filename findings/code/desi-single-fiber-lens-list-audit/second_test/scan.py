# own redshift scan of the continuum with the claimed line masked: chi2 of the 10 templates at every redshift
import sys; sys.path.insert(0,'code')
from lib import *
s,d=spectra(); w=d['wave']; L0=3728.6*(1+np.array(s['BGRND_Z'])); iv=np.where(np.abs(w[None]-L0[:,None])<15,0,d['ivar']).astype(float); f=d['flux'].astype(float); fi=f*iv; yy=(f*fi).sum(1)
Z=np.exp(np.arange(np.log(1.002),np.log(2.7),0.0004))-1; iu=np.triu_indices(10); out=np.empty((len(s),len(Z)),'f8')
for j,z in enumerate(Z):
    t=T(z,w); P=t[iu[0]]*t[iu[1]]; A=np.zeros((len(s),10,10)); v=iv@P.T; A[:,iu[0],iu[1]]=v; A[:,iu[1],iu[0]]=v; b=fi@t.T; n=np.sqrt(np.einsum('kii->ki',A)); A/=n[:,:,None]*n[:,None,:]; A+=1e-10*np.eye(10); x=np.linalg.solve(A,(b/n)[...,None])[...,0]; out[:,j]=yy-(x*b/n).sum(1)
    if j%200==0: print(j,len(Z),flush=True)
np.savez('out/scan.npz',Z=Z,chi2=out,ndof=(iv>0).sum(1))
