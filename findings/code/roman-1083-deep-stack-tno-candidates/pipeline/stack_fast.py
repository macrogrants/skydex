#!/usr/bin/env python
"""Stage 3: shift-and-stack of matched-filtered difference frames over the rate grid.
usage: stack.py wfi05 real|shuffle|reverse
Writes <det>/<mode>_best.npz (max S/N over nodes, node index, flux) and <mode>_peaks.csv"""
import sys, time
from common import *
from scipy.ndimage import maximum_filter
det=sys.argv[1]; mode=sys.argv[2]
W=wdir(det); F,tm=frames(det); n=len(F)
G=json.load(open(W+'/geom.json')); J=np.array(G['J']); curv=np.load(W+'/curv.npy')
t=F.t_h.values.copy()
nodes=node_grid(extra=(mode=='real'))
if mode=='reverse': nodes=-nodes
if os.environ.get('NODEMAX'): nodes=nodes[:int(os.environ['NODEMAX'])]
if mode=='shuffle':
    p=np.random.default_rng(7).permutation(n); t=t[p]; curv=curv[p]
# optional: combine consecutive same-filter frames in groups of GRP (env), times averaged
GRP=int(os.environ.get('GRP','1'))
filt=F['filter'].values
groups=[]; cur=[]
for i in range(n):
    if cur and (len(cur)>=GRP or filt[i]!=filt[cur[0]] or abs(F.t_h.values[i]-F.t_h.values[cur[-1]])>0.2): groups.append(cur); cur=[]
    cur.append(i)
groups.append(cur)
tg=np.array([t[g].mean() for g in groups]); cg=np.array([curv[g].mean(0) for g in groups])
off=np.rint(np.einsum('ij,knj->kni',J,nodes[:,None,:]*tg[None,:,None]+cg[None,:,:])).astype(int)  # (node,frame,2) binned px (x,y)
np.save(W+f'/{mode}_nodes.npy',nodes)
A=np.load(W+'/A.npy',mmap_mode='r'); B=np.load(W+'/B.npy',mmap_mode='r')
bmed=np.array([np.median(B[i,::16,::16]) for i in range(n)]); Bfull=bmed.sum()
M=int(np.abs(off[...,1]).max())+1
print(mode,'nodes',len(nodes),'max shift',np.abs(off).max(),'M',M,time.ctime(),flush=True)
best=np.full((NB,NB),-np.inf,np.float32); bidx=np.zeros((NB,NB),np.int32); bflux=np.zeros((NB,NB),np.float32); bcov=np.zeros((NB,NB),np.float32)
step=192
for y0 in range(0,NB,step):
    y1=min(NB,y0+step); h=y1-y0
    r0=max(0,y0-M); r1=min(NB,y1+M)
    As=np.stack([np.array(A[g,r0:r1]).sum(0) for g in groups]); Bs=np.stack([np.array(B[g,r0:r1]).sum(0) for g in groups])
    for k in range(len(nodes)):
        SA=np.zeros((h,NB),np.float32); SB=np.zeros((h,NB),np.float32)
        for i in range(len(groups)):
            dx,dy=off[k,i]
            sy0=y0+dy; sy1=y1+dy
            oy0=max(0,-sy0+max(sy0,0)) if False else max(0,0-sy0); oy1=h-max(0,sy1-NB)
            if oy1<=oy0: continue
            ox0=max(0,-dx); ox1=NB-max(0,dx)
            if ox1<=ox0: continue
            ys=slice(y0+oy0+dy-r0,y0+oy1+dy-r0); xs=slice(ox0+dx,ox1+dx)
            SA[oy0:oy1,ox0:ox1]+=As[i,ys,xs]; SB[oy0:oy1,ox0:ox1]+=Bs[i,ys,xs]
        ok=SB>0.4*Bfull
        snr=np.where(ok,SA/np.sqrt(np.maximum(SB,1e-30)),-np.inf)
        upd=snr>best[y0:y1]
        best[y0:y1][upd]=snr[upd]; bidx[y0:y1][upd]=k
        bflux[y0:y1][upd]=(SA/np.maximum(SB,1e-30))[upd]; bcov[y0:y1][upd]=(SB/Bfull)[upd]
    print('strip',y0,time.ctime(),flush=True)
np.savez(W+f'/{mode}_best.npz',best=best,bidx=bidx,bflux=bflux,bcov=bcov)
bb=np.where(np.isfinite(best),best,-10)
pk=(bb==maximum_filter(bb,size=7))&(bb>=4.5)
yy,xx=np.nonzero(pk)
P=pd.DataFrame(dict(x=xx,y=yy,snr=bb[yy,xx],node=bidx[yy,xx],vx=nodes[bidx[yy,xx],0],vy=nodes[bidx[yy,xx],1],flux=bflux[yy,xx],cov=bcov[yy,xx]))
P.sort_values('snr',ascending=False).to_csv(W+f'/{mode}_peaks.csv',index=False)
open(W+f'/{mode.upper()}DONE','w').write(time.ctime())
print('DONE',mode,len(P),time.ctime())
