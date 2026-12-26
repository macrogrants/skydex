# planted fakes for (b): the claimed line is removed and a galaxy with ordinary line ratios is put at z_L, its reading L having the claimed flux
import sys; sys.path.insert(0,'code')
from analyse import *
s,d=spectra(); w=d['wave']; a,n=int(sys.argv[1]),int(sys.argv[2]); res=pickle.load(open('out/all.pkl','rb')); rng=np.random.default_rng(77); sel=rng.permutation(sorted(res))[:240]; out=[]
for q,i in enumerate(sel):
    r=np.random.default_rng(1000+int(i)); o=res[i]; L=('Ha','OIII5','Hb')[q%3]; hb=1/r.uniform(3.0,5.0); o3=10**r.uniform(-0.5,0.7)*hb; n2=10**r.uniform(-1.2,-0.3); F={'Ha':1,'Hb':hb,'OIII2':o3,'OIII1':o3/2.98,'NII2':n2,'NII1':n2/3.05,'SII1':r.uniform(.12,.25),'SII2':r.uniform(.09,.18)}; o2=10**r.uniform(-0.5,0.2); F['OII1'],F['OII2']=o2*0.43,o2*0.57
    if q%n!=a: continue
    key={'Ha':'Ha','OIII5':'OIII2','Hb':'Hb'}[L]; zL=o['Lc']/LINES[key]-1
    if zL<0.0: continue
    ws=0.68; f=d['flux'][i].astype(float)-o['flux']*lineprof(w,o['L0'],o['lpar'],ws); sv=float(np.clip(o['lpar'][0],40,200))
    for k,v in F.items(): f=f+o['flux']*v/F[key]*gauss(w,LINES[k]*(1+zL),sv,ws)
    p=one(w,f,d['ivar'][i].astype(float),o['zf'],o['Lc']/3728.6-1,ws,int(i),do_a=False,nsing=0); p['L']=L; p['i']=int(i); p['name']=o['name']; out.append(p); print(len(out),flush=True)
pickle.dump(out,open(f'out/plant_{a}_{n}.pkl','wb'))
