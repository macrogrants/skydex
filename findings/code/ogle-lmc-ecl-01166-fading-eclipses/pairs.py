import numpy as np
med=np.median
for band,f in [('I','IIIOGLE-LMC-ECL-01166.dat'),('V','iiiV.dat')]:
 t,m,e=np.loadtxt(f).T;u,n,r=np.loadtxt('lpv'+band+'.dat').T
 j=abs(t[:,None]-u).argmin(1)
 mask=(abs(t-u[j])<.001)&(e<.1)&(r[j]<.1)
 x=m[mask];y=n[j[mask]];z=x>med(x)+.12
 print(band,len(m),len(n),len(x),z.sum(),med(x[z])-med(x[~z]),med(y[z])-med(y[~z]),max(y[z])-med(y[~z]),max(y)-med(y))
 np.savetxt('paired'+band+'.csv',np.c_[t[mask],x,y,z],delimiter=',',header='hjd_minus_2450000,binary,lpv,deep')
