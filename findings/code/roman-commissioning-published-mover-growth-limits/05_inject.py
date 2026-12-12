import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, math, sys
sys.path.insert(0,"code/muse_activeast")
from importlib import import_module
P04=import_module("04_pixel")
from scipy.signal import fftconvolve
OUT="work/muse_activeast"
S=pd.read_csv(f"{OUT}/sample.csv"); M=pd.read_csv(f"{OUT}/measurements_cat.csv")
L=[]
def P(s): print(s,flush=True); L.append(s)
def coma_stamp(h,psf21,size=81):
    yy,xx=np.mgrid[0:size,0:size]; c=size//2; r=np.hypot(xx-c,yy-c)
    coma=np.exp(-r/h); coma/=coma.sum()
    conv=fftconvolve(coma,psf21,mode="same"); conv/=conv.sum(); return conv
rows=[]
for prog in (1020,1049):
    sub=S[S.exp_id.str[1:6]==f"0{prog}"].sort_values("exp_id")
    # deterministic: first exp_id in this program among Tier A
    subA=sub[sub.tier=="A"].sort_values("exp_id")
    r0=subA.iloc[0]; exp=str(r0.exp_id); det=int(r0.det); filt=str(r0.filt)
    mrow=M[(M.object==r0.object)&(M.exp_id==exp)]
    if len(mrow)==0 or not np.isfinite(mrow.iloc[0].x_psf): P(f"{prog} no matched mover row for {exp}"); continue
    mrow=mrow.iloc[0]
    lab=f"{r0.object}@{exp}_{det}"
    targ,controls,disp,img,err,J,pa=P04.measure_case(prog,exp,det,filt,float(mrow.x_psf),float(mrow.y_psf),float(r0.ra),float(r0.dec),float(r0.rateE_arcsec_h),float(r0.rateN_arcsec_h),lab,save_stamp=False)
    Gs=np.array([c["G"] for c in controls],float); Gs=Gs[np.isfinite(Gs)]; gmed=float(np.median(Gs)); gmad=float(1.4826*np.median(np.abs(Gs-gmed)))
    F8mover_pix=float(targ["F8"])
    if not (np.isfinite(F8mover_pix) and F8mover_pix>0):
        F8mover_pix=float(mrow.aper08)/float(targ["scale_njy_per_pix"]) if np.isfinite(targ["scale_njy_per_pix"]) and targ["scale_njy_per_pix"]>0 else np.nan
    P(f"INJECT exposure {exp} prog{prog} mover {r0.object} F8_pix={F8mover_pix:.1f} G={targ['G']:.3f} ctrl_med={gmed:.3f} mad={gmad:.3f} nctrl={len(controls)}")
    # empirical PSF from brightest control
    _f4=np.array([c.get("F4",np.nan) for c in controls],float); _thr=np.nanpercentile(_f4,75)
    _cand=[c for c in controls if np.isfinite(c.get("F4",np.nan)) and c["F4"]>=_thr and np.isfinite(c.get("G",np.nan))]
    bc=min(_cand,key=lambda c: abs(c["G"]-gmed)) if _cand else max(controls,key=lambda c: c.get("F4",0) if np.isfinite(c.get("F4",np.nan)) else -1)
    bx,by=int(bc["x"]),int(bc["y"]); h=20
    stamp=img[by-h:by+h+1,bx-h:bx+h+1].copy(); bkg=P04.background(img,bx,by); stamp=np.nan_to_num(np.maximum(stamp-bkg,0))
    psf21=stamp[10:31,10:31]; psf21/=psf21.sum()
    # blank positions from cat
    cat,cfn=P04.fetch_cat(prog,exp,det,filt)
    xs=cat.x_psf.values.astype(float); ys=cat.y_psf.values.astype(float); fin=np.isfinite(xs)&np.isfinite(ys)
    blanks=[]
    for gx in range(300,3800,173):
        for gy in range(300,3800,173):
            if np.isfinite(xs[fin]).any() and np.min(np.hypot(xs[fin]-gx,ys[fin]-gy))<50: continue
            Fs0,Es0,b0,mo0=P04.measure_point(img,err,gx,gy,0.0)
            if not (np.isfinite(Fs0.get(16,np.nan)) and abs(Fs0[16])<3.0 and abs(Fs0[4])<2.0 and abs(Fs0[8])<2.0): continue
            blanks.append((gx,gy))
            if len(blanks)>=12: break
        if len(blanks)>=12: break
    os.remove(cfn)
    P(f" blank positions: {blanks[:6]} n={len(blanks)}")
    configs=[("point_only",None,1.0),("coma_h4",4.0,0.5),("coma_h10",10.0,0.5)]
    bi=0
    for cname,h,frac_point in configs:
        # point stamp in pix units: use psf21 placed on 81 grid normalized
        for fac in (1.0,3.0,10.0,30.0):
            tot=F8mover_pix*fac
            if not np.isfinite(tot) or tot<=0: continue
            if not blanks: break
            gx,gy=blanks[bi%len(blanks)]; bi+=1
            img2=img.copy()
            yy,xx=np.mgrid[0:81,0:81]
            if cname=="point_only":
                st=np.zeros((81,81)); st[30:51,30:51]=psf21; st=st/st.sum()*tot
            else:
                cs=coma_stamp(h,psf21)
                st=cs*(tot*(1-frac_point))
                st[30:51,30:51]+=psf21*(tot*frac_point)
            x0,x1=gx-40,gx+41; y0,y1=gy-40,gy+41
            img2[y0:y1,x0:x1]+=st
            Fs,Es,b,mo=P04.measure_point(img2,err,gx,gy,0.0)
            G=Fs[16]/Fs[4] if Fs.get(4) else np.nan
            rows.append(dict(prog=prog,exp=exp,det=det,filt=filt,config=cname,h_px=h,flux_factor=fac,total_pixflux=float(tot),x=gx,y=gy,G=float(G),G_excess_vs_ctrl=float(G-gmed),ctrl_median=gmed,ctrl_mad=gmad,F4=float(Fs[4]),F8=float(Fs[8]),F16=float(Fs[16])))
            P(f"  {cname} h={h} x{fac}: G={G:.3f} excess={G-gmed:+.3f} (ctrl mad {gmad:.3f})")
            del img2
    # null blanks
    for (gx,gy) in blanks[:4]:
        Fs,Es,b,mo=P04.measure_point(img,err,gx,gy,0.0)
        rows.append(dict(prog=prog,exp=exp,det=det,filt=filt,config="blank_null",h_px=np.nan,flux_factor=0.0,total_pixflux=0.0,x=gx,y=gy,G=float(Fs[16]/Fs[4]) if Fs.get(4) else np.nan,G_excess_vs_ctrl=np.nan,ctrl_median=gmed,ctrl_mad=gmad,F4=float(Fs[4]),F8=float(Fs[8]),F16=float(Fs[16])))
    del img,err
pd.DataFrame(rows).to_csv(f"{OUT}/injections.csv",index=False)
open(f"{OUT}/injection_summary.txt","w").write("\n".join(L)+"\n")
