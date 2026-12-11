#!/usr/bin/env python
"""Stamps: for each candidate (and test objects), S/N stack along its rate (all frames, and three time thirds),
plus the static coadd of the field (template) for context. usage: stamps.py wfi05 [candidates.csv]"""
import sys
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
det=sys.argv[1]; W=wdir(det); F,tm=frames(det); n=len(F); t=F.t_h.values
G=json.load(open(W+'/geom.json')); J=np.array(G['J']); curv=np.load(W+'/curv.npy')
A=np.load(W+'/A.npy',mmap_mode='r'); B=np.load(W+'/B.npy',mmap_mode='r')
Fm=np.load(W+'/F.npy',mmap_mode='r') if os.path.exists(W+'/F.npy') else None
C=pd.read_csv(sys.argv[2] if len(sys.argv)>2 else W+'/candidates.csv')
os.makedirs(W+'/stamps',exist_ok=True); os.makedirs('/workspace/roman-deep/stamps',exist_ok=True)
h=20
def stack(x,y,v,sel):
    SA=np.zeros((2*h+1,2*h+1)); SB=np.zeros_like(SA)
    for i in np.where(sel)[0]:
        o=np.rint(J@(np.array(v)*t[i]+curv[i])).astype(int); xi=int(round(x))+o[0]; yi=int(round(y))+o[1]
        if h<=xi<NB-h and h<=yi<NB-h:
            SA+=A[i,yi-h:yi+h+1,xi-h:xi+h+1]; SB+=B[i,yi-h:yi+h+1,xi-h:xi+h+1]
    return np.where(SB>0,SA/np.sqrt(np.maximum(SB,1e-30)),0)
for r in C.itertuples():
    name=getattr(r,'name',None) or f'{det}_x{int(r.x)}_y{int(r.y)}'
    v=(r.vx,r.vy); T3=np.array_split(np.arange(n),3)
    pans=[('stack S/N %.1f'%getattr(r,'snr',0),stack(r.x,r.y,v,np.ones(n,bool)))]
    for k,ix in enumerate(T3):
        m=np.zeros(n,bool); m[ix]=True; pans.append((f'third {k+1}',stack(r.x,r.y,v,m)))
    pans.append(('static (rate 0)',stack(r.x,r.y,(0,0),np.ones(n,bool))))
    if Fm is not None:
        xi,yi=int(round(r.x)),int(round(r.y))
        if h<=xi<NB-h and h<=yi<NB-h:
            img=np.nanmedian(np.array(Fm[::8,yi-h:yi+h+1,xi-h:xi+h+1]),axis=0); pans.append(('field (median)',img))
    fig,ax=plt.subplots(1,len(pans),figsize=(2.2*len(pans),2.6))
    for a,(ti,im) in zip(ax,pans):
        if ti.startswith('field'):
            lo,hi=np.nanpercentile(im,[5,99.5]); a.imshow(im,origin='lower',cmap='gray',vmin=lo,vmax=hi)
        else: a.imshow(im,origin='lower',cmap='gray',vmin=-3,vmax=max(6,float(np.nanmax(im[h-2:h+3,h-2:h+3]))))
        a.set_title(ti,fontsize=7); a.set_xticks([]); a.set_yticks([])
    fig.suptitle(f"{name}  rate ({r.vx:+.3f},{r.vy:+.3f})\"/hr  9\"x9\"",fontsize=8)
    fig.tight_layout(); p=f'/workspace/roman-deep/stamps/{name}.png'; fig.savefig(p,dpi=70); plt.close(fig)
    print(p)
