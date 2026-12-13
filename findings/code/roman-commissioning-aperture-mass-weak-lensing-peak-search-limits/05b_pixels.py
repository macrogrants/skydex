import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, warnings
warnings.simplefilter("ignore")
sys.path.insert(0,"code/muse_weakpeak")
import numpy as np, pandas as pd
import l3io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
def parse_wcsinfo(y):
    i=y.find("\n    wcsinfo:")
    if i<0: i=y.find("wcsinfo:")
    seg=y[i:i+4000]
    import re
    def f(name): return float(re.search(rf"\b{name}: ([-+0-9.eE]+)",seg).group(1))
    m=re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]",seg)
    pc=np.array([[float(v) for v in m.group(1).split(",")],[float(v) for v in m.group(2).split(",")]])
    return (f("ra_ref"),f("dec_ref"),f("x_ref"),f("y_ref"),f("pixel_scale_ref"),float(pc[0,0]),float(pc[0,1]),float(pc[1,0]),float(pc[1,1]))
def world2pix(ra,dec,W):
    ra0,dec0,xr,yr,ps,a,b,c,d=W; pc=np.array([[a,b],[c,d]]); d0=np.radians(dec0); cd=np.radians(ps)
    r=np.radians(np.atleast_1d(np.asarray(ra,float))); dd=np.radians(np.atleast_1d(np.asarray(dec,float)))
    dra=(r-np.radians(ra0)+np.pi)%(2*np.pi)-np.pi
    den=np.sin(dd)*np.sin(d0)+np.cos(dd)*np.cos(d0)*np.cos(dra)
    xi=np.cos(dd)*np.sin(dra)/den; eta=(np.sin(dd)*np.cos(d0)-np.cos(dd)*np.sin(d0)*np.cos(dra))/den
    u=np.linalg.inv(pc)@np.vstack([xi/cd,eta/cd]); return u[0]+xr,u[1]+yr
D=pd.read_csv("work/muse_weakpeak/results/disposition.csv")
cand=D[(D.C1.astype(str)=="True")&(D.C2.astype(str)=="True")&(D.C3.astype(str)=="True")&(D.C4.astype(str)=="True")&(D.C5_planted_field.astype(str)=="True")&(D.C6.astype(str)=="True")].copy()
print("C1-C6 candidates",len(cand),flush=True)
rows=[]
for _,s in cand.iterrows():
    prog=str(int(s.prog)); Rap=float(s.R_ap)
    T=pd.read_csv(f"work/muse_jellyfish/results/cells_{prog}.csv",dtype={"prog":str})
    dra=(T.ra_c.values-s.ra_deg)*np.cos(np.deg2rad(s.dec_deg))*3600.0; ddec=(T.dec_c.values-s.dec_deg)*3600.0
    T=T.assign(dist=np.hypot(dra,ddec)).sort_values("dist")
    infos=[]
    for _,tt in T.head(40).iterrows():
        try:
            y,offs,fb,size=l3io.header(tt.key); W=parse_wcsinfo(y)
        except Exception as e:
            print("hdr fail",tt.cell,e,flush=True); continue
        xs,ys=world2pix([s.ra_deg],[s.dec_deg],W); x0=float(xs[0]); y0=float(ys[0])
        src=l3io.find_source(y,"data"); shape=src[1] if src else [5000,5000]
        infos.append(dict(cell=str(tt.cell),key=tt.key,W=W,hdr=(y,offs,fb,size),shape=shape,x0=x0,y0=y0,ps=float(W[4])*3600.0))
        print("cand",tt.cell,"centre",round(x0,1),round(y0,1),flush=True)
    if not infos:
        rows.append(dict(prog=prog,ra_deg=float(s.ra_deg),dec_deg=float(s.dec_deg),SNR_E=float(s.SNR_E),status="NO_TILE_HEADERS")); continue
    ps_arcsec=infos[0]["ps"]
    # mosaic canvas centred on peak: place each tile by its peak pixel offset
    H=5200; canvas=np.full((2*H,2*H),np.nan); 
    used=[]
    for inf in infos:
        if abs(inf["x0"])>5200 or abs(inf["y0"])>5200: continue
        img=l3io.read_array(inf["key"],"data",hdr=inf["hdr"]).astype(float)
        ox=int(round(H-inf["x0"])); oy=int(round(H-inf["y0"]))
        y1,y2=max(0,oy),min(2*H,oy+img.shape[0]); x1,x2=max(0,ox),min(2*H,ox+img.shape[1])
        if y2<=y1 or x2<=x1: continue
        sub=img[y1-oy:y2-oy,x1-ox:x2-ox]
        cur=canvas[y1:y2,x1:x2]
        m=np.isnan(cur)&np.isfinite(sub); cur[m]=sub[m]
        a=np.isfinite(cur)&np.isfinite(sub)&~m; cur[a]=0.5*(cur[a]+sub[a])
        canvas[y1:y2,x1:x2]=cur
        used.append(inf["cell"])
        print("placed",inf["cell"],img.shape,"offset",ox,oy,flush=True)
    if not used:
        rows.append(dict(prog=prog,ra_deg=float(s.ra_deg),dec_deg=float(s.dec_deg),SNR_E=float(s.SNR_E),status="NO_TILE_COVERAGE")); continue
    finite=np.isfinite(canvas)
    # largest centred square fully finite
    half=0
    while half<2500 and finite[H-half-1,H-half-1:H+half+2].all() and finite[H+half+1,H-half-1:H+half+2].all() and finite[H-half-1:H+half+2,H-half-1].all() and finite[H-half-1:H+half+2,H+half+1].all():
        half+=1
    half=int(min(half, int(Rap/ps_arcsec), 2400))
    sub=canvas[H-half:H+half+1,H-half:H+half+1].copy()
    bkg=float(np.nanmedian(sub))
    rows.append(dict(prog=prog,ra_deg=float(s.ra_deg),dec_deg=float(s.dec_deg),SNR_E=float(s.SNR_E),tiles=";".join(used),
        ps_arcsec=ps_arcsec,stamp_half_arcsec=float(half*ps_arcsec),R_ap=Rap,coverage_frac_Rap=float(min(1.0,(half*ps_arcsec)/Rap)),
        median=float(bkg),max=float(np.nanmax(sub)),frac_finite_canvas=float(finite.mean()),status="OK_MOSAIC_STAMP"))
    nb=16; h2=(sub.shape[0]//nb)*nb; w2=(sub.shape[1]//nb)*nb
    binned=sub[:h2,:w2].reshape(h2//nb,nb,w2//nb,nb).mean(axis=(1,3))
    fig,ax=plt.subplots(figsize=(7,7))
    v=np.clip(np.arcsinh((binned-bkg)/np.nanmax(np.abs(binned-bkg)+1e-9)*2.0),-1,2)
    ax.imshow(v,origin="lower",cmap="viridis")
    cy,cx=binned.shape[0]/2,binned.shape[1]/2
    ax.plot([cx],[cy],marker="+",color="red",markersize=14,markeredgewidth=1.5)
    rr_px=Rap/ps_arcsec/nb
    th=np.linspace(0,2*np.pi,200); ax.plot(cx+rr_px*np.cos(th),cy+rr_px*np.sin(th),color="red",lw=1.2)
    ax.set_title(f"{prog} peak {float(s.ra_deg):.4f} {float(s.dec_deg):.4f} SNR {float(s.SNR_E):.2f} L3 F158 mosaic stamp {half*ps_arcsec:.0f} arcsec half-width, red circle R_ap",fontsize=9)
    ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); out="work/muse_weakpeak/figs/pixel_peak.png"; fig.savefig(out,dpi=110); plt.close(fig)
    im=Image.open(out).convert("RGB")
    if os.path.getsize(out)>145000: im.quantize(colors=128).convert("RGB").save(out,optimize=True)
    print("saved",out,os.path.getsize(out),"half px",half,flush=True)
pd.DataFrame(rows).to_csv("work/muse_weakpeak/results/pixel_disposition.csv",index=False)
print(pd.DataFrame(rows).to_string() if rows else "no rows")
