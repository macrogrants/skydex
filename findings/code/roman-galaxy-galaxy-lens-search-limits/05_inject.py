import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, numpy as np, pandas as pd
PX=0.055
def aper(img,x,y,r=5.5):
    xi,yi=int(round(x)),int(round(y)); H=18
    y0,y1=max(0,yi-H),min(img.shape[0],yi+H+1); x0,x1=max(0,xi-H),min(img.shape[1],xi+H+1)
    s=img[y0:y1,x0:x1].astype(float); yy,xx=np.mgrid[y0:y1,x0:x1]
    d2=(xx-x)**2+(yy-y)**2; disk=d2<=r*r; ann=(d2>=100)&(d2<=256)
    bg=np.nanmedian(s[ann]); flux=np.nansum(s[disk])-bg*int(disk.sum())
    mad=np.nanmedian(np.abs(s[ann]-bg))*1.4826; sig=mad*np.sqrt(int(disk.sum()))
    return float(flux),float(sig)
def moments(img,x,y,half=5):
    xi,yi=int(round(x)),int(round(y))
    if yi-half<0 or xi-half<0 or yi+half+1>img.shape[0] or xi+half+1>img.shape[1]:
        return np.nan,np.nan,np.nan,np.nan,np.nan
    s=img[yi-half:yi+half+1,xi-half:xi+half+1].astype(float)
    yy,xx=np.mgrid[yi-half:yi+half+1,xi-half:xi+half+1]
    border=np.concatenate([s[0,:],s[-1,:],s[:,0],s[:,-1]]); bg=np.nanmedian(border)
    w=np.clip(np.nan_to_num(s-bg),0,None)
    if w.sum()<=0: return np.nan,np.nan,np.nan,np.nan
    mx=(w*xx).sum()/w.sum(); my=(w*yy).sum()/w.sum()
    vx=(w*(xx-mx)**2).sum()/w.sum(); vy=(w*(yy-my)**2).sum()/w.sum(); vxy=(w*(xx-mx)*(yy-my)).sum()/w.sum()
    tr=vx+vy; det=vx*vy-vxy*vxy; disc=np.sqrt(max(tr*tr/4-det,0)); l1=tr/2+disc; l2=max(tr/2-disc,1e-9)
    theta=0.5*np.arctan2(2*vxy,vx-vy)
    def va(t): return vx*np.cos(t)**2+2*vxy*np.cos(t)*np.sin(t)+vy*np.sin(t)**2
    if va(theta+np.pi/2)>va(theta): theta+=np.pi/2
    return float(mx),float(my),float(np.sqrt(max(l1,0))),float(np.sqrt(l2)),float(np.degrees(theta)%180)
def tau_deg(pa,dx,dy):
    rad=np.degrees(np.arctan2(dy,dx))%180; tang=(rad+90)%180; d=abs(pa-tang)%180
    return float(min(d,180-d))
def gauss_stamp(shape,cx,cy,maj,minr,pa_deg):
    yy,xx=np.mgrid[0:shape[0],0:shape[1]]
    t=np.radians(pa_deg); dx=xx-cx; dy=yy-cy
    u=dx*np.cos(t)+dy*np.sin(t); v=-dx*np.sin(t)+dy*np.cos(t)
    g=np.exp(-0.5*(u/maj)**2-0.5*(v/minr)**2)
    return g/g.sum()
def mag_to_sum(mag):  # aperture code: sum(MJy/sr px)*71.05 = nJy ; total Gaussian sum = 10^((31.4-mag)/2.5)/71.05
    return 10**((31.4-mag)/2.5)/71.05

verdicts=pd.read_csv("work/muse_lensedgal/pixel/verdicts.csv",low_memory=False)
controls=verdicts[verdicts.control=="bluegal"]
print("control stamps available:",len(controls),flush=True)
rng=np.random.default_rng(20261212)
rows=[]
used=0
for _,v in controls.iterrows():
    if used>=16: break
    path=f"work/muse_lensedgal/pixel/{v.sysid}.npz"
    if not os.path.exists(path): continue
    z=np.load(path)
    filts=[k for k in z.files if k.startswith("f")]
    if "f158" not in filts or len(filts)<2: continue
    B=[f for f in filts if f!="f158"][0]
    used+=1
    base={f:z[f].astype(float) for f in filts}
    lx,ly=z["lens_xy"]; H=110; cx,cy=lx-(lx-H),ly-(ly-H)  # cutout centre = lens approx (H,H) by construction below
    # lens pixel in cutout coords:
    clx,cl_y=H,H
    C_inj=0.5 if B=="f062" else 0.2
    for rho_as in [3.0,6.0]:
        for mag in [22.0,23.5,25.0]:
            for trial in range(2):
                pa_pos=rng.uniform(0,360)
                dx=np.cos(np.radians(pa_pos)); dy=np.sin(np.radians(pa_pos))
                rho_px=rho_as/PX
                ax,ay=clx+dx*rho_px,cl_y+dy*rho_px
                bx,by=clx-dx*rho_px*0.65,cl_y-dy*rho_px*0.65
                # tangential PA for arc at A: axis perpendicular to radial
                pa_tang=(pa_pos+90)%180
                imgs={}
                for f in filts:
                    img=base[f].copy()
                    m_f = mag if f=="f158" else mag+C_inj
                    fsum=mag_to_sum(m_f)
                    img+=gauss_stamp(img.shape,ax,ay,6.0,1.2,pa_tang)*fsum
                    img+=gauss_stamp(img.shape,bx,by,3.0,1.2,pa_tang)*(fsum*0.65)
                    imgs[f]=img
                ok=True; details=[]
                for (x,y,lab) in [(ax,ay,"arc"),(bx,by,"counter")]:
                    for f in filts:
                        flux,sig=aper(imgs[f],x,y); sn=flux/sig if sig>0 else 0
                        details.append(f"{lab}_{f}_sn{sn:.1f}")
                        if sn<5: ok=False
                    mx,my,maj,minor,pa=moments(imgs["f158"],x,y)
                    off=np.hypot(mx-x,my-y)*PX
                    if off>0.5: ok=False
                    if lab=="arc":
                        tau=tau_deg(pa,x-clx,y-cl_y)
                        ext_tang=(np.isfinite(maj) and minor>0 and maj/minor>=1.5 and tau<=35)
                        if not ext_tang: ok=False
                        details.append(f"arc_tau{tau:.0f}_maj/min{maj/minor if minor else np.nan:.2f}_off{off:.2f}")
                rows.append(dict(sysid=v.sysid,prog=int(v.prog),cell=v.cell,B=B,rho_arcsec=rho_as,mag158_inj=mag,trial=trial,recovered=bool(ok),details=" ".join(details)))
    print("injected into",v.sysid,flush=True)
res=pd.DataFrame(rows); res.to_csv("work/muse_lensedgal/injection_recovery.csv",index=False)
if len(res):
    print(res.groupby(["rho_arcsec","mag158_inj"]).recovered.agg(["sum","count","mean"]).to_string())
else:
    print("NO INJECTIONS (no control stamps)")
