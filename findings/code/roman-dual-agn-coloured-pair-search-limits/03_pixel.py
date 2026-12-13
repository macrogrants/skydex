import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_dualagn"); import photlib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagn/results"; os.makedirs(f"{BASE}/work/muse_dualagn/cutouts",exist_ok=True)
PX=0.055
P=pd.read_csv(f"{OUT}/pixel_sample_members.csv",dtype={"prog":str})
# meta keys per prog from redcompact cat_links
metas={}
def meta(prog):
    if prog not in metas:
        m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob(f"{BASE}/work/muse_redcompact/cat_links/{prog}/meta_*.csv") if "1088" not in f],ignore_index=True).drop_duplicates(["cell","visit","filt"])
        m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
        metas[prog]={(r.cell,r.visit,r.filt):r.ckey for r in m.itertuples()}
        metas[prog+"_t"]={(r.cell,r.visit,r.filt):r.t_mean for r in m.itertuples()}
    return metas[prog]
def load_cat(prog,cell):
    return pd.read_parquet(f"{BASE}/work/muse_redcompact/cat_links/{prog}/{cell}.parquet")
def measure(stamp,cy,cx):
    # stamp [y,x], centre pixel (cx,cy) in stamp coords; sky from 25-40px annulus
    ny,nx=stamp.shape; yy,xx=np.mgrid[0:ny,0:nx]; r=np.hypot(xx-cx,yy-cy)
    ann=(r>25)&(r<=40); sky=float(np.nanmedian(stamp[ann])) if ann.any() and np.isfinite(stamp[ann]).any() else np.nan
    s=stamp-sky; rp=r*PX
    def ap(rr):
        m=rp<=rr; return float(np.nansum(s[m]))
    f02=ap(0.2); f04=ap(0.4)
    m=(rp<=0.3)&(s>0)
    if m.sum()>3 and np.nansum(s[m])>0:
        off=float(np.hypot(float(np.nansum(xx[m]*s[m])/np.nansum(s[m]))-cx,float(np.nansum(yy[m]*s[m])/np.nansum(s[m]))-cy)*PX)
    else: off=np.inf
    return dict(sky=sky,f02=f02,f04=f04,growth=(f04/f02 if f02 else np.nan),off=off)
def peak_in(stamp,sky,cy,cx,half=3):
    y0,y1=max(cy-half,0),min(cy+half+1,stamp.shape[0]); x0,x1=max(cx-half,0),min(cx+half+1,stamp.shape[1])
    sub=stamp[y0:y1,x0:x1]-sky
    if sub.size==0 or not np.isfinite(sub).any(): return None
    j=np.nanargmax(sub); dy,dx=np.unravel_index(j,sub.shape); return (dx+x0,dy+y0,float(sub[dy,dx]))
def saddle_ratio(stamp,sky,p1,p2):
    (x1,y1,v1),(x2,y2,v2)=p1,p2; n=max(int(np.hypot(x2-x1,y2-y1))*2,2)
    xs=np.linspace(x1,x2,n); ys=np.linspace(y1,y2,n); vals=[]
    for x,y in zip(xs,ys): vals.append(stamp[int(round(y)),int(round(x))]-sky)
    return float(np.nanmin(vals)/min(v1,v2)) if vals and min(v1,v2)>0 else np.nan

rows=[]; orient_checked={}
systems=sorted(P.system_id.unique())
for sid in systems:
    g=P[P.system_id==sid].sort_values("role"); mem=list(g.itertuples())
    a,b=mem[0],mem[1]; prog=str(a.prog); tier=str(a.tier)
    primary="f062" if prog=="1062" else "f087"
    same_cell=bool(a.cell==b.cell)
    rec=dict(system_id=sid,prog=prog,tier=tier,theta_pair=float(a.theta_pair),same_cell=same_cell,n_members=int(a.n_members))
    fig,axes=plt.subplots(1,2,figsize=(8,4)); member_ok=True; saddle=np.nan; peaks_ok=False
    for mi,m in enumerate(mem):
        role=m.role; x,y=float(m.x),float(m.y); cell=m.cell
        rec[f"{role}_ra"]=float(m.ra); rec[f"{role}_dec"]=float(m.dec); rec[f"{role}_cell"]=cell; rec[f"{role}_m158"]=float(m.m_f158); rec[f"{role}_ndet"]=float(m.ndet_f158)
        try: cat=load_cat(prog,cell)
        except Exception as e:
            rec[f"{role}_present"]=False; rec[f"{role}_note"]=f"cat load fail {e}"; member_ok=False; continue
        cat["visit"]=cat.visit.astype(str); cat["filt"]=cat.filt.astype(str)
        near=cat[np.hypot(cat.x_centroid-x,cat.y_centroid-y)<=4.5]
        partner=(float(b.x),float(b.y)) if mi==0 else (float(a.x),float(a.y))
        for filt in ["f158",primary]:
            gg=near[near.filt==filt].copy()
            if not len(gg):
                rec[f"{role}_present_{filt}"]=False; rec[f"{role}_P1_{filt}"]=False; member_ok=False
                if mi==0 and filt=="f158": axes[0].set_title(f"{filt} no row"); axes[0].axis("off")
                continue
            gg["sn"]=gg.aper02_flux/gg.aper02_flux_err; best=gg.sort_values("sn",ascending=False).iloc[0]; visit=str(best.visit)
            key=meta(prog).get((cell,visit,filt)); rec[f"{role}_visit_{filt}"]=visit; rec[f"{role}_t_{filt}"]=metas[prog+"_t"].get((cell,visit,filt),"")
            rec[f"{role}_present_{filt}"]=True
            if key is None:
                rec[f"{role}_P1_{filt}"]=False; member_ok=False; continue
            # orientation control once per prog: brightest in visit, peak offset in cutout [y,x]
            ck=(prog,filt)
            if ck not in orient_checked:
                try:
                    allv=cat[(cat.visit==visit)&(cat.filt==filt)].copy(); allv["sn"]=allv.aper02_flux/allv.aper02_flux_err
                    bb=allv.sort_values("sn",ascending=False).iloc[0]
                    cut0,_,_=photlib.cutout(key,float(bb.x_centroid),float(bb.y_centroid),15)
                    pk=peak_in(cut0,0,15,15,3); off0=np.hypot(pk[0]-15,pk[1]-15) if pk else np.inf
                    orient_checked[ck]=off0; rec[f"orient_off_{filt}"]=off0; print("ORIENT",prog,filt,"peakoff_px_yx",off0,flush=True)
                except Exception as e: rec[f"orient_off_{filt}"]=f"fail {e}"
            # star growth
            gstar=np.nan
            try:
                allv=cat[(cat.visit==visit)&(cat.filt==filt)].copy(); allv["sn"]=allv.aper02_flux/allv.aper02_flux_err; allv=allv.sort_values("sn",ascending=False)
                for _,bb in allv.head(8).iterrows():
                    if np.hypot(bb.x_centroid-x,bb.y_centroid-y)>200:
                        cs,_,_=photlib.cutout(key,float(bb.x_centroid),float(bb.y_centroid),45); mm=measure(cs,45,45); gstar=mm["growth"]; break
            except Exception as e: pass
            try:
                cut,x0,y0=photlib.cutout(key,x,y,45); cy,cx=45,45; mm=measure(cut,cy,cx)
            except Exception as e:
                rec[f"{role}_P1_{filt}"]=False; rec[f"{role}_note_{filt}"]=f"fetch fail {e}"; member_ok=False; continue
            p1=bool(mm["off"]<=0.15 and (not np.isfinite(gstar) or mm["growth"]<=1.25*gstar))
            rec[f"{role}_off_{filt}"]=mm["off"]; rec[f"{role}_growth_{filt}"]=mm["growth"]; rec[f"{role}_gstar_{filt}"]=gstar; rec[f"{role}_P1_{filt}"]=p1
            rec[f"{role}_f02_{filt}"]=mm["f02"]
            if not p1: member_ok=False
            # third neighbour + spike within same visit rows
            candf=float(best.aper02_flux)
            vv=cat[(cat.visit==visit)&(cat.filt==filt)].copy()
            dself=np.hypot(vv.x_centroid-x,vv.y_centroid-y)
            dpart=np.hypot(vv.x_centroid-partner[0],vv.y_centroid-partner[1]) if same_cell else np.full(len(vv),1e9)
            nb=vv[(dself<=22)&(dself>4.5)&(dpart>5)&(vv.aper02_flux>abs(candf)/6.3)]
            rec[f"{role}_P6noneigh_{filt}"]=bool(len(nb)==0); rec[f"{role}_P6n_{filt}"]=int(len(nb))
            if len(nb): member_ok=False
            br=vv[(dself<272)&(dself>5)&(dpart>5)&(vv.aper02_flux>50*max(abs(candf),1e-9))]
            p3=True
            if len(br):
                bb=br.sort_values("aper02_flux",ascending=False).iloc[0]
                # wedge on stamp toward bright neighbour (only if neighbour direction within stamp logic)
                ang=np.arctan2(float(bb.y_centroid)-y,float(bb.x_centroid)-x); s=cut-mm["sky"]
                yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]; dx=xx-cx; dy=yy-cy; r=np.hypot(dx,dy); aa=np.arctan2(dy,dx)
                def wedge(a0):
                    d=np.abs((aa-a0+np.pi)%(2*np.pi)-np.pi); mmask=(r>=3)&(r<=15)&(d<0.35); return float(np.nanmean(s[mmask])) if mmask.any() else np.nan
                wt,we=wedge(ang),wedge(ang+np.pi)
                if np.isfinite(wt) and np.isfinite(we) and wt>3*max(abs(we),1e-12) and wt>0: p3=False
                rec[f"{role}_spike_note_{filt}"]=f"{bb.aper02_flux/max(abs(candf),1e-9):.0f}x wt={wt:.3g} wo={we:.3g}"
            rec[f"{role}_P3nospike_{filt}"]=bool(p3)
            if not p3: member_ok=False
            rec[f"{role}_P5edge_{filt}"]=bool(100<=x<4900 and 100<=y<4900)
            if not rec[f"{role}_P5edge_{filt}"]: member_ok=False
            # panel: member a f158 stamp used for saddle below; plot primary for member a, f158 for member a
            if mi==0:
                ax=axes[0] if filt=="f158" else axes[1]
                v=np.nanpercentile(cut,[1,99.5]); ax.imshow(cut,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower"); ax.plot([cx],[cy],"r+",ms=10); ax.set_title(f"{role} {filt} {visit} off={mm['off']:.2f} g={mm['growth']:.2f}",fontsize=8); ax.set_xticks([]); ax.set_yticks([])
    # saddle test same-cell in member-a f158 visit/cell
    if same_cell:
        filt="f158"; visit=rec.get("a_visit_f158")
        key=meta(prog).get((a.cell,str(visit),filt)) if visit else None
        if key:
            try:
                mx,my=(float(a.x)+float(b.x))/2,(float(a.y)+float(b.y))/2; half=int(np.clip(np.hypot(float(b.x)-float(a.x),float(b.y)-float(a.y))/2+25,45,220))
                cut,x0,y0=photlib.cutout(key,mx,my,half); cyy,cxx=cut.shape[0]//2,cut.shape[1]//2
                sky=float(np.nanmedian(cut[np.hypot(*np.mgrid[0:cut.shape[0],0:cut.shape[1]])>half-5])) if False else float(np.nanpercentile(cut,10))
                pa=peak_in(cut,sky,int(round(float(a.y)-y0)),int(round(float(a.x)-x0)),3); pb=peak_in(cut,sky,int(round(float(b.y)-y0)),int(round(float(b.x)-x0)),3)
                if pa and pb:
                    offa=np.hypot(pa[0]-(float(a.x)-x0),pa[1]-(float(a.y)-y0)); offb=np.hypot(pb[0]-(float(b.x)-x0),pb[1]-(float(b.y)-y0))
                    peaks_ok=bool(offa<=3 and offb<=3); saddle=saddle_ratio(cut,sky,pa,pb)
                    rec.update(saddle_ratio=saddle,peak_off_a_px=float(offa),peak_off_b_px=float(offb),peak_val_a=pa[2],peak_val_b=pb[2])
                else: rec["saddle_note"]="peak not found"
            except Exception as e: rec["saddle_note"]=f"fetch fail {e}"
    else:
        rec["saddle_note"]="cross-cell: saddle not checked"
    rec["saddle_pass"]=bool(peaks_ok and np.isfinite(saddle) and saddle<0.5)
    if same_cell and not rec["saddle_pass"]: member_ok=False
    # verdict
    if not same_cell: verdict="AMBIGUOUS (cross-cell)"
    elif member_ok and rec["saddle_pass"]: verdict="PASS-TWO-POINT"
    elif (not rec["saddle_pass"]) or (rec.get("a_P1_f158")==False) or (rec.get("b_P1_f158")==False): verdict="FAIL-BLEND/SINGLE"
    elif rec.get("a_P3nospike_f158")==False or rec.get("b_P3nospike_f158")==False or rec.get("a_P5edge_f158")==False or rec.get("b_P5edge_f158")==False or rec.get("a_present_f158")==False or rec.get("b_present_f158")==False: verdict="FAIL-ARTEFACT"
    else: verdict="AMBIGUOUS"
    rec["pixel_verdict"]=verdict; rec["cutout"]=f"work/muse_dualagn/cutouts/{sid}.png"
    fig.suptitle(f"{sid} {prog} {tier} theta={float(a.theta_pair):.2f}as {verdict}",fontsize=9); fig.tight_layout(); fig.savefig(rec["cutout"],dpi=90); plt.close(fig)
    rows.append(rec); print(sid,prog,verdict,"saddle",rec.get("saddle_ratio"),"samecell",same_cell,flush=True)
R=pd.DataFrame(rows); R.to_csv(f"{OUT}/pixel_verdicts.csv",index=False)
print(R.pixel_verdict.value_counts().to_string(),flush=True); print("DONE03")
