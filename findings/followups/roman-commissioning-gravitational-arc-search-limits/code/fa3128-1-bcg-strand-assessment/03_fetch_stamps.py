import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, re, json
import numpy as np
sys.path.insert(0,"code/muse_bcglens")
import l3io

RA0,DEC0=52.7352,-52.4706
HALF_AS=55.0
KEYS={
 "f213":"roman/public/1061/L3/r01061_p_v01001001003001_054m53x63y40_f213_coadd.asdf",
 "f062":"roman/public/1061/L3/r01061_p_v01001001004001_054m53x63y40_f062_coadd.asdf",
 "f106":"roman/public/1061/L3/r01061_p_v01001001005001_054m53x63y40_f106_coadd.asdf",
 "f158":"roman/public/1061/L3/r01061_p_v01001001006001_054m53x63y40_f158_coadd.asdf",
 "f146":"roman/public/1061/L3/r01061_p_v01001001007001_054m53x63y40_f146_coadd.asdf",
}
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

os.makedirs("work/muse_bcglens/stamps",exist_ok=True)
meta_all={}
for filt,key in KEYS.items():
    ytxt,offs,fb,size=l3io.header(key)
    W=parse_wcsinfo(ytxt)
    mb=l3io.meta_bits(ytxt)
    # exposition time / pointings from header text if present
    et=re.search(r"exposure_time: ([-+0-9.eE]+)",ytxt)
    cx,cy=world2pix([RA0],[DEC0],W); cx,cy=float(cx[0]),float(cy[0])
    pix_as=float(W[4])*3600
    half=int(HALF_AS/pix_as)
    print(filt,"key",key,"size",size,"pix_as",pix_as,"centre pix",cx,cy,"meta",mb,flush=True)
    img=l3io.read_array(key,"data",hdr=(ytxt,offs,fb,size)).astype(np.float32)
    print(filt,"array",img.shape,img.dtype,"finite frac stamp",flush=True)
    x0,x1=int(round(cx))-half,int(round(cx))+half; y0,y1=int(round(cy))-half,int(round(cy))+half
    stamp=np.full((y1-y0+1,x1-x0+1),np.nan,dtype=np.float32)
    sx0,sx1=max(x0,0),min(x1,img.shape[1]-1); sy0,sy1=max(y0,0),min(y1,img.shape[0]-1)
    stamp[sy0-y0:sy1-y0+1,sx0-x0:sx1-x0+1]=img[sy0:sy1+1,sx0:sx1+1]
    print(filt,"cell pix bounds x",x0,x1,"y",y0,y1,"img shape",img.shape,flush=True)
    (ra_a,dec_a),J=pix2sky_jac(x0,y0,W)
    np.savez_compressed(f"work/muse_bcglens/stamps/stamp_{filt}.npz", stamp=stamp,
        x0=x0,y0=y0,cx_pix=cx,cy_pix=cy,pix_as=pix_as,J=J,ra_corner=ra_a,dec_corner=dec_a,
        W=np.array([W[0],W[1],W[2],W[3],W[4]]),pc=W[5])
    meta_all[filt]=dict(key=key,size=size,pix_as=pix_as,centre_pix=[cx,cy],meta_bits=mb,
                        exposure_time_header=(float(et.group(1)) if et else None),
                        stamp_finite_frac=float(np.mean(np.isfinite(stamp))))
    print(filt,"stamp saved",stamp.shape,"finite",meta_all[filt]["stamp_finite_frac"],flush=True)
    del img,stamp
json.dump(meta_all,open("work/muse_bcglens/results/stamp_meta.json","w"),indent=1)
print("DONE stamps")
