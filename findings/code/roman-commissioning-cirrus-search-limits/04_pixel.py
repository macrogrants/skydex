import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_cirrus")
from cir_lib import BLOCKS, key_for, fetch_native, pix2world, world2pix, PS, SPX, SB_FACTOR
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
def unit(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
CH=" .:-=+*#%@"
surv=pd.read_csv("work/muse_cirrus/results/survivors.csv")
surv=surv.reset_index(drop=True); surv["sid"]=[f"C{i:03d}" for i in range(len(surv))]
os.makedirs("work/muse_cirrus/figs/stamps",exist_ok=True)
rows=[]; ascii_path="work/muse_cirrus/results/pixel_stamps_ascii.txt"; aout=open(ascii_path,"w")
for (prog,cell),grp in surv.groupby(["prog","cell"]):
    prog=str(prog)
    B=BLOCKS[prog]
    z=np.load(f"work/muse_smoothdwarfs/binned/{prog}_f158_{cell}.npz"); w=z["w"]; fin=z["fin"]; W=tuple(z["W"])
    snz=np.load(f"work/muse_cirrus/maps/{prog}_f158_{cell}_sn.npz"); resid=snz["resid"]; sn12=snz["sn_12.0"]
    img,W2,meta=fetch_native(key_for(prog,B["visit"],cell,"f158"))
    sb_nat=(img*SB_FACTOR).astype(np.float32); del img
    merged=pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet",columns=["ra","dec","fl158","m158"])
    m=merged[merged.fl158>0].reset_index(drop=True); tree=cKDTree(unit(m.ra.values,m.dec.values))
    for _,r in grp.iterrows():
        cx=(r.x_sp*10+4.5); cy=(r.y_sp*10+4.5); half=int(90/PS)
        x0,x1=max(0,int(cx-half)),min(5000,int(cx+half)); y0,y1=max(0,int(cy-half)),min(5000,int(cy+half))
        crop=sb_nat[y0:y1,x0:x1].copy()
        yy,xx=np.mgrid[y0:y1,x0:x1]; rr=np.hypot(xx-cx,yy-cy)*PS; ang=np.arctan2(yy-cy,xx-cx)
        usable=np.isfinite(crop); bgc=float(np.median(crop[usable])) if usable.sum()>100 else 0.0; ex=crop-bgc
        def ring(lo,hi):
            mm=usable&(rr>=lo)&(rr<hi); return float(np.mean(ex[mm])) if mm.sum()>20 else np.nan
        r0_2=ring(0,2); r2_6=ring(2,6); r6_12=ring(6,12); r12_30=ring(12,30)
        idx=tree.query_ball_point(unit([r.ra],[r.dec])[0],2*np.sin(np.radians(30/3600)/2)); near=[]
        for j in idx:
            sep=float(np.hypot((m.ra.values[j]-r.ra)*np.cos(np.radians(r.dec)),m.dec.values[j]-r.dec)*3600); near.append((sep,float(m.m158.values[j]),float(m.ra.values[j]),float(m.dec.values[j])))
        near.sort()
        grad_t=np.nan; grad_o=np.nan
        if near:
            nx_,ny_=world2pix([near[0][2]],[near[0][3]],W); sang=float(np.arctan2(ny_[0]-cy,nx_[0]-cx))
            dang_t=np.abs((ang-sang+np.pi)%(2*np.pi)-np.pi); dang_o=np.abs((ang-sang-np.pi+np.pi)%(2*np.pi)-np.pi)
            mt=usable&(rr>=3)&(rr<6)&(dang_t<np.pi/4); mo=usable&(rr>=3)&(rr<6)&(dang_o<np.pi/4)
            grad_t=float(np.mean(ex[mt])) if mt.sum()>20 else np.nan; grad_o=float(np.mean(ex[mo])) if mo.sum()>20 else np.nan
        rowm=usable&(rr>=2)&(rr<6)&((np.abs(yy-cy)<2)|(np.abs(xx-cx)<2)); diagm=usable&(rr>=2)&(rr<6)&(np.abs(np.abs(ang)-np.pi/4)<0.3)
        spike=float(np.mean(ex[rowm])/np.mean(ex[diagm])) if rowm.sum()>20 and diagm.sum()>20 and np.mean(ex[diagm])>0 else np.nan
        xi,yi=int(round(r.x_sp)),int(round(r.y_sp)); rad_sp=int(30/SPX)
        subw=w[max(0,yi-rad_sp):yi+rad_sp+1,max(0,xi-rad_sp):xi+rad_sp+1]
        hole_frac=float((subw<0.3).mean()) if subw.size else np.nan
        # ASCII from sn12 superpixel crop +-90as, block-max 6x6 spx (~3.3as/char => ~55 chars)
        hs=int(90/SPX); sx0,sx1=max(0,xi-hs),min(500,xi+hs); sy0,sy1=max(0,yi-hs),min(500,yi+hs)
        sub=sn12[sy0:sy1,sx0:sx1]; lines=[]
        for by in range(sub.shape[0]-1,-1,-6):
            row=""
            for bx in range(0,sub.shape[1],6):
                v=float(np.max(sub[max(0,by-5):by+1,bx:bx+6])) if sub.size else 0.0
                k=int(np.clip(v/8.0*9,0,9)); row+=CH[k]
            lines.append(row)
        # classification (operational, coded before viewing stamps; precedence ART>HALO>CLU>GAL>CIR>UNC)
        reasons=[]
        if (not bool(r.edge_ok)) or (not np.isfinite(hole_frac)) or hole_frac>0.25 or (np.isfinite(spike) and spike>2.5): cls="ART"; reasons.append("edge/hole/spike")
        elif bool(r.C3_wing_reject) or (near and grad_t==grad_t and grad_o==grad_o and grad_t>0 and grad_o>0 and grad_t/max(grad_o,1e-9)>2 and near[0][1]<22): cls="HALO"; reasons.append("wing/gradient")
        elif bool(r.C3_density_reject): cls="CLU"; reasons.append("density")
        elif np.isfinite(r0_2) and np.isfinite(r6_12) and r6_12>0 and r0_2>6*r12_30 and near and near[0][0]<3: cls="GAL"; reasons.append("central concentration")
        elif bool(r.C1_pass) and bool(r.C2_pass) and (not bool(r.C3_wing_reject)) and (not bool(r.C3_density_reject)): cls="CIR"; reasons.append("passes C1C2C3 + native")
        elif near and near[0][0]<5 and np.isfinite(r0_2) and np.isfinite(r6_12) and r6_12>0 and r0_2>3*r6_12: cls="GAL"; reasons.append("compact central excess")
        else: cls="UNC"; reasons.append("fails C1/C2 or ambiguous")
        rec=dict(sid=r.sid,prog=prog,cell=cell,ra=r.ra,dec=r.dec,x_sp=r.x_sp,y_sp=r.y_sp,sn_dedup=r.sn_dedup,
                 sn3=r.sn3,sn6=r.sn6,sn12=r.sn12,sn24=r.sn24,sb_best=r.sb_best_nJy_as2,mu_best=r.mu_best,best_kernel_ge6=r.best_kernel_ge6,
                 C1_pass=bool(r.C1_pass),C2_pass=bool(r.C2_pass),C3_wing=bool(r.C3_wing_reject),C3_dens=bool(r.C3_density_reject),
                 major_as=r.major_as,minor_as=r.minor_as,ratio=r.ratio,equiv_r_as=r.equiv_r_as,cross_flank=r.cross_flank_ratio,sigma_w_as=r.sigma_w_as,
                 nat_r0_2=r0_2,nat_r2_6=r2_6,nat_r6_12=r6_12,nat_r12_30=r12_30,spike=spike,hole_frac=hole_frac,grad_toward=grad_t,grad_opp=grad_o,
                 nearest_sep=near[0][0] if near else np.nan,nearest_mag=near[0][1] if near else np.nan,class_op=cls,class_reason=";".join(reasons))
        rows.append(rec)
        aout.write(f"\n=== {r.sid} {prog} {cell} RA={r.ra:.5f} Dec={r.dec:.5f} sn12={r.sn12:.1f} major={r.major_as:.0f} ratio={r.ratio:.2f} class={cls} ({rec['class_reason']}) nat rings 0-2/2-6/6-12/12-30 = {r0_2:.3g}/{r2_6:.3g}/{r6_12:.3g}/{r12_30:.3g} spike={spike} hole={hole_frac}\n")
        aout.write("\n".join(lines)+"\n")
        # PNG stamp: sn maps + resid crop
        fig,axes=plt.subplots(1,3,figsize=(12,4))
        axes[0].imshow(sn12[sy0:sy1,sx0:sx1],origin="lower",vmin=0,vmax=8,cmap="viridis"); axes[0].set_title(f"{r.sid} SN12")
        axes[1].imshow(resid[sy0:sy1,sx0:sx1],origin="lower",vmin=-2,vmax=8,cmap="RdBu_r"); axes[1].set_title("resid nJy/as2")
        # native binned 20x20 crop display downsample
        nat=crop[::20,::20]; axes[2].imshow(nat,origin="lower",vmin=np.nanpercentile(nat,2),vmax=np.nanpercentile(nat,98),cmap="viridis"); axes[2].set_title("native SB binned")
        for ax in axes: ax.plot([(r.x_sp-sx0)],[(r.y_sp-sy0)],"+",color="red",ms=8)
        fig.suptitle(f"{r.sid} {prog} {cell} class={cls}")
        fig.tight_layout(); fig.savefig(f"work/muse_cirrus/figs/stamps/{r.sid}.png",dpi=100); plt.close(fig)
        print(r.sid,cls,flush=True)
    del sb_nat
aout.close()
pd.DataFrame(rows).to_csv("work/muse_cirrus/results/pixel_classifications.csv",index=False)
print("done",len(rows))
