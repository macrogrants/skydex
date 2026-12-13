import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys; sys.path.insert(0,"code"); sys.path.insert(0,"code/muse_streaks")
import numpy as np, pandas as pd, asdf
from s3util import get
from pixlib import get_stamp, measure, pixel_pass, PIX
W="work/muse_streaks"
def load_img(prog,exp,filt,det):
    fl=filt.lower(); key=f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{fl}_cal.asdf"; dest=f"{W}/pixels/tmp/inj_{exp}_wfi{det:02d}.asdf"
    get(key,dest)
    with asdf.open(dest) as af: data=np.asarray(af["roman"]["data"]).astype(float)
    os.remove(dest); return data
def trail_stamp(shape_len_pix,pa_pix_deg,total_njy):
    s=np.zeros((101,101)); yy,xx=np.mgrid[0:101,0:101]; cx=cy=50
    th=np.radians(pa_pix_deg); dx,dy=np.cos(th),np.sin(th)
    ts=np.arange(-shape_len_pix/2,shape_len_pix/2+0.5,0.5); sig=0.8
    for t in ts:
        gx=cx+t*dx; gy=cy+t*dy
        s+=np.exp(-(((xx-gx)**2+(yy-gy)**2)/(2*sig*sig)))/(2*np.pi*sig*sig)
    s*= total_njy/max(len(ts),1); return s
def empty_positions(data,slim,det,nwant=24):
    xs=slim["x_psf"].values.astype(float); ys=slim["y_psf"].values.astype(float); fin=np.isfinite(xs)&np.isfinite(ys); xs=xs[fin]; ys=ys[fin]
    rng=np.random.default_rng(12345); cand=[]; tries=0
    while len(cand)<nwant and tries<3000:
        tries+=1; gx=int(rng.integers(200,3900)); gy=int(rng.integers(200,3900))
        if np.min(np.hypot(xs-gx,ys-gy))<=70: continue
        st,_,_=get_stamp(data,gx,gy,50)
        bord=np.concatenate([st[0,:],st[-1,:],st[:,0],st[:,-1]]); b=np.nanmedian(bord); sg=1.4826*np.nanmedian(np.abs(bord-b))
        cen=st[30:71,30:71]
        if np.nanmax(cen)<b+8*sg and np.nanmax(st)<b+20*sg: cand.append((gx,gy))
    return cand
jobs=[("1020","r0102001002001001001_0001","F062",1),("1084","r0108402001001001001_0001","F184",1)]
rows=[]
for prog,exp,filt,det in jobs:
    try: data=load_img(prog,exp,filt,det)
    except Exception as e: print("load fail",prog,e); continue
    sf=(f"work/movers/cat/1020/{exp}_{filt.lower()}.parquet" if prog=="1020" else f"{W}/cat{prog}_slim/{exp}_{filt.lower()}.parquet")
    if not os.path.exists(sf): print("no slim",sf); continue
    slim=pd.read_parquet(sf); slim=slim[slim["det"].values==det]
    pos=empty_positions(data,slim,det); print(prog,"empty positions",len(pos),flush=True)
    rng=np.random.default_rng(7)
    for Larc in (0.5,1.0,2.0,4.0):
        for mag in (23.0,25.0):
            tot=10**((31.4-mag)/2.5)
            for pa in (0,45,90,135):
                for rep in range(3):
                    if not pos: continue
                    gx,gy=pos[rng.integers(len(pos))]
                    st,_,_=get_stamp(data,gx,gy,50); inj=trail_stamp(Larc/PIX,pa,tot)
                    m=measure(st+inj)
                    rows.append(dict(prog=prog,length_arcsec=Larc,mag=mag,pa_pix=pa,rep=rep,axis=m["axis"],sigma_major_pix=m["sigma_major_pix"],length4=m["length4_arcsec"],frac_line=m["frac_line"],sn_peak=m["sn_peak"],pixel_pass=pixel_pass(m)))
    del data
R=pd.DataFrame(rows); R.to_csv(f"{W}/injections_pixel.csv",index=False)
print(R.groupby(["length_arcsec","mag"])["pixel_pass"].agg(["sum","count","mean"]) if len(R) else "no injections")
