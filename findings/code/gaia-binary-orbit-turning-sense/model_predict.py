"""usage: model_predict.py real | false
Wrote the frozen predictions before any sealed direction is read.
  data/PREDICTION_dr3.csv        hold-out 1: lean of real DR3 orbits per DR3 step: model T (primary), without the RUWE cut, size-only (pilot), and the DR4 lean copied at the same periods
  data/PREDICTION_dr3_false.csv  hold-out 2a: lean of false DR3 orbits per step from the scan-angle simulation, four error shapes
  data/PREDICTION_poor.csv       DR4 OrbitalPoorlyConstrained (a0/err < 5) per step, model T with ESA's cuts for that class
DR3 orbit counts and errors are used (weights inside merged steps); DR3 directions are not."""
import os,glob,numpy as np,pandas as pd; from model_cuts import load,cuts,lean,observed,D
DE=np.array([100,147,200,250,280,310,330,345,385,400,420,450,490,540,600,660,700,760,860,1000.]); PE=np.array([365,374,385,400,450,540,660,700,760,860,1000.]); FE=np.array([32,46,68,100,147,215,330.])
def merged(z,w,N,edges):
    """model lean in merged steps; rows of each fine sub-step are weighted so that it carries its observed number of orbits N"""
    E=z['edges']; R=[]; ps=np.bincount(z['step'],w.sum(1),len(E)-1)
    ww=w*(np.where(ps>0,N/np.maximum(ps,1e-9),0))[z['step']][:,None]
    for a,b in zip(edges[:-1],edges[1:]): ix=[i for i in range(len(E)-1) if E[i]>=a-1e-6 and E[i+1]<=b+1e-6]; R.append(lean(ww,z,ix)[:2])
    return np.array(R)
if __name__=='__main__':
  import sys
  if sys.argv[1]=='real':
    z=load('dr3'); c,Sa,Sp,ee,ei,ru=cuts(z,'dr3'); fin=np.isfinite(Sa).all(1)[:,None]; al=np.logical_and.reduce(list(c.values()))&fin; nr=c['a0']&c['plx']&c['ecc']&fin
    o=pd.read_parquet(D+'dr3_open.parquet',columns=['nss_solution_type','period','significance']); o=o[o.nss_solution_type.isin(['Orbital','AstroSpectroSB1'])]; E=z['edges']; N=np.histogram(o.period,E)[0].astype(float); st=np.digitize(o.period,E)-1; th=np.maximum(5,158/np.sqrt(o.period))
    k=np.array([np.log(((o.significance>th)&(st==i)).sum()/max(((o.significance>1.6*th)&(st==i)).sum(),1))/np.log(1.6) for i in range(len(E)-1)]); gs=np.nan_to_num(z['g'][:,:,1].astype(float)); wz=np.where(gs>0,np.maximum(gs,1e-9)**-(k[z['step']][:,None]),0)
    T=merged(z,al.astype(float),N,DE); T2=merged(z,nr.astype(float),N,DE); S=merged(z,wz,N,DE); C=observed(DE)
    pd.DataFrame(dict(lo=DE[:-1],hi=DE[1:],n_dr3=np.histogram(o.period,DE)[0],modelT=T[:,0],modelT_err=T[:,1],modelT_noruwe=T2[:,0],size_only=S[:,0],size_err=S[:,1],dr4_copy=C[:,0],dr4_copy_err=C[:,1])).round(5).to_csv(D+'PREDICTION_dr3.csv',index=False)
    print(pd.read_csv(D+'PREDICTION_dr3.csv').to_string()); dens=lambda x:x/np.diff(E)
    print('completeness check (no directions): DR3 orbits per day of period against the model share passing, both relative to 490-540 d'); j=list(E).index(490); f=np.array([lean(al.astype(float),z,i)[2] for i in range(len(E)-1)])
    for i in range(3,len(E)-3): print('%4d-%4d  data %.3f  model %.3f'%(E[i],E[i+1],dens(N)[i]/dens(N)[j],f[i]/f[j]))
  else:
    Z=[np.load(q) for q in sorted(glob.glob(D+"false_dr3_*.npz"))]; out=np.concatenate([q['out'] for q in Z]); b=np.concatenate([q['b'] for q in Z]); P=1/out[:,:,1]; s=out[:,:,3]/out[:,:,4]; det=s>np.maximum(5,158/np.sqrt(P)); sg=np.sign(out[:,:,2]); R=[]
    for lo,hi in zip(FE[:-1],FE[1:]):
        r=[lo,hi]
        for h in range(4):
            q=det[:,h]&(P[:,h]>=lo)&(P[:,h]<hi); x,y=sg[q&(b>0),h],sg[q&(b<0),h]; r+=[len(x)+len(y),(x.mean()-y.mean())/2 if min(len(x),len(y))>7 else np.nan,.5*np.sqrt((1-x.mean()**2+.01)/len(x)+(1-y.mean()**2+.01)/len(y)) if min(len(x),len(y))>7 else np.nan]
        R.append(r)
    pd.DataFrame(R,columns=['lo','hi']+[f'{a}_{n}' for n in ('3psi','5psi','double','mix') for a in ('n','A','e')]).round(4).to_csv(D+'PREDICTION_dr3_false.csv',index=False); print(pd.read_csv(D+'PREDICTION_dr3_false.csv').to_string())
  if sys.argv[1]=='real':
    z=load('dr4'); c,Sa,Sp,ee,ei,ru=cuts(z,'dr4'); fin=np.isfinite(Sa).all(1)[:,None]; p=(Sa<=5)&(Sp>np.maximum(15,1500/z['P'].astype(float)**(2/3))[:,None])&(ee<=.5)&fin; X=merged(z,p.astype(float),np.ones(len(z['edges'])-1)*np.diff(z['edges']),PE)
    pd.DataFrame(dict(lo=PE[:-1],hi=PE[1:],A=X[:,0],err=X[:,1])).round(5).to_csv(D+'PREDICTION_poor.csv',index=False); print(pd.read_csv(D+'PREDICTION_poor.csv').to_string())
