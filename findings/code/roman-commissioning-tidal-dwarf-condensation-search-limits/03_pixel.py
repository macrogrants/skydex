"""Pixel measurements (RULES section 4) for inspected REAL candidates on the
401px parent stamps + montage sheets. usage: 03_pixel.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
PX=0.055; H=200
def box3(a):
    p=np.pad(a,1,mode="edge"); out=np.zeros_like(a)
    for dy in range(3):
        for dx in range(3): out+=p[dy:dy+a.shape[0],dx:dx+a.shape[1]]
    return out/9.0
PA=pd.read_csv("work/muse_tidaldwarfs/parents.csv",dtype={"prog":str}).set_index("parent_id")
IN=pd.read_csv("work/muse_tidaldwarfs/inspected.csv")
stamps={}
def load_stamp(pid):
    if pid not in stamps:
        z=np.load("work/muse_tidaldwarfs/stamps401/%s.npz"%pid); stamps[pid]={k:z[k] for k in z.files}
    return stamps[pid]
rows=[]
for r in IN.itertuples():
    par=PA.loc[r.parent_id]; st=load_stamp(r.parent_id)["s_f158"].astype(float)
    yy,xx=np.mgrid[0:st.shape[0],0:st.shape[1]]
    E=-(xx-H)*PX; N=(yy-H)*PX; rad=np.hypot(E,N)
    outer=st[(rad>=8)&(rad<=11)]; outer=outer[np.isfinite(outer)]
    bg=float(np.median(outer)); I=np.where(np.isfinite(st-bg),st-bg,np.nan)
    sig=float(1.4826*np.median(np.abs(outer-np.median(outer)))) if len(outer) else np.nan
    cx=H-r.E_arcsec/PX; cy=H+r.N_arcsec/PX
    Ism=box3(np.where(np.isfinite(I),I,0.0))
    # peak within 0.30 arcsec
    m=np.hypot(xx-cx,yy-cy)*PX<=0.30
    pk=float(np.nanmax(np.where(m,Ism,-np.inf))); pi=np.unravel_index(np.nanargmax(np.where(m,Ism,-np.inf)),Ism.shape)
    sig_sm=sig/3.0 if sig>0 else np.nan
    def ap(cx_,cy_,rr):
        mm=np.hypot(xx-cx_,yy-cy_)*PX<=rr
        ann=(np.hypot(xx-cx_,yy-cy_)*PX>=1.5)&(np.hypot(xx-cx_,yy-cy_)*PX<=2.5)
        b=np.nanmedian(I[ann]); flux=float(np.nansum(I[mm]-b))
        # empirical sigma: aperture sums on annulus grid positions (step 0.6arcsec) within stamp, excl 1arcsec of cand+parent
        sums=[]
        for gy in range(int(cy_-40),int(cy_+41),11):
            for gx in range(int(cx_-40),int(cx_+41),11):
                if np.hypot(gx-cx_,gy-cy_)*PX<1.0 or np.hypot(gx-H,gy-H)*PX<2.0: continue
                mm2=np.hypot(xx-gx,yy-gy)*PX<=rr
                if mm2.sum()<5: continue
                sums.append(float(np.nansum(I[mm2]-b)))
        s=float(1.4826*np.median(np.abs(np.array(sums)-np.median(sums)))) if len(sums)>=10 else np.nan
        return flux,s,len(sums)
    f03,s03,n03=ap(cx,cy,0.30); f06,s06,n06=ap(cx,cy,0.60)
    # saddle along candidate-parent segment (middle 30-70%), parent at (H,H)
    ts=np.linspace(0,1,61); xs=H+(cx-H)*ts; ys=H+(cy-H)*ts
    vals=np.array([Ism[int(round(y)),int(round(x))] for x,y in zip(xs,ys)])
    mid=vals[18:43]; saddle=float(mid.min()) if len(mid) else np.nan
    saddle_ratio=float(saddle/pk) if pk>0 else np.nan
    # ridge: +/-1.5 arcsec perpendicular to tail axis (sky E,N -> px: dx=-E/PX, dy=N/PX)
    ae,an=float(par.axis_E),float(par.axis_N); pe,pn=-an,ae
    ridge=[]
    for sgn in (+1,-1):
        ex=r.E_arcsec+sgn*1.5*pe; nn=r.N_arcsec+sgn*1.5*pn
        gx=H-ex/PX; gy=H+nn/PX
        mm=np.hypot(xx-gx,yy-gy)*PX<=0.30
        ridge.append(float(np.nanmax(np.where(mm,Ism,-np.inf)))/pk if pk>0 else np.nan)
    rows.append(dict(cand_id=r.cand_id,parent_id=r.parent_id,prog=str(r.prog),ra=r.ra,dec=r.dec,m158=r.m158,semimajor=r.semimajor,r50=r.r50,nn_distance=r.nn_distance,u=r.u_arcsec,v=r.v_arcsec,sep=r.sep_arcsec,
        peak=float(pk),peak_snr=float(pk/sig_sm) if sig_sm>0 else np.nan,sigma=float(sig),
        ap03_flux=f03,ap03_sigma=s03,ap03_snr=float(f03/s03) if s03 and s03>0 else np.nan,
        ap06_flux=f06,ap06_sigma=s06,ap06_snr=float(f06/s06) if s06 and s06>0 else np.nan,
        ap_ratio_06_03=float(f06/f03) if f03 and f03>0 else np.nan,
        saddle=float(saddle),saddle_ratio=saddle_ratio,ridge_plus=float(ridge[0]),ridge_minus=float(ridge[1]),peak_px_x=float(pi[1]),peak_px_y=float(pi[0])))
    print(r.cand_id,r.parent_id,"peakSNR %.1f ap06SNR %.1f saddleR %.2f ridge %.2f/%.2f"%(rows[-1]["peak_snr"],rows[-1]["ap06_snr"],saddle_ratio,ridge[0],ridge[1]),flush=True)
D=pd.DataFrame(rows); D.to_csv("work/muse_tidaldwarfs/pixel_measurements.csv",index=False)
# montage sheets per parent with inspected candidates: F158 401px, axis line, zone strip, candidate circles
for pid,sub in D.groupby("parent_id"):
    par=PA.loc[pid]; d=load_stamp(pid)
    fig,axes=plt.subplots(1,2,figsize=(11,5.2))
    for ax,filt in zip(axes,["s_f158","s_f106"]):
        if filt not in d: ax.axis("off"); ax.set_title("%s none"%filt); continue
        arr=d[filt].astype(float); sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr)))
        ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=12*sg,interpolation="nearest",extent=[-11.03,11.03,-11.03,11.03])
        # axis line in sky E(left=-E in plot x?) imshow extent x is pixel-col direction; pixel x increases = W, so plot x = -E. Axis endpoints:
        ae,an=float(par.axis_E),float(par.axis_N)
        for sgn in (+1,-1):
            ax.plot([-sgn*10*ae,-sgn*2.5*ae],[sgn*10*an,sgn*2.5*an],color="cyan",lw=1.2)
        for rr in sub.itertuples():
            ax.plot(-rr.u*ae-rr.v*(-an), rr.u*an+rr.v*ae, marker="o",ms=10,mfc="none",mec="red",mew=1.4)
            ax.annotate(rr.cand_id,( -rr.E_arcsec if False else -(rr.u*ae+rr.v*(-an)), rr.u*an+rr.v*ae),color="red",fontsize=8)
        ax.set_title("%s %s"%(pid,filt)); ax.set_xlabel("pixel-x arcsec (= -E)"); ax.set_ylabel("N arcsec")
    fig.suptitle("parent %s axis PA %.1f deg; red circles inspected candidates (E=-plotx)"%(pid,float(par.axis_PA_deg_east_of_north_mod180)))
    fig.tight_layout(); fig.savefig("work/muse_tidaldwarfs/sheets/%s.png"%pid,dpi=110); plt.close(fig)
print("sheets",sorted(D.parent_id.unique().tolist()))
