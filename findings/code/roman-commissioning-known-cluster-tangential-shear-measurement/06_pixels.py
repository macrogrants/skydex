import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, warnings
warnings.simplefilter("ignore")
sys.path.insert(0,"code/muse_clustershear")
import numpy as np, pandas as pd
import l3io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
def parse_wcsinfo(y):
    i=y.find("\n    wcsinfo:")
    if i<0: i=y.find("wcsinfo:")
    seg=y[i:i+4000]
    import re
    def f(name): return float(re.search(rf"\b{name}: ([-+0-9.eE]+)",seg).group(1))
    m=re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]",seg)
    pc=np.array([[float(v) for v in m.group(1).split(",")],[float(v) for v in m.group(2).split(",")]])
    return (f("ra_ref"),f("dec_ref"),f("x_ref"),f("y_ref"),f("pixel_scale_ref"),float(pc[0,0]),float(pc[0,1]),float(pc[1,0]),float(pc[1,1]))
def pix2world(x,yv,W):
    ra0,dec0,xr,yr,ps,a,b,c,d=W; pc=np.array([[a,b],[c,d]]); d0=np.radians(dec0); cd=np.radians(ps)
    u=pc@np.vstack([np.atleast_1d(np.asarray(x,float).ravel())-xr,np.atleast_1d(np.asarray(yv,float).ravel())-yr])
    xi,eta=cd*u[0],cd*u[1]; rho=np.hypot(xi,eta); cc=np.arctan(rho)
    dec=np.arcsin(np.cos(cc)*np.sin(d0)+np.where(rho>0,eta*np.sin(cc)*np.cos(d0)/np.maximum(rho,1e-30),0))
    ra=np.radians(ra0)+np.arctan2(xi*np.sin(cc),rho*np.cos(d0)*np.cos(cc)-eta*np.sin(d0)*np.sin(cc))
    return (np.degrees(ra)%360).reshape(np.shape(x)),np.degrees(dec).reshape(np.shape(x))
def world2pix(ra,dec,W):
    ra0,dec0,xr,yr,ps,a,b,c,d=W; pc=np.array([[a,b],[c,d]]); d0=np.radians(dec0); cd=np.radians(ps)
    r=np.radians(np.atleast_1d(np.asarray(ra,float))); dd=np.radians(np.atleast_1d(np.asarray(dec,float)))
    dra=(r-np.radians(ra0)+np.pi)%(2*np.pi)-np.pi
    den=np.sin(dd)*np.sin(d0)+np.cos(dd)*np.cos(d0)*np.cos(dra)
    xi=np.cos(dd)*np.sin(dra)/den; eta=(np.sin(dd)*np.cos(d0)-np.cos(dd)*np.sin(d0)*np.cos(dra))/den
    u=np.linalg.inv(pc)@np.vstack([xi/cd,eta/cd]); return u[0]+xr,u[1]+yr
def adiff180(a,b): return float(abs((float(a)-float(b)+90)%180-90))
P=pd.read_parquet("work/muse_clustershear/results/pooled_sources.parquet")
P=P[P.r_c<=400].copy()  # Amendment A6: ICL tiles cover cluster cores only
picks=[]
CLM=pd.read_csv("work/muse_clusterLF/results/clusters_final.csv",dtype={"prog":str}); CMAP=dict(zip(CLM.cluster_id.astype(str),CLM.prog.astype(str)))
P["prog_map"]=P.cid.astype(str).map(CMAP)
for prog,g in P.groupby("prog_map"):
    gg=g.copy()
    picks.append(gg.sort_values("m158").iloc[0])
    picks.append(gg.sort_values("eabs_c",ascending=False).iloc[0])
    med=np.median(gg.eabs_c.values); picks.append(gg.iloc[np.argmin(np.abs(gg.eabs_c.values-med))])
PICK=pd.DataFrame(picks).drop_duplicates(subset=["ra","dec"]).reset_index(drop=True)
print("picks",len(PICK),flush=True)
rows=[]; stamps=[]
tilecache={}
for _,s in PICK.iterrows():
    prog=str(s.prog_map)
    T=pd.read_csv(f"work/muse_icl/results/tiles_{prog}.csv",dtype={"prog":str})
    dra=(T.ra_c.values-s.ra)*np.cos(np.deg2rad(s.dec)); ddec=T.dec_c.values-s.dec
    order=np.argsort(np.hypot(dra,ddec)); tile=None
    for jj in order[:12]:
        tt=T.iloc[int(jj)]; kk=(prog,tt.key)
        if kk not in tilecache:
            y,offs,fb,size=l3io.header(tt.key); WW=parse_wcsinfo(y)
            img0=l3io.read_array(tt.key,"data",hdr=(y,offs,fb,size)).astype(float)
            tilecache[kk]=(WW,img0); print("tile",prog,tt.key,img0.shape,flush=True)
        WW,img0=tilecache[kk]
        xs0,ys0=world2pix([s.ra],[s.dec],WW)
        if 45<=float(xs0[0])<=img0.shape[1]-46 and 45<=float(ys0[0])<=img0.shape[0]-46:
            tile=tt; break
    if tile is None:
        rows.append(dict(cid=s.cid,ra=s.ra,dec=s.dec,status="NO_CONTAINING_TILE")); continue
    key=tile.key
    W,img=tilecache[(prog,key)]
    xs,ys=world2pix([s.ra],[s.dec],W); x0=float(xs[0]); y0=float(ys[0])
    xi,yi=int(round(x0)),int(round(y0)); H=41
    sub=img[max(0,yi-H):yi+H+1,max(0,xi-H):xi+H+1].copy()
    if sub.shape!=(2*H+1,2*H+1) or not np.isfinite(sub).sum()>100:
        rows.append(dict(cid=s.cid,ra=s.ra,dec=s.dec,status="BAD_STAMP")); continue
    bkg=np.nanmedian(np.concatenate([sub[0,:],sub[-1,:],sub[:,0],sub[:,-1]]))
    a=np.nan_to_num(sub-bkg); a=np.clip(a,0,None)
    yy,xx=np.mgrid[0:sub.shape[0],0:sub.shape[1]]
    # restrict radius 25px around centre (H,H actual centre offset if clipped handled loosely: use argmax near centre)
    cy,cx=H,H
    rr=np.hypot(xx-cx,yy-cy); a=np.where(rr<=25,a,0.0)
    tot=a.sum()
    if tot<=0: rows.append(dict(cid=s.cid,ra=s.ra,dec=s.dec,status="NOFLUX")); continue
    mx=float((a*xx).sum()/tot); my=float((a*yy).sum()/tot)
    mxx=float((a*(xx-mx)**2).sum()/tot); myy=float((a*(yy-my)**2).sum()/tot); mxy=float((a*(xx-mx)*(yy-my)).sum()/tot)
    tr=mxx+myy; disc=np.sqrt(max((mxx-myy)**2+4*mxy**2,0))
    l1,l2=(tr+disc)/2,(tr-disc)/2
    ell_mom=float(1-np.sqrt(max(l2,0)/max(l1,1e-12))) if l1>0 else np.nan
    theta_pix=0.5*np.arctan2(2*mxy,mxx-myy)  # radians, direction in (x=col,y=row)
    # sky PA of moment direction via WCS: centre pixel (xi, yi) in (x,y) = (col,row)
    ra_c,dec_c=pix2world([xi+mx-H],[yi+my-H],W)
    ra1,dec1=pix2world([xi+mx-H+10*np.cos(theta_pix)],[yi+my-H+10*np.sin(theta_pix)],W)
    dE=(float(ra1[0])-float(ra_c[0]))*np.cos(np.deg2rad(float(dec_c[0]))); dN=float(dec1[0])-float(dec_c[0])
    pa_mom=float(np.degrees(np.arctan2(dE,dN))%180)
    rows.append(dict(cid=s.cid,prog=prog,ra=float(s.ra),dec=float(s.dec),m158=float(s.m158),C1=float(s.C1),
        eabs_c=float(s.eabs_c),pa_sky_cat=float(s.pa_sky_med),pa_mom=pa_mom,dpa=adiff180(pa_mom,s.pa_sky_med),
        ell_mom=ell_mom,maj_pix=float(np.sqrt(max(l1,0))),minor_pix=float(np.sqrt(max(l2,0))),tile=str(tile.cell),status="OK"))
    stamps.append((s,sub,bkg,pa_mom))
    print(rows[-1],flush=True)
R=pd.DataFrame(rows); R.to_csv("work/muse_clustershear/results/pixel_checks.csv",index=False)
if stamps:
    n=len(stamps); ncol=4; nrow=int(np.ceil(n/ncol))
    fig,axes=plt.subplots(nrow,ncol,figsize=(3*ncol,3*nrow))
    axes=np.atleast_1d(axes).ravel()
    for ax,(s,sub,bkg,pa_mom) in zip(axes,stamps):
        v=np.clip(np.arcsinh((sub-bkg)/max(np.nanmax(sub-bkg),1)*3),0,None)
        ax.imshow(v,origin="upper",cmap="viridis"); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"{str(s.cid)[:30]}\nm{s.m158:.1f} e{s.eabs_c:.2f} PAcat{s.pa_sky_med:.0f}/mom{pa_mom:.0f}",fontsize=8)
    for ax in axes[len(stamps):]: ax.axis("off")
    fig.suptitle("Clustershear pixel spot-checks (L3 F158 stamps, catalogue PA vs moment PA)",fontsize=11)
    fig.tight_layout(); fig.savefig("work/muse_clustershear/figs/pixel_montage.png",dpi=85); plt.close(fig)
print(R.to_string() if len(R) else "no rows")
