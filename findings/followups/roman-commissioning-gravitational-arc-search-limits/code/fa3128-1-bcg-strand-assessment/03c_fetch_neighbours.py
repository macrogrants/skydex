import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, re, json
import numpy as np
sys.path.insert(0,"code/muse_bcglens")
import l3io
RA0,DEC0=52.7352,-52.4706
BCG=(52.737216,-52.470283)
HALF_AS=55.0
VIS={"f213":"01001001003001","f062":"01001001004001","f106":"01001001005001","f158":"01001001006001","f146":"01001001007001"}
CELLS=["054m53x62y39","054m53x62y40","054m53x63y39"]
def parse_wcsinfo(y):
    i=y.find("\n    wcsinfo:"); seg=y[i:i+4000]
    def f(name):
        m=re.search(rf"\b{name}: ([-+0-9.eE]+)",seg); return float(m.group(1))
    m=re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]",seg)
    pc=np.array([[float(v) for v in m.group(1).split(",")],[float(v) for v in m.group(2).split(",")]])
    return f("ra_ref"),f("dec_ref"),f("x_ref"),f("y_ref"),f("pixel_scale_ref"),pc
def world2pix(ra,dec,W):
    ra0,dec0,xr,yr,ps,pc=W; d0=np.radians(dec0); cd=np.radians(ps)
    r=np.radians(np.atleast_1d(ra).astype(float)); d=np.radians(np.atleast_1d(dec).astype(float))
    dra=(r-np.radians(ra0)+np.pi)%(2*np.pi)-np.pi
    den=np.sin(d)*np.sin(d0)+np.cos(d)*np.cos(d0)*np.cos(dra)
    xi=np.cos(d)*np.sin(dra)/den; eta=(np.sin(d)*np.cos(d0)-np.cos(d)*np.sin(d0)*np.cos(dra))/den
    u=np.linalg.inv(pc)@np.vstack([xi/cd,eta/cd])
    return u[0]+xr,u[1]+yr
def pix2sky_jac(x,y,W):
    def pw(xx,yy):
        ra00,dec00,xr,yr,ps,pc=W; d0=np.radians(dec00); cd=np.radians(ps)
        u=pc@np.vstack([np.atleast_1d(xx)-xr,np.atleast_1d(yy)-yr])
        xi,eta=cd*u[0],cd*u[1]; rho=np.hypot(xi,eta); c=np.arctan(rho)
        dec=np.arcsin(np.cos(c)*np.sin(d0)+np.where(rho>0,eta*np.sin(c)*np.cos(d0)/np.maximum(rho,1e-30),0))
        ra=np.radians(ra00)+np.arctan2(xi*np.sin(c),rho*np.cos(d0)*np.cos(c)-eta*np.sin(d0)*np.sin(c))
        return np.degrees(ra)%360,np.degrees(dec)
    ra_a,dec_a=[float(np.atleast_1d(v)[0]) for v in pw([x],[y])]
    ra_b,dec_b=[float(np.atleast_1d(v)[0]) for v in pw([x+10],[y])]
    ra_c,dec_c=[float(np.atleast_1d(v)[0]) for v in pw([x],[y+10])]
    cd0=np.cos(np.radians(dec_a))
    J=np.array([[(ra_b-ra_a)*cd0*3600/10,(ra_c-ra_a)*cd0*3600/10],
                [(dec_b-dec_a)*3600/10,(dec_c-dec_a)*3600/10]])
    return (ra_a,dec_a),J

meta_all={}
for cell in CELLS:
    for filt,vis in VIS.items():
        key=f"roman/public/1061/L3/r01061_p_v{vis}_{cell}_{filt}_coadd.asdf"
        ytxt,offs,fb,size=l3io.header(key); W=parse_wcsinfo(ytxt); mb=l3io.meta_bits(ytxt)
        bx,by=world2pix([BCG[0]],[BCG[1]],W); bx,by=float(bx[0]),float(by[0])
        rx,ry=world2pix([RA0],[DEC0],W); rx,ry=float(rx[0]),float(ry[0])
        pix_as=float(W[4])*3600; half=int(HALF_AS/pix_as)
        x0,x1=int(round(bx))-half,int(round(bx))+half; y0,y1=int(round(by))-half,int(round(by))+half
        print(cell,filt,"BCG pix",bx,by,"RA0 pix",rx,ry,"bounds",x0,x1,y0,y1,flush=True)
        img=l3io.read_array(key,"data",hdr=(ytxt,offs,fb,size)).astype(np.float32)
        stamp=np.full((y1-y0+1,x1-x0+1),np.nan,dtype=np.float32)
        sx0,sx1=max(x0,0),min(x1,img.shape[1]-1); sy0,sy1=max(y0,0),min(y1,img.shape[0]-1)
        stamp[sy0-y0:sy1-y0+1,sx0-x0:sx1-x0+1]=img[sy0:sy1+1,sx0:sx1+1]
        del img
        (ra_a,dec_a),J=pix2sky_jac(x0,y0,W)
        fn=f"work/muse_bcglens/stamps/stamp_{filt}_{cell}.npz"
        np.savez_compressed(fn,stamp=stamp,x0=x0,y0=y0,cx_pix=rx,cy_pix=ry,bcg_pix_x=bx,bcg_pix_y=by,
            pix_as=pix_as,J=J,ra_corner=ra_a,dec_corner=dec_a,W=np.array([W[0],W[1],W[2],W[3],W[4]]),pc=W[5])
        meta_all[f"{filt}_{cell}"]=dict(key=key,size=size,pix_as=pix_as,bcg_pix=[bx,by],ra0_pix=[rx,ry],
            meta_bits=mb,stamp_finite_frac=float(np.mean(np.isfinite(stamp))))
        print(cell,filt,"saved finite",meta_all[f"{filt}_{cell}"]["stamp_finite_frac"],flush=True)
        del stamp
json.dump(meta_all,open("work/muse_bcglens/results/stamp_neigh_meta.json","w"),indent=1)
print("DONE neighbours")
