"""Light that sits off the JWST centre by a DIFFERENT amount in each galaxy: (a) apertures on the MUSE catalogue places, (b) best place within 0.3 arcsec of each centre, both against blank places and against the first reduction's planted sources treated the same way."""
import numpy as np, json, csv
S='WORK/second'; Z=np.load(S+'/targets.npz'); NM=json.load(open(S+'/names.json')); rng=np.random.default_rng(12); cd=np.cos(np.radians(-27.7833)); px=.04; N=4700
from scipy.spatial import cKDTree
ZP=-2.5*np.log10(1.29251105e-18)-21.1-5*np.log10(3354.57)+18.692; FL=10**(-.4*(28.52-ZP)); EE={.15:.775,.2:.82,.3:.86,.5:.92}
z=np.load(S+'/../out/native_main.npz'); I=np.nan_to_num(z['m']); W=z['w']; W=W/np.nanpercentile(W[1500:3200:4,1500:3200:4],98); del z
xy=Z['xy']; pos=np.c_[N/2-.5-xy[:,0]/px,N/2-.5+xy[:,1]/px]; ten=pos[slice(*NM['grid'])].reshape(10,25,2)[:,12]; use=[1,2,3,5,6,7,8,9]
mu=[l.split('\t') for l in open(S+'/dl/muse_ten.tsv')]; mu={int(l[2]):(float(l[3]),float(l[4])) for l in mu}; ids=[3089,837,3281,3739,7974,8138,8462,8163,6326,3930]
off=Z['off']; m=np.array([[(mu[i][0]-53.1606)*cd*3600+off[0],(mu[i][1]+27.7833)*3600+off[1]] for i in ids]); t0=xy[slice(*NM['grid'])].reshape(10,25,2)[:,12]
print('MUSE (rounded to 0.36 arcsec steps) minus centre used, arcsec E,N:',{f'G{k+1}':tuple((m[k]-t0[k]).round(2)) for k in range(10)}); mp=np.c_[N/2-.5-m[:,0]/px,N/2-.5+m[:,1]/px]
sub=(np.arange(5)-2)/5
def ker(r,fx,fy,h):
    yy,xx=np.mgrid[-h:h+1,-h:h+1]; f=0
    for a in sub:
        for b in sub: f=f+(np.hypot(xx+a-fx,yy+b-fy)<r/px)
    return f/25
def ap(J,p,r):
    h=int(r/px)+2; o=np.full(len(p),np.nan)
    for i,(x,y) in enumerate(p):
        X,Y=int(round(x)),int(round(y))
        if X-h<0 or Y-h<0 or X+h>=N or Y+h>=N: continue
        if W[Y-h:Y+h+1,X-h:X+h+1].min()<.4: continue
        o[i]=(ker(r,x-X,y-Y,h)*J[Y-h:Y+h+1,X-h:X+h+1]).sum()
    return o
B=pos[slice(*NM['blank'])]; G=[(a*.05/px,b*.05/px) for a in range(-6,7) for b in range(-6,7) if np.hypot(a,b)<=6]; G=np.array(G)
PX=np.load(S+'/../out/plant_xy.npy'); d,_=cKDTree(pos[NM['ref'][0]:]).query(PX); Ip=np.nan_to_num(np.load(S+'/../out/native_plant.npz')['m'])
for r in (.15,.2,.3,.5):
    v=ap(I,B,r); ok=np.isfinite(v); BB=B[ok]; v=v[ok]; T=cKDTree(BB); sky=lambda p,skip=0:np.median(v[T.query(p,k=40+skip)[1][:,skip:]],1); d0=v-sky(BB,1); med=np.median(d0); s=1.4826*np.median(abs(d0-med)); good=abs(d0-med)<5*s; q=FL*EE[r]
    a=ap(I,mp,r)-sky(mp)-med; c=ap(I,ten,r)-sky(ten)-med; bs=rng.choice(d0[good],(40000,8)).mean(1)-med; e=bs.std()
    print(f'r={r}: at the centres used {c[use].mean()/q:+.2f} +- {e/q:.2f} of the claim; at the MUSE places {a[use].mean()/q:+.2f} +- {e/q:.2f}',' '.join(f'G{k+1} {a[k]/q:+.2f}' for k in use))
    if r in (.15,.3):
        big=lambda J,p,sk:np.nanmax([ap(J,p+g,r) for g in G],0)-sk-med
        sel=rng.choice(np.where(good)[0],700,replace=False); mb=big(I,BB[sel],sky(BB[sel],1)); mt=big(I,ten[use],sky(ten[use])); k=rng.choice(len(PX),250,replace=False); jit=rng.uniform(-1,1,(250,2))*.2/px; pl=big(Ip,PX[k]+jit,sky(PX[k])); pl=pl[np.isfinite(pl)]; mb=mb[np.isfinite(mb)]; pl=pl[abs(pl-np.median(pl))<6*1.4826*np.median(abs(pl-np.median(pl)))]
        b0=rng.choice(mb,(40000,8)).mean(1); b1=rng.choice(pl,(40000,8)).mean(1); x=mt.mean(); print(f'   best place within 0.3 arcsec, galaxy by galaxy: ours {x/q:.2f}; blank {b0.mean()/q:.2f} +- {b0.std()/q:.2f} (share above ours {np.mean(b0>x):.1%}); with a planted 28.52 mag source within 0.2 arcsec {b1.mean()/q:.2f} +- {b1.std()/q:.2f} (share below ours {np.mean(b1<x):.3%}, {(b1.mean()-x)/b1.std():.1f} sigma)',flush=True)
print('OFFS-DONE')
