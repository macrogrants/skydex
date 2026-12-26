"""distortion once per camera set-up (focal-plane pixels, work/focal_K.npy) + per exposure a cubic focal plane -> grid (work/geom.json).  Same as geom_fast.py but stores only the coefficients."""
import sys; sys.argv=['x','none']; exec(open('code/native.py').read().split("if __name__=='__main__':")[0])
def terms(u,v): u,v=u/2048,v/2048; return [np.ones_like(u),u,v,u*u,u*v,v*v,u**3,u*u*v,u*v*v,v**3]
foc=[]; out={}; gy,gx=np.meshgrid(np.linspace(0,2050,30).astype(int),np.linspace(0,4095,30).astype(int),indexing='ij'); have=[e for e in EX if os.path.exists(f'{W}/geom/{e}.npy')]
for e in EX:
    h=fits.open(f'{T}/dl/flc/{e}_flc.fits',memmap=True); C=[]; sip=[]
    ws=[WCS(h[k].header,h) for k in (1,4)]; sip=b''.join(w.sip.a.tobytes()+w.sip.b.tobytes()+np.array(w.sip.crpix).tobytes() for w in ws)
    if sip not in foc:
        F=np.lib.format.open_memmap(f'{W}/focal_{len(foc)}.npy','w+','f4',(2,4102,4096))
        for k,w in enumerate(ws):
            for r in range(0,2051,150): n=min(150,2051-r); yy,xx=np.mgrid[r:r+n,0:4096]; u,v=w.pix2foc(xx.ravel().astype(float),yy.ravel().astype(float),0); F[0,2051*k+r:2051*k+r+n]=u.reshape(n,4096); F[1,2051*k+r:2051*k+r+n]=v.reshape(n,4096)
        F.flush(); foc.append(sip); print('distortion table',len(foc)-1,'from',e,flush=True)
    i=foc.index(sip); F=np.load(f'{W}/focal_{i}.npy',mmap_mode='r'); mis=0
    for k,w in enumerate(ws):
        ra,de=w.all_pix2world(gx.ravel(),gy.ravel(),0); X,Y=G.wcs_world2pix(ra,de,0); A=np.stack(terms(np.array(F[0][gy+2051*k,gx]).ravel().astype(float),np.array(F[1][gy+2051*k,gx]).ravel().astype(float)),1)
        for z in (X,Y): c=np.linalg.lstsq(A,z,rcond=None)[0]; mis=max(mis,np.abs(A@c-z).max()); C.append(c.tolist())
    out[e]=dict(focal=i,coef=C,fit=mis); s=''
    if e in have[:2]+have[-2:]:
        z=np.load(f'{W}/geom/{e}.npy',mmap_mode='r'); q=(slice(100,4000,371),slice(5,4090,97)); k=(np.arange(4102)[q[0]]>=2051).astype(int); D=0
        for ch in (0,1): t=terms(np.array(F[0][q])[k==ch].astype(float),np.array(F[1][q])[k==ch].astype(float)); D=max(D,*[np.abs(sum(a*b for a,b in zip(C[2*ch+j],t))-np.array(z[j][q])[k==ch]).max() for j in (0,1)])
        s=f'difference from the exact geometry at most {D:.4f} grid pixels'
    print(e,'cubic fit misses by at most %.5f'%mis,s,flush=True)
json.dump(out,open(W+'/geom.json','w'))
