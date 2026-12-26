# planted point sources, put into the flc pixels (electrons) before anything else is done to them
from lib import *
def psf_lib():
    d=fits.open(B+'data/psf/F336W.fits',output_verify='silentfix')[0].data.astype(float); d[d<=-.05]=0; return d.reshape(8,7,101,101)
PX=np.array([0,682,1365,2048,2731,3413,4096.]); PY={2:np.array([0,682,1365,2048.]),1:np.array([2049,2731,3413,4096.])}
EE={2:0.8398,1:0.8164}     # light inside 0.20 arcsec (STScI table 2021, UVIS2 and UVIS1), where the library profile is normalised to 1 (5 pixels = 0.198 arcsec)
AL=json.load(open(B+'work/align_final.json')) if os.path.exists(B+'work/align_final.json') else None
def add_sources(d,e,c,pm,T,Z):
    if e not in AL: return d
    lib=psf_lib(); P=np.load(B+'work/plant.npz'); q=np.load(B+f'work/{e}_{c}_pm.npy'); q=apply_tr(q,AL[e]); ny,nx=d.shape; d=d.copy(); n=0; rng=np.random.default_rng(abs(hash((int(e[4:6],36),c,int(e[6:8],36))))%2**32); tot=0
    co=q[::32,::32]
    for X,Y,mag in zip(P['x'],P['y'],P['mag']):
        r=(co[...,0]-X)**2+(co[...,1]-Y)**2; j,i=np.unravel_index(r.argmin(),r.shape); y,x=float(j*32),float(i*32)
        for _ in range(8):
            a,b=int(np.clip(round(y),1,ny-2)),int(np.clip(round(x),1,nx-2)); J=np.array([[(q[a,b+1,0]-q[a,b-1,0])/2,(q[a+1,b,0]-q[a-1,b,0])/2],[(q[a,b+1,1]-q[a,b-1,1])/2,(q[a+1,b,1]-q[a-1,b,1])/2]])
            s=np.linalg.solve(J,[X-q[a,b,0],Y-q[a,b,1]]); x2,y2=b+s[0],a+s[1]; done=abs(x2-x)+abs(y2-y)<1e-3; x,y=float(np.clip(x2,-30,nx+30)),float(np.clip(y2,-30,ny+30))
            if done: break
        if not(-12<x<nx+11 and -12<y<ny+11): continue
        pam=abs(np.linalg.det(J))*RATIO**2; yd=y+(2051 if c==1 else 0)
        u=np.clip(np.searchsorted(PX,x)-1,0,5); fu=np.clip((x-PX[u])/(PX[u+1]-PX[u]),0,1); V=PY[c]; v=np.clip(np.searchsorted(V,yd)-1,0,2); fv=np.clip((yd-V[v])/(V[v+1]-V[v]),0,1); k=v+(4 if c==1 else 0)
        p=(lib[k,u]*(1-fu)+lib[k,u+1]*fu)*(1-fv)+(lib[k+1,u]*(1-fu)+lib[k+1,u+1]*fu)*fv
        x0,y0=int(round(x)),int(round(y)); yy=np.arange(max(0,y0-11),min(ny,y0+12)); xx=np.arange(max(0,x0-11),min(nx,x0+12))
        if len(yy)==0 or len(xx)==0: continue
        sy,sx=(yy-y)*4+50,(xx-x)*4+50; a=np.clip(sy.astype(int),0,99); b=np.clip(sx.astype(int),0,99); fy=np.clip(sy-a,0,1)[:,None]; fx=np.clip(sx-b,0,1)[None]
        m=p[a][:,b]*(1-fy)*(1-fx)+p[a+1][:,b]*fy*(1-fx)+p[a][:,b+1]*(1-fy)*fx+p[a+1][:,b+1]*fy*fx
        m=m*EE[c]*10**(-.4*(mag-Z))*T/pam; d[yy[0]:yy[-1]+1,xx[0]:xx[-1]+1]+=rng.poisson(np.maximum(m,0)); n+=1; tot+=m.sum()
    print(e,c,'planted',n,'mean electrons',round(tot/max(n,1),1),flush=True); return d.astype(np.float32)
