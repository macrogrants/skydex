"""PAIR test: is the claimed [O II] a strong line of a galaxy at another redshift? For each reading (H-alpha, [N II] 6585, [O III] 5008, [O III] 4960, H-beta) the S/N of the partner lines is read from (flux - Redrock model), matched filter, noise scaled to the local scatter, +-150 km/s; partners within 250 km/s of a line of the published foreground galaxy are not used; readings that lack a partner that must be there are vetoed (4960 needs 5008; [N II] needs H-alpha; H-beta needs H-alpha if in range, 5008 with S/N>12 needs 4960).
Control with the real spectrum and the real claimed line: the same test with scrambled partner patterns (every partner rest wavelength multiplied by its own random factor 0.96-1.04, at least 0.6% away from 1), NS draws per row.
usage: pair.py i -> data/shards/pair_i.csv (draw 0 = real pattern)"""
import sys,os; os.environ['OMP_NUM_THREADS']='1'; sys.path.insert(0,'scripts')
from lib import *
RD={'Ha':6564.6,'[OIII]5008':5008.2,'[NII]6585':6585.3,'[OIII]4960':4960.3,'Hb':4862.7}; PN=('[OII]','[NeIII]3870','Hg','Hb','[OIII]4960','[OIII]5008','Ha','[NII]6585','[SII]6718','[SII]6733'); NEED={'[OIII]4960':'[OIII]5008','[NII]6585':'Ha','Hb':'Ha'}; NS=10
def sn(p,L):
    m=abs(p['w']-L)<12
    if L<3680 or L>9760 or m.sum()<10 or (p['iv'][m]>0).mean()<.7: return None
    return at(p,L,'sa',150.)
def test(p,lam,zf,fac):
    fg=[l*(1+zf) for l in ALLF.values()]; sc=sn(p,lam); best=dict(n4=0,n3=0,score=0.,rd='',zt=np.nan,ln='')
    for n,L in RD.items():
        zt=lam/L-1
        if zt<.0005 or near(1+zt,1+zf,500): continue
        q={}; raw={}
        for a in PN:
            x=M[a]*fac.get(a,1.)*(1+zt)
            if abs(x/lam-1)*C<300: continue
            s=sn(p,x); raw[a]=s
            if s is not None and not any(near(x,f,250) for f in fg): q[a]=s
        nd=NEED.get(n)
        if nd and raw.get(nd) is not None and raw[nd]<(4 if n!='[NII]6585' else 3): continue
        if n=='[OIII]5008' and sc is not None and sc>12 and raw.get('[OIII]4960') is not None and raw['[OIII]4960']<2.5: continue
        n4=sum(v>=4 for v in q.values()); n3=sum(v>=3 for v in q.values()); s=sum(min(v,8)**2 for v in q.values() if v>=3)
        if s>best['score']: best=dict(n4=n4,n3=n3,score=s,rd=n,zt=zt,ln=' '.join(f'{a}:{v:.1f}' for a,v in q.items() if v>=3))
    return best,sc
if __name__=='__main__':
    sh=int(sys.argv[1]); k,S=load(f'data/shard_{sh}'); T=[]; import time; t0=time.time()
    for t in S:
        q,w,fl,iv,mo,z1=S[t]; r=k.loc[t]; p=prep(w,fl,iv,mo); lam=OII*(1+r.BGRND_Z); rng=np.random.default_rng(int(t)%2**32)
        pc=[n for n in ('[NeIII]3870','Hg','Hb','[OIII]4960','[OIII]5008') if (s:=sn(p,M[n]*(1+r.BGRND_Z))) is not None and s>=4 and not any(near(M[n]*(1+r.BGRND_Z),l*(1+r.Z),250) for l in ALLF.values())]
        for d in range(NS+1):
            fac={}
            if d: 
                for a in PN: u=rng.uniform(.006,.04)*rng.choice([-1,1]); fac[a]=1+u
            b,sc=test(p,lam,r.Z,fac); T.append(dict(TARGETID=t,draw=d,sc=sc,pub=' '.join(pc),npub=len(pc),**b))
    d=pd.DataFrame(T); d.to_csv(f'data/shards/pair_{sh}.csv',index=False); print(sh,len(S),round(time.time()-t0),'s')
