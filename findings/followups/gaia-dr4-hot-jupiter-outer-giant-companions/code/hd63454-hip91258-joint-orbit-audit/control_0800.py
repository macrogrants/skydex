import numpy as np,pandas as pd,json
from scipy.optimize import least_squares
import joint_0800 as k,joint_0730 as j,astrom_0730 as a
d=pd.read_csv('HD217107-NETS-RV-0800.tsv',sep='\t',comment='#',skipinitialspace=True);d=d[d.Star.astype(str).str.strip()=='HD217107'].copy();d['JD']=pd.to_numeric(d.JD);d['RVel']=pd.to_numeric(d.RVel);d['e_RVel']=pd.to_numeric(d.e_RVel);print('data',len(d),d.groupby('Inst').size().to_dict(),flush=True)
c=k.prepare('HD217107');nr=len(d);n0=len(c['y']);inst=d.Inst.astype(str).str.strip().to_numpy();names=sorted(set(inst));print('names',names,flush=True)
jit={'NEID':2.74,'MINERVA T1':12.,'MINERVA T2':39.4,'MINERVA T3':20.8,'MINERVA T4':6.22,'HIRES-pre':2.74,'HIRES-post':4.16,'APF':2.38,'Hamilton':13.2,'CORALIE':.0084,'Tull':.03}
# normalize spelling without spaces/underscore
def canon(s):return s.lower().replace(' ','').replace('_','').replace('-','')
jm={canon(s):v for s,v in jit.items()};print('unmapped',set(map(canon,names))-set(jm),flush=True)
assert not (set(map(canon,names))-set(jm))
err=np.hypot(d.e_RVel.to_numpy(),np.array([jm[canon(s)] for s in inst]));t=d.JD.to_numpy();yrv=d.RVel.to_numpy()
X,Y,E=k.safe(t,7.126870132,.1284,2455201.109);cosnu=(np.cos(E)-.1284)/(1-.1284*np.cos(E));sinnu=np.sqrt(1-.1284**2)*np.sin(E)/(1-.1284*np.cos(E));N=len(names)
A=np.zeros((n0+nr,6+N+2));A[:n0,:6]=c['A'];A[n0:,6:6+N]=np.column_stack([inst==s for s in names])/err[:,None];A[n0:,-2:]=np.c_[(cosnu+.1284),sinnu]/err[:,None];y=np.r_[c['y'],yrv/err]
c.update(nrv=nr,jrv=t,erv=err,yrv=yrv,A=A,y=y,pin=np.linalg.pinv(A))
def proj(v):return v-A@(c['pin']@v)
def res(z,P):return proj(y-j.pred(z,P,c))
P=14.069;e=.3918;M=(a.jd_tdb(a.REF)-2455911)/(P*365.25)*2*np.pi;al=294.8*.003991/(1+.003991);i=np.deg2rad(88);w=np.deg2rad(205);Om=np.deg2rad(178)
print('null',np.sum(proj(y)**2),flush=True)
for sw in [0,np.pi]:
 for sn in [0,np.pi]:
  z=[np.log(al),e,M,np.cos(i),w+sw,Om+sn];r=res(z,P);print('published geometry w/node flips',sw,sn,'chi',r@r,'ast',r[:n0]@r[:n0],'RV',r[n0:]@r[n0:],flush=True)
# blind ground-RV sinusoidal period grid, no outer published parameters. Fit known inner basis and per-inst offsets.
Ar=A[n0:,6:];Yr=y[n0:];Pinv=np.linalg.pinv(Ar);rr=Yr-Ar@(Pinv@Yr);pgrid=np.geomspace(2,40,250);scores=[]
for p in pgrid:
 ph=2*np.pi*(t-t.mean())/(p*365.25);B=np.c_[np.cos(ph),np.sin(ph)]/err[:,None];B=B-Ar@(Pinv@B);co=np.linalg.lstsq(B,rr,rcond=None)[0];v=rr-B@co;scores.append((float(v@v),p,float(np.linalg.norm(co))))
scores.sort();print('blind circular RV peak',scores[:3],flush=True)
rng=np.random.default_rng(8005)
lb=[np.log(.01),0,-4*np.pi,-.9999,-4*np.pi,-4*np.pi,np.log(1.5)];ub=[np.log(100),.95,4*np.pi,.9999,4*np.pi,4*np.pi,np.log(60)]
def f(x):return res(x[:6],np.exp(x[6]))
pool=[]
for p in [scores[0][1],5.,8.,15.,25.,35.]:
 for ii in range(4):
  al0=max(.02,scores[0][2]*p*c['par']/(2*np.pi*4740.47));pool.append([np.log(al0),rng.uniform(.02,.7),rng.uniform(-np.pi,np.pi),rng.uniform(-.7,.7),rng.uniform(-np.pi,np.pi),rng.uniform(-np.pi,np.pi),np.log(p)])
best=None
for x in pool:
 q=least_squares(f,np.clip(x,np.array(lb)+1e-7,np.array(ub)-1e-7),bounds=(lb,ub),max_nfev=180,xtol=1e-7,ftol=1e-7,gtol=1e-7)
 if best is None or q.fun@q.fun<best.fun@best.fun:
  best=q;z=q.x[:6];P=np.exp(q.x[6]);m=j.mass(np.exp(z[0]),P,c['par'],c['ms']);print('blind best',q.fun@q.fun,'P',P,'mass',m,'alpha',np.exp(z[0]),'e',z[1],'i',np.rad2deg(np.arccos(z[3])),'ast',q.fun[:n0]@q.fun[:n0],flush=True)
z=best.x[:6];P=np.exp(best.x[6]);bb=c['pin']@(y-j.pred(z,P,c));json.dump(dict(chi=float(best.fun@best.fun),P=P,mass=j.mass(np.exp(z[0]),P,c['par'],c['ms']),z=z.tolist(),names=names,linear=bb.tolist(),N=nr,nast=n0),open('HD217107-blind-control-0800.json','w'),indent=2)
