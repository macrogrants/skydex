import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Pixel verification per RULES section 5. Range-reads F158 + second-filter L3 coadds.
# usage: 02_pixels.py <prog>
import sys, warnings, re
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0,"code/highz"); import l3io
prog=sys.argv[1]
A=pd.read_csv(f"work/muse_redextended/results/passers_{prog}.csv")
A=A[A.in_ranked==True].reset_index(drop=True) if "in_ranked" in A else A
print(prog,"ranked to check",len(A),"cells",A.cell.nunique() if len(A) else 0,flush=True)
FILES={"1062":["work/highz/master/1062_0.parquet","work/highz/master/1062_1.parquet"],
"1084":[f"work/highz/master/1084_{i}.parquet" for i in range(4)],
"1049":["work/muse_compactgal/master/1049_0.parquet"]}
SECOND={"1062":"f184","1084":"f184","1049":"f062"}
M=pd.concat([pd.read_parquet(p) for p in FILES[prog]],ignore_index=True)
M["m158_ap"]=31.4-2.5*np.log10(np.where(M.f2_f158.to_numpy(float)>0,M.f2_f158.to_numpy(float),np.nan))
M["sn158"]=M.f2_f158.to_numpy(float)/M.e2_f158.to_numpy(float)
secf=SECOND[prog]
need=set(A.cell.astype(str)); keymap={}; keymap2={}
pat=re.compile(r"_([0-9]{3}[mp][0-9]+x[0-9]+y[0-9]+)_(f158|"+secf+r")_coadd\.asdf$")
for line in open("data/index/keys.tsv"):
    if "/L3/" not in line or ("/%s/"%prog) not in line: continue
    m=pat.search(line.split("\t")[0])
    if not m: continue
    cell,filt=m.group(1),m.group(2)
    if cell in need:
        km=keymap if filt=="f158" else keymap2
        if cell not in km: km[cell]=line.split("\t")[0]
    if len(keymap)==len(need) and len(keymap2)==len(need): break
print("L3 keys f158",len(keymap),"second",len(keymap2),"of",len(need),flush=True)
os.makedirs(f"work/muse_redextended/stamps/{prog}",exist_ok=True)
def aperture(img,cx,cy,r):
    x0,x1=int(max(cx-r-1,0)),int(min(cx+r+2,img.shape[1])); y0,y1=int(max(cy-r-1,0)),int(min(cy+r+2,img.shape[0]))
    yy,xx=np.mgrid[y0:y1,x0:x1]; m=(xx-cx)**2+(yy-cy)**2<=r*r
    return float(np.nansum(img[y0:y1,x0:x1][m])), int(m.sum())
def annulus(img,cx,cy,r1=73,r2=109):
    x0,x1=int(max(cx-r2-1,0)),int(min(cx+r2+2,img.shape[1])); y0,y1=int(max(cy-r2-1,0)),int(min(cy+r2+2,img.shape[0]))
    yy,xx=np.mgrid[y0:y1,x0:x1]; rr=np.hypot(xx-cx,yy-cy); v=img[y0:y1,x0:x1][(rr>=r1)&(rr<r2)]
    med=float(np.nanmedian(v)) if len(v) else 0.0; mad=float(np.nanmedian(np.abs(v-med))*1.4826) if len(v) else np.nan
    return med,mad
def moments(img,cx,cy,sky,half=30):
    x0,x1=int(max(cx-half,0)),int(min(cx+half+1,img.shape[1])); y0,y1=int(max(cy-half,0)),int(min(cy+half+1,img.shape[0]))
    yy,xx=np.mgrid[y0:y1,x0:x1]; sub=img[y0:y1,x0:x1]; w=np.clip(np.where(np.isfinite(sub),sub-sky,0.0),0,None)
    if w.sum()<=0: return cx,cy,np.nan,np.nan,np.nan
    mx=float((w*xx).sum()/w.sum()); my=float((w*yy).sum()/w.sum())
    cxx=float((w*(xx-mx)**2).sum()/w.sum()); cyy=float((w*(yy-my)**2).sum()/w.sum()); cxy=float((w*(xx-mx)*(yy-my)).sum()/w.sum())
    ev,vec=np.linalg.eigh(np.array([[cxx,cxy],[cxy,cyy]])); pa=float(np.degrees(np.arctan2(vec[1,1],vec[0,1])))
    return mx,my,float(np.sqrt(max(ev[1],0))),float(np.sqrt(max(ev[0],0))),pa
def medsig(v):
    v=np.array([x for x in v if np.isfinite(x)],float)
    if len(v)==0: return np.nan,np.nan
    med=float(np.median(v)); return med,float(1.4826*np.median(np.abs(v-med)))
def meas(img,cx,cy):
    sky,mad=annulus(img,cx,cy); im=img-sky
    f02,n02=aperture(im,cx,cy,3.64); f04,_=aperture(im,cx,cy,7.27); f10,n10=aperture(im,cx,cy,18.2); f20,_=aperture(im,cx,cy,36.4)
    mx,my,smaj,smin,pa=moments(img,cx,cy,sky)
    sn10=f10/(mad*np.sqrt(max(n10,1))) if np.isfinite(mad) and mad>0 else np.nan
    return dict(sky=sky,mad=mad,f02=f02,f04=f04,f10=f10,f20=f20,growth=(f04/f02 if f02>0 else np.nan),extent=(f10/f04 if f04>0 else np.nan),frac20=(f20/f10 if f10>0 else np.nan),mx=mx,my=my,smaj_px=smaj,smin_px=smin,pa_deg=pa,offset_px=float(np.hypot(mx-cx,my-cy)),sn10=float(sn10))
rows=[]
for cell,grp in A.groupby("cell"):
    key=keymap.get(str(cell)); key2=keymap2.get(str(cell))
    if key is None:
        for _,r in grp.iterrows(): rows.append(dict(prog=prog,cell=cell,ra=r.ra,dec=r.dec,pixel_class="NOT CHECKED (no L3 F158 key)",key="",key2=""))
        continue
    try: img=l3io.read_array(key,"data").astype(float)
    except Exception as e:
        for _,r in grp.iterrows(): rows.append(dict(prog=prog,cell=cell,ra=r.ra,dec=r.dec,pixel_class=f"NOT CHECKED (read failed {type(e).__name__})",key=key,key2=key2 or ""))
        continue
    img2=None
    if key2:
        try: img2=l3io.read_array(key2,"data").astype(float)
        except Exception as e: img2=None
    cellM=M[M.cell==cell]
    stars=cellM[(cellM.ext_f158<0.10)&(cellM.sn158>=20)&(cellM.m158_ap>=19)&(cellM.m158_ap<=24)]
    sg=[];se=[];ss=[]
    for _,sr in stars.head(40).iterrows():
        mm=meas(img,float(sr.x),float(sr.y)); sg.append(mm["growth"]); se.append(mm["extent"]); ss.append(mm["smaj_px"])
    gmed,gsig=medsig(sg); emed,esig=medsig(se); smed,ssig=medsig(ss)
    for _,r in grp.iterrows():
        cx,cy=float(r.x),float(r.y); mm=meas(img,cx,cy)
        mm2=meas(img2,cx,cy) if img2 is not None else dict(sn10=np.nan,growth=np.nan)
        dpx=np.hypot(cellM.x.to_numpy(float)-cx,cellM.y.to_numpy(float)-cy)*0.055; oth=dpx>0.05
        nbmin=float(np.min(dpx[oth])) if np.any(oth) else np.nan
        bright=cellM[cellM.m158_ap<19]; bd=np.hypot(bright.x.to_numpy(float)-cx,bright.y.to_numpy(float)-cy)*0.055 if len(bright) else np.array([])
        bdist=float(np.min(bd)) if len(bd) else np.nan; spike=False
        if len(bright) and np.isfinite(mm["pa_deg"]) and np.isfinite(bdist) and bdist<30:
            b=bright.iloc[int(np.argmin(bd))]; ang=float(np.degrees(np.arctan2(float(b.y)-cy,float(b.x)-cx))); spike=abs((mm["pa_deg"]-ang+90)%180-90)<20
        sec_col="r50_"+secf; sec_r50=float(r[sec_col]) if sec_col in r and np.isfinite(r[sec_col]) else np.nan
        sec_ratio=(sec_r50/float(r.r50_f158)) if np.isfinite(sec_r50) and float(r.r50_f158)>0 else np.nan
        sec_ok=(np.isfinite(sec_ratio) and 0.4<=sec_ratio<=2.5) or (np.isfinite(mm2["growth"]) and np.isfinite(gmed) and mm2["growth"]>gmed+3*gsig)
        sec_snr_ok=np.isfinite(mm2["sn10"]) and mm2["sn10"]>(3 if prog=="1049" else 5)
        res_g=np.isfinite(mm["growth"]) and np.isfinite(gmed) and mm["growth"]>gmed+3*gsig
        res_e=np.isfinite(mm["extent"]) and np.isfinite(emed) and mm["extent"]>emed+3*esig
        res_s=np.isfinite(mm["smaj_px"]) and np.isfinite(smed) and mm["smaj_px"]>smed+3*ssig
        blend=np.isfinite(nbmin) and nbmin<1.0; edge=cx<220 or cx>img.shape[1]-220 or cy<220 or cy>img.shape[0]-220
        offset_ok=np.isfinite(mm["offset_px"]) and mm["offset_px"]*0.055<0.55
        if blend: cls="blend"
        elif spike or edge: cls="artefact (spike/edge)"
        elif not (res_g and res_e): cls="star (unresolved at pixel level)"  # A2: smaj diagnostic only (see RULES A2); stamp titles must match A2 verdicts
        elif not offset_ok: cls="artefact (centroid offset)"
        elif not sec_ok or not sec_snr_ok: cls="inconsistent second filter"
        elif bool(r.single_date) if "single_date" in r else False: cls="single-date - claim withheld (latent)"
        else: cls="red extended candidate (pixel pass)"
        half=110; x0,x1=int(max(cx-half,0)),int(min(cx+half+1,img.shape[1])); y0,y1=int(max(cy-half,0)),int(min(cy+half+1,img.shape[0]))
        cut=img[y0:y1,x0:x1]; fig,ax=plt.subplots(figsize=(4.2,4.2))
        med=np.nanmedian(cut); mad=np.nanmedian(np.abs(cut-med))*1.4826+1e-30
        ax.imshow(np.arcsinh(np.clip((cut-med)/(3*mad),-2,10)),origin="lower",cmap="gray_r",vmin=-1,vmax=3)
        ax.plot(cx-x0,cy-y0,"r+",ms=12,mew=2)
        for rr,cc in [(3.64,"c"),(7.27,"cyan"),(18.2,"y")]: ax.add_patch(plt.Circle((cx-x0,cy-y0),rr,fill=False,color=cc,lw=1))
        ax.set_title("%s %s r50=%.2f\nRA %.5f Dec %.5f g=%.2f e=%.2f\n%s"%(prog,cell,float(r.r50_f158),r.ra,r.dec,mm["growth"] if np.isfinite(mm["growth"]) else -1,mm["extent"] if np.isfinite(mm["extent"]) else -1,cls),fontsize=7)
        fig.tight_layout(); fig.savefig(f"work/muse_redextended/stamps/{prog}/stamp_{prog}_{cell}_{float(r.ra):.4f}_{float(r.dec):.4f}.png",dpi=80); plt.close(fig)
        rows.append(dict(prog=prog,cell=cell,ra=float(r.ra),dec=float(r.dec),x=cx,y=cy,key=key,key2=key2 or "",growth=mm["growth"],star_growth_med=gmed,star_growth_sig=gsig,extent=mm["extent"],star_extent_med=emed,star_extent_sig=esig,smaj_px=mm["smaj_px"],smin_px=mm["smin_px"],star_smaj_med=smed,star_smaj_sig=ssig,pa_deg=mm["pa_deg"],offset_px=mm["offset_px"],neighbour_min_arcsec=nbmin,bright_star_dist_arcsec=bdist,spike_align=spike,edge=edge,sec_r50=sec_r50,sec_ratio=sec_ratio,sec_sn10=mm2["sn10"],sec_growth=mm2["growth"],pixel_class=cls,m158_ap=float(r.m158_ap),r50_cat=float(r.r50_f158),q_cat=float(r.q_f158) if "q_f158" in r else np.nan,single_date=bool(r.single_date) if "single_date" in r else False,rank=int(r["rank"]) if "rank" in r else -1))
        print(prog,cell,round(float(r.ra),4),cls,"g",round(mm["growth"],2) if np.isfinite(mm["growth"]) else None,"e",round(mm["extent"],2) if np.isfinite(mm["extent"]) else None,"secSN",round(mm2["sn10"],1) if np.isfinite(mm2["sn10"]) else None,flush=True)
    del img
    if img2 is not None: del img2
R=pd.DataFrame(rows); outp=f"work/muse_redextended/results/pixel_{prog}.csv"; R.to_csv(outp,index=False)
print("wrote",outp,R.pixel_class.value_counts().to_dict() if len(R) else {})
