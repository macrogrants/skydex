import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_smoothdwarfs")
from sd_lib import BLOCKS, key_for, fetch_native, catalogue_mask, bin_native, background, detect, pix2world, world2pix, PS, SPX, SB_FACTOR
from scipy.spatial import cKDTree
def unit(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
CH=" .:-=+*#%@"
surv=pd.read_csv("work/muse_smoothdwarfs/results/survivors.csv",dtype={"prog":str})
surv=surv.reset_index(drop=True); surv["sid"]=[f"S{i:03d}" for i in range(len(surv))]
os.makedirs("work/muse_smoothdwarfs/figs/stamps",exist_ok=True)
ascii_lines=[]; rows=[]
# group by prog/cell
for (prog,cell),grp in surv.groupby(["prog","cell"]):
    B=BLOCKS[prog]
    z=np.load(f"work/muse_smoothdwarfs/binned/{prog}_f158_{cell}.npz"); w=z["w"]; fin=z["fin"]; W=tuple(z["W"])
    snz=np.load(f"work/muse_smoothdwarfs/binned/{prog}_f158_{cell}_sn.npz")
    img,W2,meta=fetch_native(key_for(prog,B["visit"],cell,"f158"))
    sb_nat=(img*SB_FACTOR).astype(np.float32); del img
    merged=pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet",columns=["ra","dec","fl158","m158"])
    m=merged[merged.fl158>0].reset_index(drop=True); tree=cKDTree(unit(m.ra.values,m.dec.values))
    for _,r in grp.iterrows():
        cx=(r.x_sp*10+4.5); cy=(r.y_sp*10+4.5); half=int(30/PS)
        x0,x1=max(0,int(cx-half)),min(5000,int(cx+half)); y0,y1=max(0,int(cy-half)),min(5000,int(cy+half))
        crop=sb_nat[y0:y1,x0:x1].copy()
        # superpixel mask for crop pixels
        spx0,spy0=x0//10,y0//10
        wsub=w[spy0:spy0+(crop.shape[0]+9)//10+1, spx0:spx0+(crop.shape[1]+9)//10+1]
        wmap=np.repeat(np.repeat(wsub,10,axis=0),10,axis=1)[:crop.shape[0],:crop.shape[1]]
        finmap=np.repeat(np.repeat(fin[spy0:spy0+wsub.shape[0],spx0:spx0+wsub.shape[1]],10,axis=0),10,axis=1)[:crop.shape[0],:crop.shape[1]]
        yy,xx=np.mgrid[y0:y1,x0:x1]; rr=np.hypot(xx-cx,yy-cy)*PS; ang=np.arctan2(yy-cy,xx-cx)
        usable=np.isfinite(crop)&(wmap>=0.3)
        bgc=float(np.median(crop[usable])) if usable.sum()>100 else 0.0
        ex=crop-bgc
        def ring(lo,hi):
            mm=usable&(rr>=lo)&(rr<hi); return float(np.mean(ex[mm])) if mm.sum()>20 else np.nan
        # nearest catalogue source direction
        idx=tree.query_ball_point(unit([r.ra],[r.dec])[0],2*np.sin(np.radians(30/3600)/2))
        near=[]
        for j in idx:
            sep=float(np.hypot((m.ra.values[j]-r.ra)*np.cos(np.radians(r.dec)),m.dec.values[j]-r.dec)*3600); near.append((sep,float(m.m158.values[j]),float(m.ra.values[j]),float(m.dec.values[j])))
        near.sort()
        grad_toward=np.nan; grad_opp=np.nan
        if near:
            nx_,ny_=world2pix([near[0][2]],[near[0][3]],W); sang=float(np.arctan2(ny_[0]-cy,nx_[0]-cx))
            dang=np.abs((ang-sang+np.pi)%(2*np.pi)-np.pi)
            mt=usable&(rr>=3)&(rr<6)&(dang<np.pi/4); mo=usable&(rr>=3)&(rr<6)&(np.abs((ang-sang-np.pi+np.pi)%(2*np.pi)-np.pi)<np.pi/4)
            grad_toward=float(np.mean(ex[mt])) if mt.sum()>20 else np.nan; grad_opp=float(np.mean(ex[mo])) if mo.sum()>20 else np.nan
        # spike: row/col strips vs diagonal at 2-6 arcsec
        rowm=usable&(rr>=2)&(rr<6)&((np.abs(yy-cy)<2)|(np.abs(xx-cx)<2)); diagm=usable&(rr>=2)&(rr<6)&(np.abs(np.abs(ang)-np.pi/4)<0.3)
        spike=float(np.mean(ex[rowm])/np.mean(ex[diagm])) if rowm.sum()>20 and diagm.sum()>20 and np.mean(ex[diagm])>0 else np.nan
        # coverage holes within 12 arcsec (superpixel space)
        xi,yi=int(round(r.x_sp)),int(round(r.y_sp)); rad_sp=int(12/SPX)
        subfin=fin[max(0,yi-rad_sp):yi+rad_sp+1, max(0,xi-rad_sp):xi+rad_sp+1]
        hole_frac=float((subfin<0.5).mean()) if subfin.size else np.nan
        rec=dict(sid=r.sid,prog=prog,cell=cell,ra=r.ra,dec=r.dec,sn_dedup=r.sn_dedup,sn15=r.sn15,sn3=r.sn3,sn6=r.sn6,
                 C1_pass=bool(r.C1_pass),C3_wing_reject=bool(r.C3_wing_reject),edge_ok=bool(r.edge_ok),w_peak=r.w_peak,w3=r.w3,
                 ring0_3=r.r0_3,ring3_6=r.r3_6,ring6_12=r.r6_12,ring12_24=r.r12_24,conn_r=r.conn_r_best,
                 nat_r0_055=ring(0,0.55),nat_r055_1=ring(0.55,1),nat_r1_3=ring(1,3),nat_r3_6=ring(3,6),nat_r6_12=ring(6,12),
                 nearest_sep=near[0][0] if near else np.nan,nearest_mag=near[0][1] if near else np.nan,
                 grad_toward=grad_toward,grad_opp=grad_opp,spike_ratio=spike,hole_frac_12as=hole_frac)
        # operational classification (RULES Amendment 2)
        cls="U"
        if (not r.edge_ok) or r.w_peak<0.3 or hole_frac>0.25 or (np.isfinite(spike) and spike>2.5): cls="A"
        elif r.C3_wing_reject or (np.isfinite(grad_toward) and np.isfinite(grad_opp) and grad_opp>0 and grad_toward/max(grad_opp,1e-9)>2 and any(mg<22 and sep<20 for sep,mg,_,_ in near)): cls="H"
        elif np.isfinite(rec["nat_r0_055"]) and np.isfinite(rec["nat_r3_6"]) and rec["nat_r3_6"]>0 and rec["nat_r0_055"]/rec["nat_r3_6"]>6 and near and near[0][0]<2: cls="G"
        elif r.C1_pass and r.r0_3>r.r6_12 and r.conn_r_best>=2 and np.isfinite(rec["nat_r1_3"]): cls="D"
        rec["class_op"]=cls; rows.append(rec)
        # ASCII stamp 41x41 (block mean ~1.46 arcsec), masked/nonfinite blank
        ascii_lines.append(f"=== {r.sid} {prog} {cell} ra={r.ra:.5f} dec={r.dec:.5f} sn={r.sn_dedup:.1f} C1={bool(r.C1_pass)} C3wing={bool(r.C3_wing_reject)} nat0={rec['nat_r0_055']:.0f} nat1_3={rec['nat_r1_3']:.0f} nat3_6={rec['nat_r3_6']:.0f} gradT={grad_toward:.0f} gradO={grad_opp:.0f} spike={spike:.2f} hole={hole_frac:.2f} -> {cls}")
        H,Wd=crop.shape; bh,bw=H//41,Wd//41
        if bh>0 and bw>0:
            cc=ex[:41*bh,:41*bw].reshape(41,bh,41,bw); uu=usable[:41*bh,:41*bw].reshape(41,bh,41,bw)
            with np.errstate(invalid="ignore"):
                blk=np.where(uu.mean(axis=(1,3))>0.3, np.nanmean(np.where(uu,cc,np.nan),axis=(1,3)), np.nan)
            lo,hi=np.nanpercentile(blk,[5,99]) if np.isfinite(blk).sum()>50 else (0,1)
            for row in blk[::-1]:
                line=""
                for v in row:
                    if not np.isfinite(v): line+=" "
                    else:
                        t=np.clip(np.arcsinh((v-lo)/max(hi-lo,1e-9)*3)/np.arcsinh(3),0,1); line+=CH[min(9,int(t*10))]
                ascii_lines.append(line)
        # PNG stamp only for C1 passers / class D (all survivors get ASCII+diagnostics)
        if not (r.C1_pass or cls=="D"):
            print(r.sid,prog,cell,"class",cls,"sn",round(float(r.sn_dedup),1),flush=True); continue
        try:
            import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
            fig,ax=plt.subplots(1,3,figsize=(9,3))
            show=np.where(usable,ex,np.nan)
            v=np.nanpercentile(show,[2,99.5]) if np.isfinite(show).sum()>100 else (-10,100)
            ax[0].imshow(show,origin="lower",vmin=v[0],vmax=v[1],cmap="viridis"); ax[0].set_title(f"{r.sid} native SB-bg")
            rsub=snz["resid_nan"][max(0,yi-55):yi+56,max(0,xi-55):xi+56]; ax[1].imshow(rsub,origin="lower",cmap="viridis"); ax[1].set_title("binned residual")
            ssub=snz["sn_3.0"][max(0,yi-55):yi+56,max(0,xi-55):xi+56]; ax[2].imshow(ssub,origin="lower",vmin=0,vmax=max(6,float(np.nanmax(ssub))),cmap="viridis"); ax[2].set_title("S/N sigma3")
            for a in ax: a.plot([crop.shape[1]//2],[crop.shape[0]//2],"rx",ms=8) if a is ax[0] else None
            fig.tight_layout(); fig.savefig(f"work/muse_smoothdwarfs/figs/stamps/{r.sid}.png",dpi=80); plt.close(fig)
        except Exception as e:
            print("stamp fail",r.sid,type(e).__name__,str(e)[:100],flush=True)
        print(r.sid,prog,cell,"class",cls,"sn",round(float(r.sn_dedup),1),flush=True)
    del sb_nat
df=pd.DataFrame(rows); df.to_csv("work/muse_smoothdwarfs/results/pixel_classifications.csv",index=False)
open("work/muse_smoothdwarfs/results/ascii_stamps.txt","w").write("\n".join(ascii_lines))
print(df["class_op"].value_counts().to_string())
