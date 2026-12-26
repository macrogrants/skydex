# cte.py: do faint sources far from the readout edges lose light in the 2026 data? new flux / UVUDF flux in 0.3 arcsec circles against distance from the readout
from phot import *
C=cat(); al=json.load(open(B+'work/align_final.json')); X0,Y0,NX,NY=G['x0'],G['y0'],G['nx'],G['ny']
s=(C['MAG_F336W']<29)&(C['MAG_F336W']>22)&(C['FLUX_F336W']/C['FLUXERR_F336W']>4); X=C['X'][s]-1; Y=C['Y'][s]-1; mg=C['MAG_F336W'][s]
dist=np.zeros(len(X)); n=np.zeros(len(X))
for e in al:
    for c in (2,1):
        q=apply_tr(np.load(B+f'work/{e}_{c}_pm.npy',mmap_mode='r')[::16,::16],al[e]); from scipy.spatial import cKDTree
        d,i=cKDTree(q.reshape(-1,2)).query(np.c_[X,Y]); j=(i//q.shape[1])*16; k=d<16; dist[k]+=(j if c==2 else 2050-j)[k]; n[k]+=1
dist/=np.maximum(n,1)
T=json.load(open(B+'work/ifnx01mgq.json')); Zn=zp(T['PHOTFLAM'],T['PHOTPLAM']); im=np.load(B+'work/final.npy'); w=np.load(B+'work/final_wht.npy',mmap_mode='r'); wm=np.median(w[::7,::7][w[::7,::7]>.5*np.percentile(w[::7,::7],99)]); deep=np.array(w>.5*wm); m=np.load(B+'work/newmask.npy')
fn=njy(circ(im,deep,X-X0,Y-Y0,10.)[0]-ring(im,deep&~m,X-X0,Y-Y0,25.,50.)[0]*np.pi*100,Zn); an=circ(im,deep,X-X0,Y-Y0,10.)[1]/np.pi/100
hd=fits.getheader(B+'data/uvudf/f336w_drz.fits'); Zo=zp(hd['PHOTFLAM'],hd['PHOTPLAM']); io=fits.getdata(B+'data/uvudf/f336w_drz.fits').astype(np.float32); r=fits.getdata(B+'data/uvudf/f336w_rms.fits'); ok=np.isfinite(r)&(r>0)&(r<.0031); mo=np.load(B+'work/oldmask.npy'); x,y=(X-.5)/2,(Y-.5)/2
fo=njy(circ(io,ok,x,y,5.)[0]-ring(io,ok&~mo,x,y,12.5,25.)[0]*np.pi*25,Zo); ao=circ(io,ok,x,y,5.)[1]/np.pi/25
g=(an>.98)&(ao>.98)&(n>20)&np.isfinite(fn)&np.isfinite(fo); rng=np.random.default_rng(1); out=[]
for lo,hi in ((22,24.5),(24.5,26),(26,27),(27,28),(28,29)):
    for a,b in ((0,700),(700,1400),(1400,2051),(0,2051)):
        k=np.where(g&(mg>=lo)&(mg<hi)&(dist>=a)&(dist<b))[0]
        if len(k)<4: continue
        R=fn[k].sum()/fo[k].sum(); bs=[fn[q].sum()/fo[q].sum() for q in (rng.choice(k,len(k)) for _ in range(500))]; print(f'mag {lo}-{hi} distance {a}-{b}: n {len(k)}, new/old light {R:.3f} +- {np.std(bs):.3f}, mean new flux {fn[k].mean():.1f} nJy')
names,gx,gy=gal(); al1=list(al)[0]
print('distance of the galaxies from the readout (pixels, mean over exposures):')
dg=np.zeros(10); ng=np.zeros(10)
for e in al:
    for c in (2,1):
        q=apply_tr(np.load(B+f'work/{e}_{c}_pm.npy',mmap_mode='r')[::16,::16],al[e]); d,i=cKDTree(q.reshape(-1,2)).query(np.c_[gx,gy]); j=(i//q.shape[1])*16; k=d<16; dg[k]+=(j if c==2 else 2050-j)[k]; ng[k]+=1
print({a:(round(x/max(y,1)),int(y)) for a,x,y in zip(names,dg,ng)})
