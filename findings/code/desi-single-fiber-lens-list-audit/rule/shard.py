"""One share of the DR1 run with the frozen rules (lib.classify, refit.job, both.job unchanged): real claims, shuffled claims, both-galaxies test. usage: shard.py N i -> data/shards/{class,refit,both,ctl11,ctl12}_i.csv"""
import sys,os; os.environ['OMP_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'; sys.path.insert(0,'scripts')
from lib import *
import refit as R, both as B, time, glob
N,sh=int(sys.argv[1]),int(sys.argv[2]); D=f'data/shard_{sh}'; os.makedirs(D,exist_ok=True); os.makedirs('data/shards',exist_ok=True)
for f in sorted(glob.glob('data/spec/chunk_*.npz'))[sh::N]:
    g=D+'/'+os.path.basename(f)
    if not os.path.exists(g): os.symlink(os.path.abspath(f),g)
k,S=load(D); rest=set(map(int,open('data/ids_rest.txt').read().split())); kn=set(map(int,open('data/ids_known.txt').read().split())); I=list(S); t0=time.time(); print(len(I),'spectra',flush=True)
# shuffled claims: permutation of the claimed background redshifts among the untouched rows of the whole list
u=k.loc[[t for t in k.index if t in rest]]; CT={}
for s in (11,12): b=u.BGRND_Z.values[np.random.default_rng(s).permutation(len(u))]; CT[s]=dict(zip(u.index,b))
okc=lambda t,b:(b>k.loc[t].Z+.03)&(abs(b-k.loc[t].BGRND_Z)>.003)
def raw(w,fl,iv,lam):
    m=(abs(w-lam)<40)&(iv>0); c=m&(abs(w-lam)>10); sn=np.nan
    if c.sum()>20:
        pf=np.polyfit(w[c]-lam,fl[c],1,w=np.sqrt(iv[c])); r=fl[m]-np.polyval(pf,w[m]-lam); v=iv[m]; e=np.sqrt(np.median((fl[c]-np.polyval(pf,w[c]-lam))**2*iv[c])/.4549); sn=-99
        for sg in (1.5,2.5,4.):
            for d in np.arange(-3,3.1,.8): g=np.exp(-.5*((w[m]-lam-d)/sg)**2); sn=max(sn,(r*g*v).sum()/np.sqrt((g*g*v).sum())/max(e,1.))
    return sn
C=[]
for t in I:
    q,w,fl,iv,mo,z1=S[t]; r=k.loc[t]; p=prep(w,fl,iv,mo); o=classify(p,r.Z,r.BGRND_Z); un=classify(p,r.Z,r.BGRND_Z,ordered=False)['cls']; sc={f'sh{s}':(classify(p,r.Z,CT[s][t])['cls'] if t in CT[s] and okc(t,CT[s][t]) else '') for s in CT}
    C.append(dict(TARGETID=t,NAME=r.NAME,Z=r.Z,zdr1=z1,ZB=r.BGRND_Z,P=r.LENS_PROBABILITY,win=r.win,blind=t in rest,known=t in kn,unordered=un,sn_raw=raw(w,fl,iv,OII*(1+r.BGRND_Z)),**sc,**o))
pd.DataFrame(C).to_csv(f'data/shards/class_{sh}.csv',index=False); print('class',round(time.time()-t0),'s',flush=True)
F=pd.DataFrame([R.job((t,*S[t][1:4],k.loc[t].Z,k.loc[t].BGRND_Z,0.)) for t in I]); F.to_csv(f'data/shards/refit_{sh}.csv',index=False); print('refit',round(time.time()-t0),'s',flush=True)
g=F[F.dchi>25]; X=[dict(kind='flag',**B.job((t,*S[t][1:4],k.loc[t].Z,z,rc))) for t,z,rc in zip(g.TARGETID,g.zt,g.rchi)]
u=F[F.dchi<=25].sample(min(25,len(F)),random_state=1); X+=[dict(kind='control',**B.job((t,*S[t][1:4],k.loc[t].Z,k.loc[t].BGRND_Z,rc))) for t,rc in zip(u.TARGETID,u.rchi)]   # positive control: unflagged rows, must show the published galaxy
pd.DataFrame(X).to_csv(f'data/shards/both_{sh}.csv',index=False); print('both',round(time.time()-t0),'s',flush=True)
for s in CT:
    J=[t for t in I if t in CT[s] and okc(t,CT[s][t])]; d=pd.DataFrame([R.job((t,*S[t][1:4],k.loc[t].Z,CT[s][t],k.loc[t].BGRND_Z)) for t in J]); d.to_csv(f'data/shards/ctl{s}_{sh}.csv',index=False); print('ctl',s,len(d),round(time.time()-t0),'s',flush=True)
print('done')
