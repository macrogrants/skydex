from pixels import *
def measure(q,f,c,par=None):
 z=q-c;u=z-np.rint(z)
 vals=[]
 for k in np.unique(np.rint(z)):
    if par is not None and k%2!=par:continue
    a=f[(abs(u)<.018)&(np.rint(z)==k)]
    b=f[(abs(u)>.07)&(abs(u)<.12)&(np.rint(z)==k)]
    if len(a)>=2 and len(b)>=3:vals.append(np.median(b)-np.median(a))
 return vals
def stat(v):
 return np.round([len(v),np.median(v),1.86*np.median(abs(np.array(v)-np.median(v)))/np.sqrt(len(v))],3)
for sectors in [range(27,40),[61,63,64,65,66,67,68,69],[87,88,89,90,93,94,95,96,97,98]]:
 for n,r,d,p,t0,c in [('match',71.95883333,-69.37938889,1.5144007,2460001.3037,.5),('target',72.33329167,-69.26802778,3.2485053,2460001.5025,.525)]:
  allv={}
  for s in sectors:
     assert zipfile.is_zipfile(f"{n}{s}.zip")
     a,x,y=read(n,s,r,d)
     j,i=np.indices((9,9));rad=np.hypot(i-x,j-y)
     w=np.exp(-.5*(rad/.75)**2)*(rad<=2)
     w/=w.sum()
     q=(a['TIME']+2457000-t0)/p
     f=a['FLUX'].astype(float)
     b=np.nanmedian(f[:,(rad>=3)&(rad<=4.3)],axis=1)
     flux=np.nansum((f-b[:,None,None])*w,axis=(1,2))/(w*w).sum()
     ok=(a['QUALITY']==0)&np.isfinite(q+b)&np.isfinite(f[:,w>0]).all(1)
     q=q[ok];flux=flux[ok]
     for inj in [0,1]:
         phase=lambda h:abs((q-h+.5)%1-.5)
         v=flux-inj*(7*np.maximum(0,1-phase(0)/.05)+5*np.maximum(0,1-phase(c)/.05))
         v-=median_filter(v,145 if s<40 else 433)
         for key,h in [('P',0),('S',c),('A',.25),('B',.75)]:
             vals=measure(q,v,h)
             if not inj and key in "PS":
                 for par in (0,1):allv.setdefault((key,"par"+str(par)),[]).extend(measure(q,v,h,par))
             np.savetxt(f"events/{n}_{s}_{key}_{inj}.txt",vals)
             allv.setdefault((key,inj),[]).extend(vals)
             if not inj and key in 'PS':print(key,len(q),stat(vals))
  for key,vals in allv.items():print(n,key,stat(vals))
