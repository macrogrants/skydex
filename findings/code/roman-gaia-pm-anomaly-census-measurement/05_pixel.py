import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import io, time, numpy as np, pandas as pd, requests, asdf
from scipy.ndimage import map_coordinates
from PIL import Image, ImageDraw
ARC=3600.0; ROOT="the project root"; OUT=ROOT+"/work/muse_astrompm"
UA={"User-Agent":"astrompm-census/1.0"}
def tan_project(ra,dec,ra0,dec0):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float)); a0=np.radians(ra0); d0=np.radians(dec0)
    c=np.sin(d0)*np.sin(dec)+np.cos(d0)*np.cos(dec)*np.cos(ra-a0)
    xi=np.cos(dec)*np.sin(ra-a0)/c; eta=(np.cos(d0)*np.sin(dec)-np.sin(d0)*np.cos(dec)*np.cos(ra-a0))/c
    return np.degrees(xi)*ARC, np.degrees(eta)*ARC
def tan_deproject(xi,eta,ra0,dec0):
    xi=np.radians(np.asarray(xi,float)/ARC); eta=np.radians(np.asarray(eta,float)/ARC); a0=np.radians(ra0); d0=np.radians(dec0)
    rho=np.hypot(xi,eta); c=np.arctan(rho)
    dec=np.arcsin(np.cos(c)*np.sin(d0)+np.where(rho>0,eta*np.sin(c)*np.cos(d0)/np.maximum(rho,1e-30),0))
    ra=a0+np.arctan2(xi*np.sin(c),rho*np.cos(d0)*np.cos(c)-eta*np.sin(d0)*np.sin(c))
    ra=np.where(rho>0,ra,a0); dec=np.where(rho>0,dec,d0)
    return np.degrees(ra)%360, np.degrees(dec)
def mad_sigma(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)]; return 1.4826*np.median(np.abs(x-np.median(x))) if len(x) else np.nan
cand=pd.read_csv(OUT+"/candidates_pixel.csv")
CFG={"1049_cosmos":dict(prog="1049",detdir="work/pm/cosmos",pref=["f158","f062"]),
     "1062_edfs":dict(prog="1062",detdir="work/pm/edfs1062",pref=["f106","f158","f062"])}
rows=[]
os.makedirs(OUT+"/pixel",exist_ok=True)
for _,cr in cand.iterrows():
    field=cr.field; cfg=CFG[field]
    d=pd.read_parquet(OUT+"/matched_"+field+".parquet")
    m=d[d.source_id==int(cr.source_id)].iloc[0]
    ra_r=float(m.ra_r); dec_r=float(m.dec_r)
    dt=float(m["dt"]); ra_g=float(m.ra_g)+float(m.pmra_g)*dt/3.6e6/np.cos(np.radians(float(m.dec_g))); dec_g=float(m.dec_g)+float(m.pmdec_g)*dt/3.6e6
    det=pd.read_parquet(ROOT+"/"+cfg["detdir"]+"/roman_det.parquet")
    dd=det[det.lab==int(cr.rid)].copy()
    E=pd.read_csv(ROOT+"/"+cfg["detdir"]+"/exposures.csv")
    chosen=None
    for f in cfg["pref"]:
        sub=dd[dd.filt==f].sort_values("sn",ascending=False)
        sub2=sub[sub.edge>60]
        if len(sub2): chosen=sub2.iloc[0]; break
        if len(sub): chosen=sub.iloc[0]; break
    if chosen is None:
        rows.append(dict(field=field,source_id=int(cr.source_id),verdict="FAIL_no_det")); continue
    e=E[E.ie==int(chosen.ie)].iloc[0]
    key="roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf"%(cfg["prog"],str(e.exp).rsplit("_",1)[0],int(chosen.det),str(chosen.filt))
    print("fetch",key,flush=True)
    rq=requests.get("https://stpubdata.s3.amazonaws.com/"+key,headers=UA,timeout=900); rq.raise_for_status()
    with asdf.open(io.BytesIO(rq.content)) as af:
        R=af["roman"]; img=np.asarray(R["data"],dtype=float); w=R["meta"]["wcs"]
    del rq
    ra0c=0.5*(ra_r+ra_g); dec0c=0.5*(dec_r+dec_g); fov=6.0; NPIX=240; sc=fov/NPIX
    jj,ii=np.mgrid[0:NPIX,0:NPIX]
    xi=-(ii-NPIX/2+0.5)*sc; eta=-(jj-NPIX/2+0.5)*sc
    gra,gdec=tan_deproject(xi,eta,ra0c,dec0c)
    px,py=w.invert(gra,gdec)
    stamp=map_coordinates(np.nan_to_num(img),[np.asarray(py),np.asarray(px)],order=1,cval=np.nan)
    stamp=stamp-np.nanmedian(stamp)
    # peak analysis in pixel coords: centre pixel ~ roman mark
    def pix_of(ra,dec):
        x,y=tan_project([ra],[dec],ra0c,dec0c); return (NPIX/2-0.5-x[0]/sc, NPIX/2-0.5-y[0]/sc)
    pr,pc=pix_of(ra_r,dec_r); pg_r,pg_c=pix_of(ra_g,dec_g)
    yy,xx=np.mgrid[0:NPIX,0:NPIX]
    dist_peak=np.hypot((yy-pr)*sc,(xx-pc)*sc)
    # main peak = max within 1 arcsec of roman position
    m1=dist_peak<1.0; idx=np.nanargmax(np.where(m1,stamp,-np.inf)); pk_r,pk_c=np.unravel_index(idx,stamp.shape); pk_val=float(stamp[pk_r,pk_c]); pk_dist=float(np.hypot((pk_r-pr)*sc,(pk_c-pc)*sc))
    # second peak: outside 0.35 arcsec of main peak, within 2 arcsec of roman position
    dmain=np.hypot((yy-pk_r)*sc,(xx-pk_c)*sc)
    m2=(dmain>0.35)&(dist_peak<2.0)
    idx2=np.nanargmax(np.where(m2,stamp,-np.inf)); s2_r,s2_c=np.unravel_index(idx2,stamp.shape); s2_val=float(stamp[s2_r,s2_c]); s2_ratio=s2_val/pk_val if pk_val>0 else np.nan; s2_dist=float(np.hypot((s2_r-pr)*sc,(s2_c-pc)*sc))
    verdict="PASS" if (pk_dist<0.4 and s2_ratio<0.10) else "FAIL"
    # webp stamp with marks
    v=stamp[np.isfinite(stamp)]; lo=np.percentile(v,30); s=mad_sigma(v)
    z=np.arcsinh((stamp-lo)/(2*s))/np.arcsinh(40) if s>0 else np.zeros_like(stamp)
    im8=(255*np.clip(np.nan_to_num(z,nan=0),0,1)).astype(np.uint8)
    im=Image.fromarray(im8).convert("RGB"); dr=ImageDraw.Draw(im)
    for (yy0,xx0,col) in [(pr,pc,(0,220,255)),(pg_r,pg_c,(255,170,0))]:
        g0=0.45/sc; l0=0.6/sc
        for dx,dy in [(1,0),(0,-1)]:
            dr.line([xx0+dx*g0,yy0+dy*g0,xx0+dx*(g0+l0),yy0+dy*(g0+l0)],fill=col,width=2)
    q=90
    fn=OUT+"/pixel/"+field+"_"+str(int(cr.source_id))+"_roman_"+str(chosen.filt)+".webp"
    while True:
        b=io.BytesIO(); im.save(b,"WEBP",quality=q)
        if b.tell()<150000 or q<=30: break
        q-=10
    open(fn,"wb").write(b.getvalue())
    rows.append(dict(field=field,source_id=int(cr.source_id),rid=int(cr.rid),filter=str(chosen.filt),det=int(chosen.det),exp=str(e.exp),mjd=float(e.mjd),sn=float(chosen.sn),peak_dist_arcsec=pk_dist,peak_val=pk_val,second_peak_ratio=s2_ratio,second_peak_dist_from_roman=s2_dist,verdict=verdict,stamp=os.path.basename(fn),gaia_minus_roman_arcsec=float(np.hypot((ra_g-ra_r)*3600*np.cos(np.radians(dec_r)),(dec_g-dec_r)*3600))))
    print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv(OUT+"/pixel_verdicts.csv",index=False)
print(pd.DataFrame(rows).to_string(index=False))
